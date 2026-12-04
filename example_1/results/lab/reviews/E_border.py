"""E_border.py (reviewer E): where the answered calcifications lie relative to the array border and to the breast edge.
Uses a copy of the operator's breast_mask (detect.py) in /tmp/reviewE/border/op. Output: /tmp/reviewE/border/border.csv + summary."""
import sys, json, numpy as np
from scipy import ndimage as ndi
sys.path.insert(0, '/tmp/reviewE/border/op')
from detect import breast_mask, field
L = '/lab'; IM = ['CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior']
rows = []
for i in range(1, 39):
    w = f'w{i:02d}'
    for im in IM:
        a = np.load(f'{L}/data/{w}/{im}.npy'); px = json.load(open(f'{L}/data/{w}/{im}.json'))['pixel_size_mm']
        o = np.load(f'{L}/organiser_runs/round_1/outputs/{w}/{im}.npz'); mc = o['mc']; ans = mc[mc[:, 2] >= o['mc_threshold']]
        if not len(ans): continue
        r0, r1, c0, c1 = field(a); m = breast_mask(a[r0:r1, c0:c1]); M = np.zeros(a.shape, bool); M[r0:r1, c0:c1] = m
        ds = ndi.distance_transform_edt(M[::2, ::2])*2*px          # mm to the breast edge (coarse)
        pm = np.load(f'{L}/data/{w}/{im}_target.npz')['mc_mask']; dp = ndi.distance_transform_edt(~pm) if pm.any() else None
        for y, x, s in ans:
            yi, xi = int(y), int(x)
            db = min(y, x, a.shape[0]-1-y, a.shape[1]-1-x)*px
            rows.append((w, im, yi, xi, s, db, ds[min(yi//2, ds.shape[0]-1), min(xi//2, ds.shape[1]-1)], -1 if dp is None else dp[yi, xi]))
np.savetxt('/tmp/reviewE/border/border.csv', np.array(rows, dtype=object), fmt='%s', delimiter=',', header='w,im,y,x,score,d_array_border_mm,d_breast_edge_mm,d_paint_px')
A = np.array([r[4:] for r in rows], float)
print('answers', len(A))
for t in (1, 2, 3, 5): print(f'within {t} mm of the array border: {(A[:,1]<t).sum()}   within {t} mm of the breast edge: {(A[:,2]<t).sum()}  (of which >6px from paint: {((A[:,2]<t)&((A[:,3]>6)|(A[:,3]<0))).sum()})')
