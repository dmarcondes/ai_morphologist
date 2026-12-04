"""Whole-image overview of the two recent views: python reviews/P2_whole.py w03 out.png
Downsampled x8; target regions yellow, paint red dots, operator answered regions lime, the lab's nipple (temporal.nipple on a coarse
threshold mask) as a cyan cross; for each target the Euclidean nipple distance and the column distance from the nipple (mm)."""
import sys, json, numpy as np, scipy.ndimage as ndi
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
sys.path.insert(0, 'operators/final'); sys.dont_write_bytecode = True
from temporal import nipple
w, out = sys.argv[1], sys.argv[2]; rnd = sys.argv[3] if len(sys.argv) > 3 else 'recent'
fig, ax = plt.subplots(1, 2, figsize=(14, 9))
for a, v in zip(ax, ['CC', 'MLO']):
    im = f'{v}_{rnd}'; I = np.load(f'data/{w}/{im}.npy'); px = json.load(open(f'data/{w}/{im}.json'))['pixel_size_mm']
    t = np.load(f'data/{w}/{im}_target.npz'); o = np.load(f'organiser_runs/round_2/outputs/{w}/{im}.npz')
    f = 8; S = I[::f, ::f].astype(float); M = ndi.binary_opening(S > np.percentile(S, 5) + 0.02*(S.max()-S.min()), iterations=3)
    lab, n = ndi.label(M); M = lab == (1 + np.argmax(ndi.sum(M, lab, range(1, n+1))))
    q = f*px; nip, side = nipple(M, q); ny, nx = nip[0]/px, nip[1]/px
    a.imshow(S, cmap='gray', vmin=np.percentile(S[M], 1), vmax=np.percentile(S[M], 99.9), extent=(0, I.shape[1], I.shape[0], 0))
    a.plot(nx, ny, 'c+', ms=18, mew=2)
    rm = t['region_mask']; lab, n = ndi.label(rm)
    if n:
        a.contour(np.arange(0, I.shape[1], f)+f/2, np.arange(0, I.shape[0], f)+f/2, rm[::f, ::f], [0.5], colors='y', linewidths=1)
        for cy, cx in ndi.center_of_mass(rm, lab, range(1, n+1)):
            a.text(cx+60, cy, f'T ({cy:.0f},{cx:.0f}) dn {np.hypot(cy-ny, cx-nx)*px:.0f} dcol {abs(cx-nx)*px:.0f} mm', color='y', fontsize=8)
    mc = t['mc']
    if len(mc): a.plot(mc[:, 1], mc[:, 0], 'r.', ms=2)
    rl = o['region_labels']; th = float(o['region_threshold'])
    for k, s in enumerate(o['region_scores']):
        if s >= th:
            cy, cx = ndi.center_of_mass(rl == k+1)
            a.plot(cx, cy, 'o', mfc='none', mec='lime', ms=14); a.text(cx+60, cy+90, f'op {s:.2f} dn {np.hypot(cy-ny, cx-nx)*px:.0f} dcol {abs(cx-nx)*px:.0f}', color='lime', fontsize=8)
    a.set_title(f'{w} {im}  px {px}  nipple ({ny:.0f},{nx:.0f})')
plt.tight_layout(); plt.savefig(out, dpi=80)
