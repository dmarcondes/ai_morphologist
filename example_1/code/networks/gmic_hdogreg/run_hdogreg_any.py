"""Organiser only. Run released HDoGReg (INbreast weights, released parameters) on Cyprus units.
python run_hdogreg.py <split> <out_dir> [unit ...]
Per image: Cyprus 12-bit -> per-image affine map of tissue p1/p99 onto INbreast tissue range (14500/30000), air -> 15.
Output per image: npz with mc (N,3: y, x, score=max FPN response in the component), final mask, fpn map (uint16)."""
import sys, os, json, time, numpy as np, torch
sys.path.insert(0, "/home/user/medical_data/networks/HDoGReg")
np.float = float  # numpy>=1.24 compatibility for hdogreg/image.py
from scipy import ndimage
from hdogreg.image import delineate_breast, blob_detector_hdog, hybrid_approach
import importlib.util
import segmentation_models_pytorch as smp, albumentations as albu
DATA = "/home/user/medical_data/cyprus/prepared"; VIEWS = ("CC_recent", "MLO_recent")   # test: recent views only (regions and women)
torch.set_num_threads(int(os.environ.get("THREADS", "6")))
# FPN helpers copied from infer_FPN.py (predict_from_large_image, preprocessing)
spec = importlib.util.spec_from_file_location("ifpn_src", "/home/user/medical_data/networks/HDoGReg/infer_FPN.py")
src = open(spec.origin).read(); cut = src.index("config_fname = ")
ns = {"DEVICE": "cpu"}; exec(compile(src[:cut], "infer_FPN_head", "exec"), ns)
preprocessing_fn = smp.encoders.get_preprocessing_fn('inceptionv4', 'imagenet'); preprocessing_fn.keywords.update({'mean': [0.5], 'std': [0.5]})
prep = ns["get_preprocessing"](preprocessing_fn)
model = smp.FPN(encoder_name="inceptionv4", encoder_weights=None, classes=1, activation="sigmoid", in_channels=1)
model.load_state_dict(torch.load("/home/user/medical_data/networks/HDoGReg/models/trainedFPN_state_dict.pt", map_location="cpu")); model.eval()
def to_inbreast(a):
    t = a[(a > 50) & (a < 4090)].astype(np.float64); p1, p99 = np.percentile(t, [1, 99])
    x = 14500 + (a.astype(np.float64) - p1) * (30000 - 14500) / max(p99 - p1, 1)
    x = np.clip(x, 16, 65535); x[a == 0] = 15
    return x.astype(np.uint16)
def run_image(a):
    x16 = to_inbreast(a); img = x16 / 65535.0
    try:
        breast = delineate_breast(img)
    except IndexError:   # released code assumes >= 2 components; fall back to its own rule's intent: largest non-air component
        lab, n = ndimage.label(x16 > 15); sizes = ndimage.sum(np.ones_like(lab), lab, range(1, n + 1))
        breast = ndimage.binary_fill_holes(lab == 1 + int(np.argmax(sizes))); print("  breast fallback used", flush=True)
    blob = blob_detector_hdog(img, min_sigma=1.18, max_sigma=3.1, hessian_thr=1.4, threshold=0.006, overlap=1.0)
    im8 = np.expand_dims((x16 >> 8).astype(np.uint8), 2); t = torch.from_numpy(prep(image=im8)["image"])
    with torch.no_grad():
        pred = ns["predict_from_large_image"](model, t, kernel_size=512, overlap=128, batch_size=4).cpu().squeeze().numpy()
    pred = np.round(pred * 65535).astype(np.uint32) / 65535.0          # the released pipeline's PNG round trip
    final = hybrid_approach(pred >= 0.00031622776601683794, breast.astype(float), blob.astype(float),
                            hybrid_combining='overlap_based_combining', hybrid_combining_overlap=0.3)
    lab, n = ndimage.label(final > 0)
    mc = np.zeros((0, 3))
    if n:
        c = np.array(ndimage.center_of_mass(final > 0, lab, range(1, n + 1))); s = np.array(ndimage.maximum(pred, lab, range(1, n + 1)))
        mc = np.column_stack([c, s])
    return mc, final > 0, (np.clip(pred, 0, 1) * 65535).astype(np.uint16)
if __name__ == "__main__":
    split, out = sys.argv[1], sys.argv[2]; units = sys.argv[3:] or sorted(os.listdir(split if split.startswith("/") else f"{DATA}/{split}"))
    for u in units:
        os.makedirs(f"{out}/{u}", exist_ok=True)
        for v in VIEWS:
            f = f"{out}/{u}/{v}.npz"
            if os.path.exists(f): continue
            t0 = time.time(); mc, mask, pred = run_image(np.load(f"{split}/{u}/{v}.npy" if split.startswith("/") else f"{DATA}/{split}/{u}/{v}.npy"))
            np.savez_compressed(f, mc=mc, mask=mask, fpn=pred)
            print(u, v, "detections", len(mc), "sec", round(time.time() - t0, 1), flush=True)
