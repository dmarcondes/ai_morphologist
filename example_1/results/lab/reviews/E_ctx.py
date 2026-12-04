"""E_ctx.py: wide-context view of single answered calcifications (reviewer E).
usage: python3 E_ctx.py out.png half w:image:y:x [...]  -> per point: full-image thumbnail with mark, 2*half crop (global stretch), 61 px crop (local stretch)."""
import sys, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
L = '/lab'
out, half, pts = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
fig, ax = plt.subplots(len(pts), 3, figsize=(15, 5*len(pts)), squeeze=False)
for i, p in enumerate(pts):
    w, im, y, x = p.split(':'); y, x = int(float(y)), int(float(x))
    a = np.load(f'{L}/data/{w}/{im}.npy').astype(float)
    o = np.load(f'{L}/organiser_runs/round_1/outputs/{w}/{im}.npz'); mc = o['mc']; ans = mc[mc[:, 2] >= o['mc_threshold']]
    pm = np.load(f'{L}/data/{w}/{im}_target.npz')['mc_mask']
    ax[i, 0].imshow(a[::8, ::8], cmap='gray'); ax[i, 0].plot(x/8, y/8, 'r+', ms=20); ax[i, 0].set_title(f'{w} {im} whole, ({y},{x}) shape {a.shape}')
    for j, h in ((1, half), (2, 30)):
        y0, y1, x0, x1 = max(y-h, 0), min(y+h+1, a.shape[0]), max(x-h, 0), min(x+h+1, a.shape[1])
        c = a[y0:y1, x0:x1]; lo, hi = np.percentile(c, [1, 99.8])
        ax[i, j].imshow(c, cmap='gray', vmin=lo, vmax=hi, extent=(x0-.5, x1-.5, y1-.5, y0-.5))
        s = ans[(ans[:, 0] >= y0) & (ans[:, 0] < y1) & (ans[:, 1] >= x0) & (ans[:, 1] < x1)]
        ax[i, j].scatter(s[:, 1], s[:, 0], s=60 if j == 1 else 200, facecolors='none', edgecolors='c')
        if pm[y0:y1, x0:x1].any(): ax[i, j].contour(np.arange(x0, x1), np.arange(y0, y1), pm[y0:y1, x0:x1], [0.5], colors='r', linewidths=.6)
        ax[i, j].set_title(f'{2*h+1} px, stretch {lo:.0f}-{hi:.0f}')
plt.tight_layout(); plt.savefig(out, dpi=60)
