"""Figures for the vessel construction (Reviewer P round 2).
Usage: python reviews/P2_vessel_figs.py w im cy cx [w im cy cx ...]
Writes /tmp/p2/vessel/site_<w>_<image>_<row>.png: 30x30 mm window; left image (local contrast),
right lines coloured by gap-tolerant length (>=2 mm blue, >=5 orange, >=12 red), paired walls
magenta, operator answered marks cyan circles, target contour yellow, operator region green."""
import sys, os, json
import numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
import os
D = 'data'; O = 'organiser_runs/round_2/outputs'; OUT = '/tmp/p2/vessel'
VAR = os.environ.get('P2V', '')  # variant maps (figure written to OUT with suffix _<VAR>)
MAPS = f'{OUT}/var_{VAR}/maps' if VAR else f'{OUT}/maps'


def fig(w, im, cy, cx):
    I = np.load(f'{D}/{w}/{im}.npy')
    px = json.load(open(f'{D}/{w}/{im}.json'))['pixel_size_mm']
    h = int(round(15 / px))
    H, W = I.shape
    y0, y1, x0, x1 = max(0, cy - h), min(H, cy + h), max(0, cx - h), min(W, cx + h)
    c = I[y0:y1, x0:x1].astype(float); del I
    m = np.load(f'{MAPS}/{w}_{im}.npz')
    idx = m['idx']; yy, xx = np.divmod(idx, W)
    s = (yy >= y0) & (yy < y1) & (xx >= x0) & (xx < x1)
    cls = np.zeros(c.shape, np.int8)
    L = m['L'][s].astype(float); pr = m['pr'][s]
    ly, lx = yy[s] - y0, xx[s] - x0
    cls[ly, lx] = np.where(L >= 12, 3, np.where(L >= 5, 2, np.where(L >= 2, 1, 0)))
    cls[ly[pr], lx[pr]] = 4
    t = np.load(f'{D}/{w}/{im}_target.npz'); o = np.load(f'{O}/{w}/{im}.npz')
    v = c[c > 0]; lo, hi = np.percentile(v if v.size else c, [1, 99.9])
    fig_, ax = plt.subplots(1, 2, figsize=(16, 8.3))
    ext = (x0, x1, y1, y0)
    for a in ax:
        a.imshow(c, cmap='gray', vmin=lo, vmax=hi, extent=ext, interpolation='nearest')
    a = ax[1]
    cm = ListedColormap([(0, 0, 0, 0), (0.2, 0.5, 1, 0.9), (1, 0.6, 0, 0.95), (1, 0, 0, 1), (1, 0, 1, 1)])
    a.imshow(cls, cmap=cm, vmin=-0.5, vmax=4.5, extent=ext, interpolation='nearest')
    gx = np.arange(x0, x1) + .5; gy = np.arange(y0, y1) + .5
    rm = t['region_mask'][y0:y1, x0:x1]
    if rm.any(): a.contour(gx, gy, rm, [0.5], colors='yellow', linewidths=1.2)
    rl = o['region_labels'][y0:y1, x0:x1]
    rs = o['region_scores']; rthr = float(o['region_threshold'])
    ans = np.isin(rl, np.flatnonzero(rs >= rthr) + 1)
    if ans.any(): a.contour(gx, gy, ans, [0.5], colors='lime', linewidths=1.2)
    mc = o['mc']; thr = float(o['mc_threshold'])
    if len(mc):
        q = (mc[:, 0] >= y0) & (mc[:, 0] < y1) & (mc[:, 1] >= x0) & (mc[:, 1] < x1) & (mc[:, 2] >= thr)
        a.scatter(mc[q, 1] + .5, mc[q, 0] + .5, s=40, facecolors='none', edgecolors='cyan', linewidths=0.8)
    a.set_xlim(x0, x1); a.set_ylim(y1, y0)
    ax[0].set_title(f'{w} {im} centre ({cy},{cx}), 30x30 mm, px {px} mm' + (f'  [variant {VAR}]' if VAR else ''))
    ax[1].set_title('lines: blue>=2 orange>=5 red>=12 mm, magenta paired walls; cyan op marks; yellow target; green op region', fontsize=9)
    plt.tight_layout(); plt.savefig(f'{OUT}/site_{w}_{im}_{cy}' + (f'_{VAR}' if VAR else '') + '.png', dpi=70); plt.close()


if __name__ == '__main__':
    a = sys.argv[1:]
    for i in range(0, len(a), 4):
        fig(a[i], a[i + 1], int(a[i + 2]), int(a[i + 3]))
