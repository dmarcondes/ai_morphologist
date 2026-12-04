#!/usr/bin/env python3
"""Network baseline for the landmine experiment: YOLO11m (ultralytics) and RF-DETR Medium (rfdetr), each trained on the
217 January frames the lab is given (the same boxes and classes), and run on the 880 sealed May frames, whose targets
never leave the organiser's machine. Each detection becomes one answer point [y, x, score] (the centre of its box, its
confidence), as the lab's operator answers. Scoring is done locally by score_local.py with the lab's own scorer.

Inputs (one network per input): rgb, lwir (the thermal display image as delivered), fuse30 (0.7 rgb + 0.3 lwir: the
alpha blend of the AMLID papers, whose best range was 10-30 % thermal). No validation set (as for the lab): fixed
epochs, the last weights are used, nothing is selected on held-out data.

Usage (in a job, after source Code/env.sh):
  nn_mines.py run <model> <input> [--epochs N] [--frames-test K] [--tag _test]   train if not done, then predict train and test
  nn_mines.py materialise <input> <work dir>                       PNG dataset only (for checks)
model: yolo | rfdetr;  input: rgb | lwir | fuse30.
Data: data/train.npz (ids, rgb, lwir, boxes, classes per frame) and data/test_images.npz (ids, rgb, lwir; no targets),
written by pack_data.py. Outputs: work/<model>_<input>/ (checkpoints, stays on Gadi) and Results/<model>_<input>/
(points_train.npz, points_test.npz, train log files, run.json)."""
import argparse, glob, json, os, shutil, sys, time
import numpy as np

ROOT = os.environ.get("MINES_NN_ROOT", os.getcwd())
CLASSES = ["ap_plastic", "ap_metal", "at_plastic", "at_metal"]
H, W = 512, 640
YOLO_IMGSZ, YOLO_EPOCHS, YOLO_BATCH = 1280, 200, 8          # 2x upsampling: the smallest AP mines span a few pixels
RF_RES, RF_EPOCHS, RF_BATCH, RF_ACCUM = 1024, 100, 4, 4     # resolution divisible by patch 16 x 2 windows
THRESHOLD = {"yolo": 0.25, "rfdetr": 0.5}                   # each library's default, fixed before any test frame is seen
MAX_POINTS = 300
WORKERS = 8
if os.environ.get("MINES_NN_SMOKE"):                        # local CPU smoke test only: tiny sizes, same code path
    YOLO_IMGSZ, YOLO_BATCH, RF_RES, RF_BATCH, RF_ACCUM, WORKERS = 320, 2, 256, 1, 1, 0


def render(rgb, lwir, inp):
    if inp == "rgb": return rgb
    if inp == "lwir": return lwir
    if inp == "fuse30": return np.clip(np.rint(0.7 * rgb.astype(np.float32) + 0.3 * lwir.astype(np.float32)), 0, 255).astype(np.uint8)
    raise ValueError(inp)


def load_split(name):
    d = np.load(os.path.join(ROOT, "data", f"{name}.npz"), allow_pickle=False)
    return {k: d[k] for k in d.files}


def materialise(inp, work, frames_test=None):
    """YOLO-format dataset (train/images, train/labels; valid -> train: there is no validation set) and the test PNGs."""
    from PIL import Image
    tr = load_split("train"); ds = os.path.join(work, f"ds_{inp}"); te_dir = os.path.join(work, f"test_{inp}")
    for sub in ("train/images", "train/labels"): os.makedirs(os.path.join(ds, sub), exist_ok=True)
    nb = tr["nbox"]; off = np.concatenate([[0], np.cumsum(nb)])
    for k, u in enumerate(tr["ids"]):
        Image.fromarray(render(tr["rgb"][k], tr["lwir"][k], inp)).save(os.path.join(ds, "train/images", f"{u}.png"))
        rows = []
        for (y0, x0, y1, x1), c in zip(tr["boxes"][off[k]:off[k + 1]], tr["classes"][off[k]:off[k + 1]]):
            cx, cy = (x0 + x1 + 1) / 2 / W, (y0 + y1 + 1) / 2 / H; bw, bh = (x1 - x0 + 1) / W, (y1 - y0 + 1) / H
            rows.append(f"{CLASSES.index(str(c))} {cx:.6f} {cy:.6f} {bw:.6f} {bh:.6f}")
        open(os.path.join(ds, "train/labels", f"{u}.txt"), "w").write("\n".join(rows) + ("\n" if rows else ""))
    if not os.path.exists(os.path.join(ds, "valid")): os.symlink("train", os.path.join(ds, "valid"))
    open(os.path.join(ds, "data.yaml"), "w").write(
        f"path: {ds}\ntrain: train/images\nval: valid/images\nnc: {len(CLASSES)}\nnames: {json.dumps(CLASSES)}\n")
    te = load_split("test_images"); os.makedirs(te_dir, exist_ok=True)
    n = len(te["ids"]) if frames_test is None else min(frames_test, len(te["ids"]))
    for k in range(n): Image.fromarray(render(te["rgb"][k], te["lwir"][k], inp)).save(os.path.join(te_dir, f"{te['ids'][k]}.png"))
    print(f"materialised {inp}: {len(tr['ids'])} train frames ({int(nb.sum())} boxes), {n} test frames", flush=True)
    return ds, os.path.join(ds, "train/images"), te_dir


def to_points(xyxy, conf):
    xyxy = np.asarray(xyxy, dtype=np.float64).reshape(-1, 4); conf = np.asarray(conf, dtype=np.float64).reshape(-1)
    o = np.argsort(-conf, kind="stable")[:MAX_POINTS]; b = xyxy[o]
    # box corners are continuous image coordinates; pixel (i, j) covers [j, j+1) x [i, i+1), its point is (i, j)
    return np.stack([(b[:, 1] + b[:, 3]) / 2 - 0.5, (b[:, 0] + b[:, 2]) / 2 - 0.5, conf[o]], 1) if len(o) else np.zeros((0, 3))


def train_yolo(ds, out, epochs):
    from ultralytics import YOLO
    last = os.path.join(out, "train", "weights", "last.pt")
    if os.path.isfile(os.path.join(out, "TRAINED")): return last
    common = dict(data=os.path.join(ds, "data.yaml"), imgsz=YOLO_IMGSZ, epochs=epochs, batch=YOLO_BATCH, workers=WORKERS, seed=0,
                  val=False, plots=False, project=out, name="train", exist_ok=True, verbose=True)
    if os.path.isfile(last):
        print("resuming from", last, flush=True); YOLO(last).train(resume=True)
    else:
        YOLO(os.path.join(ROOT, "weights", "yolo11m.pt")).train(**common)
    open(os.path.join(out, "TRAINED"), "w").write(time.strftime("%Y-%m-%dT%H:%M:%S%z")); return last


def predict_yolo(weights, paths):
    from ultralytics import YOLO
    m = YOLO(weights); out = {}
    for i in range(0, len(paths), 16):
        for p, r in zip(paths[i:i + 16], m.predict(paths[i:i + 16], imgsz=YOLO_IMGSZ, conf=0.001, iou=0.6, agnostic_nms=True,
                                                     max_det=MAX_POINTS, verbose=False)):
            out[os.path.splitext(os.path.basename(p))[0]] = to_points(r.boxes.xyxy.cpu().numpy(), r.boxes.conf.cpu().numpy())
    return out


def train_rfdetr(ds, out, epochs):
    from rfdetr import RFDETRMedium
    if os.path.isfile(os.path.join(out, "TRAINED")): return out
    resume = os.path.join(out, "last.ckpt")
    m = RFDETRMedium(resolution=RF_RES)       # pretrained COCO weights from $RF_HOME/rf-detr-medium.pth (no download)
    m.train(dataset_dir=ds, output_dir=out, epochs=epochs, batch_size=RF_BATCH, grad_accum_steps=RF_ACCUM, resolution=RF_RES,
            num_workers=WORKERS, eval_interval=epochs, early_stopping=False, tensorboard=False, progress_bar=None, class_names=CLASSES,
            **({"resume": resume} if os.path.isfile(resume) else {}))
    open(os.path.join(out, "TRAINED"), "w").write(time.strftime("%Y-%m-%dT%H:%M:%S%z")); return out


def rfdetr_weights(out):
    """The last weights: the EMA of the final epoch if written, else the regular ones."""
    for f in ("last_ema.pth", "checkpoint_best_ema.pth", "checkpoint_best_regular.pth", "checkpoint_best_total.pth"):
        if os.path.isfile(os.path.join(out, f)): return os.path.join(out, f)
    raise FileNotFoundError(f"no RF-DETR weights in {out}: {sorted(os.listdir(out))}")


def predict_rfdetr(out, paths):
    from PIL import Image
    from rfdetr import RFDETRMedium
    w = rfdetr_weights(out); print("RF-DETR weights", w, flush=True)
    m = RFDETRMedium(pretrain_weights=w, resolution=RF_RES, num_classes=len(CLASSES)); res = {}
    for p in paths:
        d = m.predict(Image.open(p).convert("RGB"), threshold=0.001)
        res[os.path.splitext(os.path.basename(p))[0]] = to_points(d.xyxy, d.confidence)
    return res, w


def run(model, inp, epochs, frames_test, tag=""):
    name = f"{model}_{inp}{tag}"; work = os.environ.get("PBS_JOBFS") or os.path.join(ROOT, "work", "tmp")
    out = os.path.join(ROOT, "work", name); res = os.path.join(ROOT, "Results", name)
    os.makedirs(out, exist_ok=True); os.makedirs(res, exist_ok=True)
    t0 = time.time(); ds, tr_dir, te_dir = materialise(inp, work, frames_test)
    tr_paths = sorted(glob.glob(os.path.join(tr_dir, "*.png"))); te_paths = sorted(glob.glob(os.path.join(te_dir, "*.png")))
    if model == "yolo":
        w = train_yolo(ds, out, epochs or YOLO_EPOCHS); t1 = time.time()
        p_tr, p_te = predict_yolo(w, tr_paths), predict_yolo(w, te_paths)
        for f in ("args.yaml", "results.csv"):
            if os.path.isfile(os.path.join(out, "train", f)): shutil.copy(os.path.join(out, "train", f), res)
    else:
        train_rfdetr(ds, out, epochs or RF_EPOCHS); t1 = time.time()
        p_tr, w = predict_rfdetr(out, tr_paths); p_te, _ = predict_rfdetr(out, te_paths)
        for f in glob.glob(os.path.join(out, "*.json")) + glob.glob(os.path.join(out, "*.csv")) + glob.glob(os.path.join(out, "*.txt")):
            shutil.copy(f, res)
    np.savez_compressed(os.path.join(res, "points_train.npz"), **p_tr)
    np.savez_compressed(os.path.join(res, "points_test.npz"), **p_te)
    info = dict(model=model, input=inp, weights=w, threshold=THRESHOLD[model], epochs=epochs or (YOLO_EPOCHS if model == "yolo" else RF_EPOCHS),
                imgsz=YOLO_IMGSZ if model == "yolo" else RF_RES, train_frames=len(p_tr), test_frames=len(p_te),
                train_seconds=round(t1 - t0), predict_seconds=round(time.time() - t1),
                finished=time.strftime("%Y-%m-%dT%H:%M:%S%z"))
    json.dump(info, open(os.path.join(res, "run.json"), "w"), indent=1); print(json.dumps(info), flush=True)


if __name__ == "__main__":
    a = argparse.ArgumentParser(); s = a.add_subparsers(dest="cmd", required=True)
    r = s.add_parser("run"); r.add_argument("model", choices=["yolo", "rfdetr"]); r.add_argument("input", choices=["rgb", "lwir", "fuse30"])
    r.add_argument("--epochs", type=int); r.add_argument("--frames-test", type=int)
    r.add_argument("--tag", default="", help="suffix of the run name, e.g. _test for the short test (keeps it apart from the real run)")
    m = s.add_parser("materialise"); m.add_argument("input"); m.add_argument("work")
    x = a.parse_args()
    if x.cmd == "run": run(x.model, x.input, x.epochs, x.frames_test, x.tag)
    else: materialise(x.input, x.work)
