"""Form of the large painted strokes (area >= A0 mm2) on recent and prior images: solidity (area / area of convex hull) and number of lobes
(connected components of the stroke eroded to distance >= 0.6 x its maximal inscribed radius), inside target regions vs outside.
Paint is the readers' drawing; this is a first look at whether 'one body made of several fused grains' is a form that can be told from
'one smooth body'. Usage: python reviews/P2_lobes.py [A0=0.5]"""
import sys, json, numpy as np, scipy.ndimage as ndi
from skimage.measure import regionprops, label
A0 = float(sys.argv[1]) if len(sys.argv) > 1 else 0.5
rows = []
for i in range(1, 39):
    w = f'w{i:02d}'
    for im in ('CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior'):
        t = np.load(f'data/{w}/{im}_target.npz'); px = json.load(open(f'data/{w}/{im}.json'))['pixel_size_mm']
        lab = label(t['mc_mask'], connectivity=2); rm = t['region_mask']
        for p in regionprops(lab):
            a = p.area*px*px
            if a < A0: continue
            m = np.pad(p.image, 2); d = ndi.distance_transform_edt(m); nl = label(d >= 0.6*d.max(), connectivity=2).max()
            cy, cx = map(int, p.centroid); intar = bool(rm[cy, cx]) if rm.any() else False
            rows.append((w, im, cy, cx, a, p.solidity, nl, d.max()*px, intar, p.major_axis_length/max(p.minor_axis_length, 1)))
R = np.array([(r[4], r[5], r[6], r[7], r[8], r[9]) for r in rows])
for nm, s in (('in target regions', R[:, 4] == 1), ('outside', R[:, 4] == 0)):
    x = R[s]; print(f'{nm}: n {len(x)} | solidity q25/50/75 {np.quantile(x[:,1],[.25,.5,.75]).round(2)} | solidity<0.8: {np.mean(x[:,1]<0.8):.2f} | lobes>=2: {np.mean(x[:,2]>=2):.2f} lobes>=3: {np.mean(x[:,2]>=3):.2f} | inscribed radius mm q50 {np.median(x[:,3]):.2f}')
print('strokes in target regions:')
for r in rows:
    if r[8]: print(f'  {r[0]} {r[1]:10s} ({r[2]:4d},{r[3]:4d}) area {r[4]:5.2f} solidity {r[5]:.2f} lobes {r[6]} r_in {r[7]:.2f} elong {r[9]:.1f}')
print('outside, solidity < 0.8 or lobes >= 2:')
for r in rows:
    if not r[8] and (r[5] < 0.8 or r[6] >= 2): print(f'  {r[0]} {r[1]:10s} ({r[2]:4d},{r[3]:4d}) area {r[4]:5.2f} solidity {r[5]:.2f} lobes {r[6]} r_in {r[7]:.2f} elong {r[9]:.1f}')
