"""Height for size of painted calcifications, on the image. For each painted stroke: A = area (mm2), H = max of G inside the stroke minus the
median of G on the ring 2-5 px outside (G = Gaussian sigma 1 px of ln(raw+1)): the attenuation of the thickest chord, in log units.
A solid body is as thick as it is wide, so H grows with sqrt(A); an aggregate of fine grains covering the same area is only as thick as
its grains. Strokes inside target regions vs outside, by size class; AUC of H (low H = target). Usage: python reviews/P2_height.py"""
import json, numpy as np, scipy.ndimage as ndi
from skimage.measure import regionprops, label
rows = []
for i in range(1, 39):
    w = f'w{i:02d}'
    for im in ('CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior'):
        t = np.load(f'data/{w}/{im}_target.npz'); px = json.load(open(f'data/{w}/{im}.json'))['pixel_size_mm']
        lab = label(t['mc_mask'], connectivity=2); rm = t['region_mask']
        if lab.max() == 0: continue
        I = np.load(f'data/{w}/{im}.npy', mmap_mode='r')
        for p in regionprops(lab):
            a = p.area*px*px
            if a < 0.1: continue
            y0, x0, y1, x1 = p.bbox; y0, x0 = max(y0-12, 0), max(x0-12, 0); y1, x1 = y1+12, x1+12
            G = ndi.gaussian_filter(np.log(np.asarray(I[y0:y1, x0:x1], float)+1), 1.0); m = lab[y0:y1, x0:x1] == p.label
            ring = ndi.binary_dilation(m, iterations=5) & ~ndi.binary_dilation(m, iterations=2) & (lab[y0:y1, x0:x1] == 0)
            if ring.sum() < 10: continue
            cy, cx = map(int, p.centroid); rows.append((i, im.endswith('recent'), cy, cx, a, G[m].max()-np.median(G[ring]), bool(rm[cy, cx]), im))
R = np.array([r[:7] for r in rows], float)
def auc(x, y):  # P(x < y)
    return np.mean(x[:, None] < y[None, :]) + 0.5*np.mean(x[:, None] == y[None, :])
print('size class mm2 | target strokes n, H q25/50/75 | other strokes n, H q25/50/75 | AUC P(H target < H other) | same, other strokes of the SAME women only')
for lo, hi in ((0.1, 0.3), (0.3, 0.7), (0.7, 1.5), (1.5, 3), (3, 99), (1.5, 99)):
    s = (R[:, 4] >= lo) & (R[:, 4] < hi); T = R[s & (R[:, 6] == 1)]; N = R[s & (R[:, 6] == 0)]
    tw = set(R[R[:, 6] == 1][:, 0]); Ns = N[np.isin(N[:, 0], list(tw))]
    print(f'{lo:4.1f}-{hi:4.1f} | {len(T):3d} {np.quantile(T[:,5],[.25,.5,.75]).round(2)} | {len(N):3d} {np.quantile(N[:,5],[.25,.5,.75]).round(2)} | {auc(T[:,5], N[:,5]):.2f} | n {len(Ns)} AUC {auc(T[:,5], Ns[:,5]):.2f}')
print('strokes >= 1.5 mm2 in target regions:')
for r in rows:
    if r[4] >= 1.5 and r[6]: print(f'  w{r[0]:02d} {r[7]:10s} ({r[2]:4d},{r[3]:4d}) area {r[4]:5.2f} H {r[5]:.2f}')
print('strokes >= 1.5 mm2 outside target regions with H < 0.8:')
for r in rows:
    if r[4] >= 1.5 and not r[6] and r[5] < 0.8: print(f'  w{r[0]:02d} {r[7]:10s} ({r[2]:4d},{r[3]:4d}) area {r[4]:5.2f} H {r[5]:.2f}')
