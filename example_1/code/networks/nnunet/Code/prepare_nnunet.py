#!/usr/bin/env python3
"""Convert the 38 training women (recent CC and MLO images) to an nnU-Net v2 raw dataset, and write the 5-fold split
grouped by woman.

  python3 Code/prepare_nnunet.py raw    --data data --raw $nnUNet_raw
  python3 Code/prepare_nnunet.py splits --data data --preprocessed $nnUNet_preprocessed
  python3 Code/prepare_nnunet.py test   --data test_images --out test_raw     (on the author's order only)

Input, per woman: data/<w>/<view>_recent.npy (uint16), <view>_recent.json (pixel_size_mm), <view>_recent_target.npz
(region_mask). One case per image: <w>_<view>. Label 1 = suspicious region (inside the radiologists' circle).
Already written files are skipped, so the script can be run again."""
import argparse, json, os, random
import numpy as np

DATASET = "Dataset901_CyprusRegions"
VIEWS = ("CC", "MLO")
SEED = 20261117


def women(data):
    return sorted(d for d in os.listdir(data) if os.path.isdir(os.path.join(data, d)))


def write_nifti(arr, ps, path):
    """Written to a temporary folder beside the target folder, then moved, so that a killed job never leaves a
    partial file that nnU-Net would read as a case."""
    import SimpleITK as sitk
    tmpd = os.path.join(os.path.dirname(os.path.dirname(path)), "tmp_write"); os.makedirs(tmpd, exist_ok=True)
    tmp = os.path.join(tmpd, os.path.basename(path))
    img = sitk.GetImageFromArray(arr)          # 2D array (rows, cols) -> 2D image
    img.SetSpacing((float(ps), float(ps)))      # (x, y) in mm
    sitk.WriteImage(img, tmp, useCompression=True)
    os.replace(tmp, path)


def cmd_raw(a):
    base = os.path.join(a.raw, DATASET)
    it, lt = os.path.join(base, "imagesTr"), os.path.join(base, "labelsTr")
    os.makedirs(it, exist_ok=True); os.makedirs(lt, exist_ok=True)
    n = 0
    for w in women(a.data):
        for v in VIEWS:
            case = f"{w}_{v}"; n += 1
            fi, fl = os.path.join(it, case + "_0000.nii.gz"), os.path.join(lt, case + ".nii.gz")
            if os.path.exists(fi) and os.path.exists(fl):
                continue
            img = np.load(os.path.join(a.data, w, f"{v}_recent.npy"))
            ps = json.load(open(os.path.join(a.data, w, f"{v}_recent.json")))["pixel_size_mm"]
            reg = np.load(os.path.join(a.data, w, f"{v}_recent_target.npz"))["region_mask"]
            assert img.ndim == 2 and img.shape == reg.shape, (case, img.shape, reg.shape)
            write_nifti(img.astype(np.uint16), ps, fi)
            write_nifti(reg.astype(np.uint8), ps, fl)
            print("wrote", case, img.shape, ps, int(reg.sum()), flush=True)
    dj = {"channel_names": {"0": "mammogram"},          # not "CT": nnU-Net uses z-score normalisation per image
          "labels": {"background": 0, "region": 1},
          "numTraining": n, "file_ending": ".nii.gz",
          "description": "Cyprus: 38 training women, recent CC and MLO; label 1 = suspicious region"}
    json.dump(dj, open(os.path.join(base, "dataset.json"), "w"), indent=1)
    print("dataset.json:", n, "cases")


def positive(data, w):
    return any(np.load(os.path.join(data, w, f"{v}_recent_target.npz"))["region_mask"].any() for v in VIEWS)


def cmd_splits(a):
    W = women(a.data); pos = [w for w in W if positive(a.data, w)]; neg = [w for w in W if w not in pos]
    rng = random.Random(SEED); rng.shuffle(pos); rng.shuffle(neg)
    folds = [[] for _ in range(5)]
    for i, w in enumerate(pos): folds[i % 5].append(w)
    for i, w in enumerate(neg): folds[4 - i % 5].append(w)   # fill from the other end so fold sizes even out
    splits = []
    for k in range(5):
        val = sorted(f"{w}_{v}" for w in folds[k] for v in VIEWS)
        tr = sorted(f"{w}_{v}" for j in range(5) if j != k for w in folds[j] for v in VIEWS)
        assert not set(val) & set(tr)
        splits.append({"train": tr, "val": val})
    d = os.path.join(a.preprocessed, DATASET); os.makedirs(d, exist_ok=True)
    p = os.path.join(d, "splits_final.json")
    if os.path.exists(p) and json.load(open(p)) != splits:
        raise SystemExit(f"{p} exists and differs from the fixed split: not overwritten")
    json.dump(splits, open(p, "w"), indent=1)
    for k, f in enumerate(folds):
        print(f"fold {k}: {len(f)} women ({sum(w in pos for w in f)} with a region): {' '.join(sorted(f))}")
    json.dump({"folds": [sorted(f) for f in folds], "positive": sorted(pos)}, open(os.path.join(d, "folds_by_woman.json"), "w"), indent=1)


def cmd_test(a):
    os.makedirs(a.out, exist_ok=True)
    for w in women(a.data):
        for v in VIEWS:
            fi = os.path.join(a.out, f"{w}_{v}_0000.nii.gz")
            if os.path.exists(fi): continue
            img = np.load(os.path.join(a.data, w, f"{v}_recent.npy"))
            ps = json.load(open(os.path.join(a.data, w, f"{v}_recent.json")))["pixel_size_mm"]
            write_nifti(img.astype(np.uint16), ps, fi)
            print("wrote", w, v, flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("cmd", choices=["raw", "splits", "test"])
    p.add_argument("--data", required=True); p.add_argument("--raw"); p.add_argument("--preprocessed"); p.add_argument("--out")
    a = p.parse_args()
    {"raw": cmd_raw, "splits": cmd_splits, "test": cmd_test}[a.cmd](a)
