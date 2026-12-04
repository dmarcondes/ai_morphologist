"""Objects of the operator in each target region of the training data: how many, how strong, how close together.

usage: target_geometry.py [runs_dir] [data_dir] [out_txt]

For each of the target regions (8-connected components of region_mask on the recent images): the objects of the saved run
(internals.pkl: o, S) that lie in the zone (dskin >= 6 mm) inside the region or within 2 mm of it; for the thresholds
t = -3, -1.5, 0: their number k_t, the number n(t) of objects of the zone of the whole image with S >= t, and r3_t = the
smallest radius (mm) of a disc centred on one of them that holds three of them (distance to its second nearest neighbour,
minimum over the objects). 'missed' = target region not found by the final run (work/m_errors.txt). Nothing is fitted."""
import os, sys, json, pickle, glob
import numpy as np
from scipy import ndimage as ndi

runs = sys.argv[1] if len(sys.argv) > 1 else 'work/runs/final'
data = sys.argv[2] if len(sys.argv) > 2 else '../data'
out = sys.argv[3] if len(sys.argv) > 3 else 'work/target_geometry.txt'
MISSED = {('w01', 'MLO_recent'), ('w03', 'MLO_recent'), ('w08', 'CC_recent'), ('w09', 'CC_recent'), ('w11', 'MLO_recent')}
cols = json.load(open(os.path.join(runs, 'columns.json')))['COLS']; DS = cols.index('dskin')
L = []
def P(*a):
    s = ' '.join(str(x) for x in a); print(s); L.append(s)
TH = (-3.0, -1.5, 0.0)
P('woman image       #  area_mm2 |' + '|'.join(f'  t={t:4.1f}: k   n(t)  r3_mm ' for t in TH) + '| missed')
rows = []
for d in sorted(glob.glob(os.path.join(data, 'w*'))):
    w = os.path.basename(d); I = pickle.load(open(os.path.join(runs, w, 'internals.pkl'), 'rb'))
    for n in ('CC_recent', 'MLO_recent'):
        tm = np.load(os.path.join(d, n+'_target.npz'))['region_mask']; px = json.load(open(os.path.join(d, n+'.json')))['pixel_size_mm']
        lab, nl = ndi.label(tm > 0, np.ones((3, 3)))
        if nl == 0: continue
        r = I[n]; o, S = r['o'], r['S']; zone = o[:, DS] >= 6.0
        y = np.clip(np.rint(o[:, 0]).astype(int), 0, tm.shape[0]-1); x = np.clip(np.rint(o[:, 1]).astype(int), 0, tm.shape[1]-1)
        for j in range(1, nl+1):
            near = ndi.distance_transform_edt(lab != j)*px <= 2.0
            inr = near[y, x] & zone
            cell = []; rec = []
            for t in TH:
                sel = inr & (S >= t); k = int(sel.sum()); nt = int((zone & (S >= t)).sum()); r3 = np.nan
                if k >= 3:
                    p = o[sel][:, :2]*px; D = np.sort(np.hypot(p[:, None, 0]-p[None, :, 0], p[:, None, 1]-p[None, :, 1]), axis=1)
                    r3 = float(D[:, 2].min())
                cell.append(f'       {k:3d}  {nt:4d}  {r3:6.2f} '); rec += [k, nt, r3]
            miss = (w, n) in MISSED and nl == 1
            if (w, n) in MISSED and nl > 1: P('  note: missed image with several target regions:', w, n)
            P(f'{w}   {n:10s} {j:2d}  {(lab == j).sum()*px*px:7.1f} |' + '|'.join(cell) + '| ' + ('MISSED' if miss else ''))
            rows.append([miss]+rec)
R = np.array(rows, float)
P(f'\ntarget regions: {len(R)}; missed: {int(R[:, 0].sum())}')
for i, t in enumerate(TH):
    k = R[:, 1+3*i]; r3 = R[:, 3+3*i]; m = R[:, 0] > 0
    P(f't = {t:4.1f}: regions with k < 3: {int((k < 3).sum())} (missed among them {int((m & (k < 3)).sum())}); '
      f'k >= 3: found {int((~m & (k >= 3)).sum())}, missed {int((m & (k >= 3)).sum())}; r3 of the found: median {np.nanmedian(r3[~m]):.2f}, max {np.nanmax(r3[~m]):.2f}; of the missed: {np.round(r3[m], 2)}')
open(out, 'w').write('\n'.join(L)+'\n')
