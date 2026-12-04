"""Reviewer S, check for finding 2.3: is the missed morning metal AT mine the one whose RIM lies in shadow?
Shadow mask as in S1_B_compute (blue chromaticity above Otsu AND luminance below Otsu, sigma=2). For each morning
target: shadow share on the narrow ring [1.0,1.4] r just outside the box half-size (the annulus [1,2] r of S1_B is
coarser). Recall by tercile of that share, per class.  usage: python reviews/S1_E_rimphase.py"""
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
        rows.append((c, bool(f), sh[m].mean(), sh.mean(), r))
for c in ('at_metal', 'at_plastic', 'ap_plastic', 'ap_metal'):
    a = [(f, s, g) for cc, f, s, g, r in rows if cc == c]; f = np.array([x[0] for x in a]); s = np.array([x[1] for x in a])
    print(f'{c}: n={len(a)} ring shadow share: found median {np.median(s[f]):.2f} (n={f.sum()}), missed median {np.median(s[~f]):.2f} (n={(~f).sum()}); frame share median {np.median([x[2] for x in a]):.2f}')
    for lo, hi in ((0, .2), (.2, .5), (.5, .8), (.8, 1.01)):
        k = (s >= lo) & (s < hi)
        if k.sum(): print(f'    ring shadow share [{lo},{hi}): n={k.sum()} recall {f[k].mean():.2f}')
