"""Reviewer S, reply 1: does the rim-shadow table of S1_E_rimphase.py survive stratifying by size?
(P: the metal dome 'morning 10' is found large and missed small.)  usage: python reviews/S1_F_rimphase_size.py"""
import sys, numpy as np
from scipy import ndimage as ndi
from skimage.filters import threshold_otsu
sys.path.insert(0, '/lab/reviews')
from S1_view import load, match
rows = []
for i in range(1, 76):
    fid = f'f{i:04d}'; rgb, lw, boxes, cls, mines, thr = load(fid); found, _, _ = match(boxes, mines, thr)
    R, G, B = [rgb[..., k].astype(float) for k in range(3)]
    Ls = ndi.gaussian_filter((R + G + B) / 3, 2); bs = ndi.gaussian_filter(B / (R + G + B + 1), 2)
    sh = (bs > threshold_otsu(bs[::2, ::2])) & (Ls < threshold_otsu(Ls[::2, ::2]))
    yy, xx = np.mgrid[:512, :640]
    for (y0, x0, y1, x1), c, f in zip(boxes, cls, found):
        r = .5 * np.sqrt((y1 - y0 + 1) * (x1 - x0 + 1)); d = np.hypot(yy - (y0 + y1) / 2, xx - (x0 + x1) / 2)
        m = (d >= r) & (d <= 1.4 * r)
        if m.sum() < 20: continue
        rows.append((c, bool(f), sh[m].mean(), r))
for c in ('at_metal', 'ap_plastic', 'at_plastic'):
    a = [(f, s, r) for cc, f, s, r in rows if cc == c]; f = np.array([x[0] for x in a]); s = np.array([x[1] for x in a]); r = np.array([x[2] for x in a])
    print(c, 'n', len(a), 'corr(shadow share, r) %.2f' % np.corrcoef(s, r)[0, 1])
    for rl, rh in ((0, 9), (9, 13), (13, 99)):
        k = (r >= rl) & (r < rh)
        if k.sum() < 5: continue
        line = f'   r in [{rl},{rh}): n={k.sum()} recall {f[k].mean():.2f} |'
        for lo, hi in ((0, .2), (.2, .5), (.5, .8), (.8, 1.01)):
            q = k & (s >= lo) & (s < hi)
            line += f' share[{lo},{hi}): {f[q].mean():.2f} ({q.sum()})' if q.sum() else f' share[{lo},{hi}): - (0)'
        print(line)
