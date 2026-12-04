"""Internal structure of the large painted strokes, measured on the image (not on the drawing): inside each stroke of area >= A0 mm2,
G = Gaussian(sigma 1 px) of ln(raw+1); H = max of G in the stroke minus the median of G on the ring 2-5 px outside it;
number of regional maxima of G inside the stroke with dynamic >= F x H (h-maxima), F = 0.2, 0.3. A smooth single body has 1;
a body made of several grains fused in projection has several. Inside target regions vs outside; recent and prior images.
Usage: python reviews/P2_lobes_img.py [A0=0.5]"""
import sys, json, numpy as np, scipy.ndimage as ndi
from skimage.measure import regionprops, label
from skimage.morphology import h_maxima
A0 = float(sys.argv[1]) if len(sys.argv) > 1 else 0.5
rows = []
for i in range(1, 39):
    w = f'w{i:02d}'
    for im in ('CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior'):
        t = np.load(f'data/{w}/{im}_target.npz'); px = json.load(open(f'data/{w}/{im}.json'))['pixel_size_mm']
        lab = label(t['mc_mask'], connectivity=2); rm = t['region_mask']; I = None
        for p in regionprops(lab):
            a = p.area*px*px
            if a < A0: continue
            if I is None: I = np.load(f'data/{w}/{im}.npy', mmap_mode='r')
            y0, x0, y1, x1 = p.bbox; y0, x0 = max(y0-12, 0), max(x0-12, 0); y1, x1 = y1+12, x1+12
            G = ndi.gaussian_filter(np.log(np.asarray(I[y0:y1, x0:x1], float)+1), 1.0); m = lab[y0:y1, x0:x1] == p.label
            ring = ndi.binary_dilation(m, iterations=5) & ~ndi.binary_dilation(m, iterations=2) & (lab[y0:y1, x0:x1] == 0)
            if ring.sum() < 10: continue
            H = G[m].max()-np.median(G[ring])
            if H <= 0: continue
            n = [int(label(h_maxima(np.where(m, G, G[m].min()), f*H) > 0, connectivity=2).max()) for f in (0.2, 0.3)]
            cy, cx = map(int, p.centroid); rows.append((w, im, cy, cx, a, H, n[0], n[1], bool(rm[cy, cx])))
R = np.array([(r[4], r[5], r[6], r[7], r[8]) for r in rows])
for lo, hi in ((A0, 1.5), (1.5, 99), (A0, 99)):
    for nm, s in (('in target regions', R[:, 4] == 1), ('outside', R[:, 4] == 0)):
        x = R[s & (R[:, 0] >= lo) & (R[:, 0] < hi)]
        print(f'area {lo}-{hi} mm2, {nm:18s}: n {len(x):3d} | maxima (F=0.2) mean {x[:,2].mean():.2f}, >=2: {np.mean(x[:,2]>=2):.2f}, >=3: {np.mean(x[:,2]>=3):.2f} | (F=0.3) >=2: {np.mean(x[:,3]>=2):.2f}, >=3: {np.mean(x[:,3]>=3):.2f}')
print('strokes with >= 3 maxima at F=0.3:')
for r in rows:
    if r[7] >= 3: print(f'  {r[0]} {r[1]:10s} ({r[2]:4d},{r[3]:4d}) area {r[4]:5.2f} H {r[5]:.2f} maxima {r[6]}/{r[7]} {"TARGET" if r[8] else ""}')
print('named: ')
for r in rows:
    if (r[0], r[1]) in (('w01', 'MLO_recent'), ('w01', 'CC_recent'), ('w09', 'CC_recent'), ('w08', 'CC_recent'), ('w18', 'CC_recent'), ('w18', 'MLO_recent'), ('w09', 'CC_prior'), ('w08', 'CC_prior')):
        print(f'  {r[0]} {r[1]:10s} ({r[2]:4d},{r[3]:4d}) area {r[4]:5.2f} H {r[5]:.2f} maxima {r[6]}/{r[7]} {"TARGET" if r[8] else ""}')
