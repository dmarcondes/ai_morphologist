"""Quick look at one woman: the four images (display window on the breast), target regions (red contour), paint (cyan), and if a run
directory is given the answer regions (yellow circles) and the calcifications answered (green dots).
    python3 quicklook.py <woman> <out.png> [run_dir]"""
import sys, os, json, numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from scipy import ndimage as ndi
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
w, out = sys.argv[1], sys.argv[2]; run = sys.argv[3] if len(sys.argv) > 3 else None
fig, ax = plt.subplots(1, 4, figsize=(20, 7))
for a_, n in zip(ax, ('CC_prior', 'CC_recent', 'MLO_prior', 'MLO_recent')):
    a = np.load(f'{ROOT}/data/{w}/{n}.npy').astype(np.float32); t = np.load(f'{ROOT}/data/{w}/{n}_target.npz')
    s = a[::4, ::4]; v = s[s > 60]; lo, hi = np.percentile(v, [1, 99.8]) if v.size else (0, 4095)
    a_.imshow(s, cmap='gray', vmin=lo, vmax=hi); a_.set_title(f'{w} {n}'); a_.axis('off')
    if t['region_mask'].any(): a_.contour(t['region_mask'][::4, ::4], [0.5], colors='r', linewidths=1)
    mc = t['mc']
    if len(mc): a_.plot(mc[:, 1]/4, mc[:, 0]/4, 'c.', ms=3)
    if run:
        z = np.load(f'{run}/{w}/{n}.npz'); lab = z['region_labels']; m = z['mc']
        k = m[:, 2] >= float(z['mc_threshold'])
        a_.plot(m[k, 1]/4, m[k, 0]/4, 'g.', ms=1.5, alpha=0.6)
        for i, sc in enumerate(z['region_scores']):
            if sc < float(z['region_threshold']): continue
            mm = lab == i+1
            if mm.any(): a_.contour(mm[::4, ::4], [0.5], colors='y', linewidths=1.2)
plt.tight_layout(); plt.savefig(out, dpi=70); print(out)
