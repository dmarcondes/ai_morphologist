"""Labels of points of a frame: on a boxed mine (within 2 px of a box, as PROBLEM.md), on a mine of the lab's layout that has no
box in the frame (within max(6 px, projected half-size) of its projected position; the layout is the lab's instrument, exported by
s30_layout_export.py, not rebuilt by the writer), or on neither."""
import numpy as np, csv, os
from common import ROOT, box_dist
_S = None
def sites():
    global _S
    if _S is None:
        _S = {}
        for r in csv.DictReader(open(os.path.join(ROOT, 'writer/work/layout_export/sites.csv'))):
            if r['kind'] == 'removed_r3' or int(float(r['boxed'])) != 0: continue      # sites the lab removed; views that have a box
            y, x = float(r['y']), float(r['x'])
            if not (0 <= y < 512 and 0 <= x < 640): continue
            try: sz = float(r['exp_half_px'])
            except Exception: sz = 6.0
            _S.setdefault(r['frame'], []).append((y, x, sz if np.isfinite(sz) else 6.0, r['kind'] == 'probable_unboxed'))
    return _S
def label(f, boxes, y, x):
    """0 = on neither, 1 = on a box, 2 = on an unboxed site of the layout"""
    y = np.atleast_1d(y).astype(float); x = np.atleast_1d(x).astype(float); lab = np.zeros(len(y), int)
    for i in range(len(y)):
        if len(boxes) and box_dist(boxes, y[i], x[i]).min() <= 2: lab[i] = 1; continue
        for sy, sx, sz, _ in sites().get(f, []):
            if np.hypot(sy - y[i], sx - x[i]) <= max(6.0, sz): lab[i] = 2; break
    return lab

def on_probable(f, y, x):
    """True if the point lies on one of the two 'probable' sites that the lab added to its layout from the answers of an earlier
    operator (never boxed): for these the label 'on a site' is circular"""
    return any(pr and np.hypot(sy - y, sx - x) <= max(6.0, sz) for sy, sx, sz, pr in sites().get(f, []))
_REG = None
def registered(f):
    """True if the frame is one of the 185 that the lab's layout registers (the others have no sites)"""
    global _REG
    if _REG is None: _REG = {r['frame']: int(float(r['registered'])) == 1 for r in csv.DictReader(open(os.path.join(ROOT, 'writer/work/layout_export/frames.csv')))}
    return _REG[f]
