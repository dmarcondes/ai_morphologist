#!/usr/bin/env python3
"""Organiser: AMLID (Zenodo 18001447, archive "landmine_final - Copy.7z", extracted) to the units the lab and the scorer read.

A frame is one capture of one flight: the archive keeps it at 11 fusion levels (folders <k>_lwir); level 0 is the
visible image and level 100 the thermal display image, registered to it. Only these two are kept; the blends between
them are derived from them. Frames of the archive's main folders and of its elevation_test folder are pooled, then split
by season (PROBLEM.md):
  train  every January frame (morning, noon, afternoon)   units f0001...   (the lab's data)
  test   every May frame (morning, noon, afternoon)       units t001...    (sealed)
Units are numbered in the order of (condition, folder, frame number), so consecutive units are usually consecutive
captures; the names say nothing else. For each unit, <out>/<split>/<unit>/:
  rgb.npy            uint8 (512, 640, 3), the decoded JPEG of level 0, unchanged
  lwir.npy           uint8 (512, 640, 3), the decoded JPEG of level 100, unchanged (grey or colour palette, as delivered)
  frame.json         {"rows", "cols", "month", "time_of_day"}
  frame_target.npz   boxes: int32 (n, 4) [y0, x0, y1, x1], inclusive 0-based pixel indices of the arrays;
                     classes: str (n,) in {ap_plastic, ap_metal, at_plastic, at_metal}
The boxes are read from level 0's XML, written by labelImg: its xmin..xmax, ymin..ymax are the pixels the box covers,
except that labelImg clamps a minimum below 1 to 1 and a maximum at the far edge to the width or height (640, 512), one
past the last pixel. So 1 at the near edge is read as 0 and the far edge is clipped to 639 / 511. the script checks that every level's XML of the frame has the same boxes and
reports any frame where they differ. A frame missing level 0 or level 100 is left out (reported).
Also <out>/manifest.json ({"train": [unit...], "test": {unit: source}, "train_sources": {unit: source},
"left_out": [...], "box_mismatch": [...]}) and <out>/sha256.txt.
Usage: amlid_prepare.py "<extracted folder 'landmine_final - Copy'>" <out>"""
import glob, hashlib, json, os, re, sys
import xml.etree.ElementTree as ET
import numpy as np
from PIL import Image

SRC, OUT = sys.argv[1], sys.argv[2]
if os.path.exists(OUT): sys.exit(f"{OUT} exists; refusing to overwrite")
COND = ["Jan_Morning", "Jan_Noon", "Jan_Afternoon", "May_Morning", "May_Noon", "May_Afternoon"]
SPLIT = {"Jan_Morning": "train", "Jan_Noon": "train", "Jan_Afternoon": "train",
         "May_Morning": "test", "May_Noon": "test", "May_Afternoon": "test"}
CLASSES = {"ap_plastic", "ap_metal", "at_plastic", "at_metal"}
H, W = 512, 640


def frames():
    """{(condition, folder relative to SRC without the level, stem): {level: jpg path}}"""
    F = {}
    for p in glob.glob(os.path.join(SRC, "**", "*_lwir", "*.jpg"), recursive=True):
        rel = os.path.relpath(p, SRC).split(os.sep)
        lev = [x for x in rel if re.fullmatch(r"\d+_lwir", x)][-1]
        cond = [c for c in COND if c in rel][0]
        folder = "/".join(x for x in rel[:-1] if x != lev)
        F.setdefault((cond, folder, os.path.splitext(rel[-1])[0]), {})[int(lev.split("_")[0])] = p
    return F


def boxes(xml):
    r = ET.parse(xml).getroot(); B, K = [], []
    for o in r.findall("object"):
        b = o.find("bndbox"); k = o.findtext("name").strip()
        if k not in CLASSES: raise ValueError(f"{xml}: class {k}")
        x0, y0, x1, y1 = (int(round(float(b.findtext(t)))) for t in ("xmin", "ymin", "xmax", "ymax"))
        y0, x0 = (0 if y0 <= 1 else y0), (0 if x0 <= 1 else x0)          # labelImg's clamp of the near edge
        y1, x1 = min(y1, H - 1), min(x1, W - 1)                           # its far edge (= height, width): last pixel
        y1, x1 = max(y1, y0), max(x1, x0)
        B.append([y0, x0, y1, x1]); K.append(k)
    return np.array(B, np.int32).reshape(-1, 4), np.array(K)


def key(k):
    cond, folder, stem = k
    n = [int(x) for x in re.findall(r"\d+", stem)]
    return (COND.index(cond), folder, n, stem)


F = frames(); man = {"train": [], "test": {}, "train_sources": {}, "left_out": [], "box_mismatch": []}
cnt = {"train": 0, "test": 0}; sums = []
for k in sorted(F, key=key):
    lv = F[k]; cond, folder, stem = k
    if 0 not in lv or 100 not in lv: man["left_out"].append(f"{folder}/{stem} (levels {sorted(lv)})"); continue
    b0, k0 = boxes(lv[0][:-4] + ".xml")
    for L, p in lv.items():
        x = p[:-4] + ".xml"
        if not os.path.isfile(x): continue
        b, kk = boxes(x)
        if b.shape != b0.shape or (b != b0).any() or list(kk) != list(k0):
            man["box_mismatch"].append(f"{folder}/{stem} level {L}"); break
    s = SPLIT[cond]; cnt[s] += 1
    u = {"train": f"f{cnt[s]:04d}", "test": f"t{cnt[s]:03d}"}[s]
    src = f"{folder}/<level>_lwir/{stem}.jpg"
    if s == "train": man["train"].append(u); man["train_sources"][u] = src
    else: man[s][u] = src
    rgb = np.asarray(Image.open(lv[0]).convert("RGB"), np.uint8); lw = np.asarray(Image.open(lv[100]).convert("RGB"), np.uint8)
    assert rgb.shape == lw.shape == (512, 640, 3), k
    d = os.path.join(OUT, s, u); os.makedirs(d)
    np.save(os.path.join(d, "rgb.npy"), rgb); np.save(os.path.join(d, "lwir.npy"), lw)
    mon, tod = cond.split("_")
    json.dump({"rows": 512, "cols": 640, "month": {"May": "May", "Jan": "January"}[mon], "time_of_day": tod.lower()},
              open(os.path.join(d, "frame.json"), "w"), indent=1)
    np.savez_compressed(os.path.join(d, "frame_target.npz"), boxes=b0, classes=k0)
    for f in ("rgb.npy", "lwir.npy", "frame.json", "frame_target.npz"):
        p = os.path.join(d, f); sums.append(f"{hashlib.sha256(open(p, 'rb').read()).hexdigest()}  {s}/{u}/{f}")
json.dump(man, open(os.path.join(OUT, "manifest.json"), "w"), indent=1)
open(os.path.join(OUT, "sha256.txt"), "w").write("\n".join(sums) + "\n")
print(json.dumps({**cnt, "left_out": len(man["left_out"]), "box_mismatch": len(man["box_mismatch"])}))
