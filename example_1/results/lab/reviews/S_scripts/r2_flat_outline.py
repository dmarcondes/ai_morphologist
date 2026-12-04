"""r2_flat_outline: shape / outline measures of the image's own bright body for the 181 painted strokes of area >= 1.5 mm2.
Stroke list, A (area), H, ring/base and in-target rule copied verbatim from reviews/S_scripts/r2_flat_strokes.py
(itself copied from reviews/P2_height.py). Read-only on the lab. Reads data/w01..w38 only. Writes only:
  reviews/S_results/r2_flat_outline.md, reviews/S_results/r2_flat_outline.csv
Usage: cd /tmp && python3 /lab/reviews/S_scripts/r2_flat_outline.py
(not -I: skimage is installed in the user site-packages, which -I disables)"""
import json, os, numpy as np, scipy.ndimage as ndi
from skimage.measure import regionprops, label
from skimage.morphology import h_maxima
from scipy.spatial import ConvexHull

LAB = '/lab'
RES = f'{LAB}/reviews/S_results/r2_flat_outline'
IMS = ('CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior')


def feret(coords):
    """max Feret (length) and extent perpendicular to it (width), in px, using pixel-corner convex hull."""
    c = np.concatenate([coords + d for d in ([-.5, -.5], [-.5, .5], [.5, -.5], [.5, .5])]).astype(float)
    h = c[ConvexHull(c).vertices]
    D = np.linalg.norm(h[:, None] - h[None], axis=2)
    i, j = np.unravel_index(D.argmax(), D.shape)
    u = (h[j] - h[i]) / D[i, j]; v = np.array([-u[1], u[0]])
    p = h @ v
    return D[i, j], p.max() - p.min()


# ---------------- 1. per-stroke table, copied verbatim from reviews/S_scripts/r2_flat_strokes.py ----------------
rows = []
meta = {}   # (i, im) -> dict(px, has_target)
for i in range(1, 39):
    w = f'w{i:02d}'
    for im in IMS:
        t = np.load(f'{LAB}/data/{w}/{im}_target.npz'); px = json.load(open(f'{LAB}/data/{w}/{im}.json'))['pixel_size_mm']
        lab = label(t['mc_mask'], connectivity=2); rm = t['region_mask']
        meta[(i, im)] = dict(px=px, has_target=bool(rm.any()))
        if lab.max() == 0: continue
        I = np.load(f'{LAB}/data/{w}/{im}.npy', mmap_mode='r')
        edt = ndi.distance_transform_edt(~rm) if rm.any() else None
        for p in regionprops(lab):
            a = p.area*px*px
            if a < 0.1: continue
            y0, x0, y1, x1 = p.bbox; y0, x0 = max(y0-12, 0), max(x0-12, 0); y1, x1 = y1+12, x1+12
            G = ndi.gaussian_filter(np.log(np.asarray(I[y0:y1, x0:x1], float)+1), 1.0); m = lab[y0:y1, x0:x1] == p.label
            ring = ndi.binary_dilation(m, iterations=5) & ~ndi.binary_dilation(m, iterations=2) & (lab[y0:y1, x0:x1] == 0)
            if ring.sum() < 10: continue
            cy, cx = map(int, p.centroid)
            H = G[m].max()-np.median(G[ring])
            extra = {}
            if a >= 1.5:
                L, Wd = feret(p.coords)
                extra = dict(feret_mm=L*px, perp_mm=Wd*px, major_mm=p.axis_major_length*px, minor_mm=p.axis_minor_length*px,
                             dist_mm=(edt[cy, cx]*px if edt is not None else np.nan), cyf=p.centroid[0], cxf=p.centroid[1])
            rows.append(dict(i=i, recent=im.endswith('recent'), cy=cy, cx=cx, a=a, H=H, inT=bool(rm[cy, cx]), im=im, **extra))
big = [r for r in rows if r['a'] >= 1.5]
A = [r for r in big if not r['inT'] and r['H'] < 0.8]
B = [r for r in big if r['inT']]
C = [r for r in big if not r['inT'] and r['H'] >= 0.8]


# ---------------- 2. new measures (second pass over the same strokes, same definitions) ----------------
def solidity(mask):
    """pixel area / pixel area of convex hull image (skimage regionprops solidity) of a single-component mask."""
    return regionprops(mask.astype(np.uint8))[0].solidity


def edt_padded(mask):
    """Euclidean distance transform with everything outside the array treated as background."""
    return ndi.distance_transform_edt(np.pad(mask, 1))[1:-1, 1:-1]


key = {(r['i'], r['im'], r['cy'], r['cx'], round(r['a'], 9)): r for r in big}
notes = []
for i in range(1, 39):
    w = f'w{i:02d}'
    for im in IMS:
        t = np.load(f'{LAB}/data/{w}/{im}_target.npz'); px = json.load(open(f'{LAB}/data/{w}/{im}.json'))['pixel_size_mm']
        lab = label(t['mc_mask'], connectivity=2)
        if lab.max() == 0: continue
        I = np.load(f'{LAB}/data/{w}/{im}.npy', mmap_mode='r')
        for p in regionprops(lab):
            a = p.area*px*px
            cy, cx = map(int, p.centroid)
            r = key.get((i, im, cy, cx, round(a, 9)))
            if r is None: continue
            # base exactly as for H
            y0, x0, y1, x1 = p.bbox; y0, x0 = max(y0-12, 0), max(x0-12, 0); y1, x1 = y1+12, x1+12
            G = ndi.gaussian_filter(np.log(np.asarray(I[y0:y1, x0:x1], float)+1), 1.0); m = lab[y0:y1, x0:x1] == p.label
            ring = ndi.binary_dilation(m, iterations=5) & ~ndi.binary_dilation(m, iterations=2) & (lab[y0:y1, x0:x1] == 0)
            base = np.median(G[ring]); H = G[m].max() - base
            assert abs(H - r['H']) < 1e-12
            # 1. paint solidity
            r['paint_solidity'] = p.solidity
            # 2. body in window = bbox padded by 1.5 mm (clipped to image)
            pad = int(round(1.5 / px))
            by0, bx0, by1, bx1 = p.bbox
            wy0, wx0 = max(by0 - pad, 0), max(bx0 - pad, 0)
            wy1, wx1 = min(by1 + pad, I.shape[0]), min(bx1 + pad, I.shape[1])
            r['win_clipped'] = int((wy0, wx0, wy1, wx1) != (by0 - pad, bx0 - pad, by1 + pad, bx1 + pad))
            g = np.log(np.asarray(I[wy0:wy1, wx0:wx1], float) + 1)          # g = ln(raw+1), unsmoothed
            sm = lab[wy0:wy1, wx0:wx1] == p.label
            sy, sx = np.unravel_index(np.where(sm, g, -np.inf).argmax(), g.shape)   # stroke's maximum pixel
            thr = base + H / 2
            cl = label(g >= thr, connectivity=2)
            if cl[sy, sx] == 0:
                notes.append(f'w{i:02d} {im} ({cy},{cx}): stroke max g {g[sy, sx]:.3f} < base+H/2 {thr:.3f}; no body')
                for k in ('body_area_mm2', 'body_touches_window', 'body_solidity', 'body_over_paint', 'lobes', 'centre_dip', 'rim_fraction'):
                    r[k] = np.nan
                continue
            body = cl == cl[sy, sx]
            r['body_area_mm2'] = body.sum() * px * px
            r['body_touches_window'] = int(body[0].any() or body[-1].any() or body[:, 0].any() or body[:, -1].any())
            r['body_solidity'] = solidity(body)
            r['body_over_paint'] = body.sum() / p.area
            # 3. lobes: h-maxima (h = 0.15 H) of Gaussian(sigma 1)-smoothed g restricted to the body
            gs = ndi.gaussian_filter(g, 1.0)
            lo = gs[body].min()
            gm = np.where(body, gs, lo - 1.0 - abs(H))     # outside body far below, so the body's top maximum always counts
            hm = h_maxima(gm, 0.15 * H) > 0
            r['lobes'] = int(label(hm & body, connectivity=2).max())
            # 4. centre dip
            d = edt_padded(body); dmax = d[body].max()
            core = body & (d >= 0.6 * dmax)
            r['centre_dip'] = (g[body].max() - np.median(g[core])) / H
            # 5. rim fraction
            top = body & (g >= np.quantile(g[body], 0.9))
            r['rim_fraction'] = np.mean(d[top] < 0.5 * dmax)
            r['done'] = True
assert all(r.get('done') or np.isnan(r.get('body_area_mm2', np.nan)) for r in big)
missing = [r for r in big if 'paint_solidity' not in r]
assert not missing, len(missing)
for r in big:
    r['group'] = 'T' if r['inT'] else ('F' if r['H'] < 0.8 else 'N')

# ---------------- 3. outputs ----------------
MEAS = ('paint_solidity', 'body_area_mm2', 'body_touches_window', 'body_solidity', 'body_over_paint', 'lobes', 'centre_dip', 'rim_fraction')
with open(RES + '.csv', 'w') as f:
    f.write('woman,view,round,row,col,area_mm2,H,group,' + ','.join(MEAS) + ',window_clipped_by_image\n')
    for g_, L in (('T', B), ('F', A), ('N', C)):
        for r in L:
            v, rnd = r['im'].split('_')
            vals = []
            for k in MEAS:
                x = r[k]
                vals.append('' if not np.isfinite(x) else (str(int(x)) if k in ('body_touches_window', 'lobes') else f'{x:.4f}'))
            f.write(f'w{r["i"]:02d},{v},{rnd},{r["cy"]},{r["cx"]},{r["a"]:.4f},{r["H"]:.4f},{g_},' + ','.join(vals) + f',{r["win_clipped"]}\n')


def auc(x, y):  # P(x > y) + 0.5 P(x == y), NaNs dropped
    x = x[np.isfinite(x)]; y = y[np.isfinite(y)]
    return np.mean(x[:, None] > y[None, :]) + 0.5 * np.mean(x[:, None] == y[None, :])


def arr(L, k): return np.array([r[k] for r in L], float)
def q(x):
    x = x[np.isfinite(x)]
    return '/'.join(f'{v:.2f}' for v in np.quantile(x, [.25, .5, .75]))

O = ['# r2 flat outline: shape of the image\'s own bright body under large painted strokes\n',
     'Script: reviews/S_scripts/r2_flat_outline.py (stroke list, area, H, ring base and target rule copied verbatim from '
     'reviews/S_scripts/r2_flat_strokes.py). Data: data/w01..w38 only. Per-stroke values: reviews/S_results/r2_flat_outline.csv '
     '(groups T, F, N in that order; F in table-2a order). Run with python3 (without -I; skimage is in user site-packages).\n',
     '## 1. Count check\n',
     f'Strokes kept (area >= 0.1 mm2, ring >= 10 px): {len(rows)}. Area >= 1.5 mm2: {len(big)}; in target T = {len(B)}; '
     f'outside = {len(A) + len(C)} (F, H < 0.8: {len(A)}; N, H >= 0.8: {len(C)}). Expected 181: 26 / 155 (25 / 130): '
     f'{"reproduced" if (len(big), len(B), len(A), len(C)) == (181, 26, 25, 130) else "NOT reproduced"}.\n',
     '## 2. Definitions as implemented\n',
     '- g = ln(raw+1) unsmoothed; base = median of Gaussian(sigma 1)-smoothed g on the H ring (as in H); H as in r2_flat_strokes.',
     '- window = stroke bbox padded by round(1.5 mm / pixel size) px, clipped to the image; body = 8-connected component of '
     '{g >= base + H/2} containing the stroke pixel of maximal g. Solidity = pixel area / pixel area of convex hull image (skimage).',
     '- lobes: h_maxima(h = 0.15 H) of Gaussian(sigma 1)-smoothed g, pixels outside the body set below the body minimum (so the '
     'body\'s highest maximum is always counted), 8-connected components inside the body.',
     '- distance transform computed with the window border treated as background (array zero-padded).',
     '- centre_dip = (max g in body - median g over core) / H, core = EDT >= 0.6 max EDT. rim_fraction = share of body pixels with '
     'g >= body 90th percentile that have EDT < 0.5 max EDT.\n',
     '## 3. Group quartiles and AUC\n',
     'AUC = P(measure_T > measure_other) + 0.5 P(tie).\n',
     f'| measure | T q25/q50/q75 (n={len(B)}) | F q25/q50/q75 (n={len(A)}) | N q25/q50/q75 (n={len(C)}) | AUC T vs F | AUC T vs F+N |',
     '|---|---|---|---|---|---|']
for k in MEAS:
    xt, xf, xn = arr(B, k), arr(A, k), arr(C, k)
    O.append(f'| {k} | {q(xt)} | {q(xf)} | {q(xn)} | {auc(xt, xf):.2f} | {auc(xt, np.concatenate([xf, xn])):.2f} |')
O.append('')
O.append('Bodies touching the window: ' + '; '.join(
    f'{g_} {int(np.nansum(arr(L, "body_touches_window")))}/{len(L)}' for g_, L in (('T', B), ('F', A), ('N', C))) + '.\n')


def fmt(x, k):
    if not np.isfinite(x): return '-'
    return str(int(x)) if k in ('body_touches_window', 'lobes') else f'{x:.2f}'

hdr = '| # | woman | image | (row, col) | area mm2 | H | paint sol | body mm2 | touch | body sol | body/paint | lobes | centre dip | rim frac |'
sep = '|' + '---|' * 14
def line(k, r):
    v, rnd = r['im'].split('_')
    return (f'| {k} | w{r["i"]:02d} | {v} {rnd} | ({r["cy"]}, {r["cx"]}) | {r["a"]:.2f} | {r["H"]:.2f} | '
            + ' | '.join(fmt(r[m], m) for m in MEAS) + ' |')
O.append(f'## 4. F strokes (numbering #1..#{len(A)} as table 2a of r2_flat_strokes.md)\n')
O += [hdr, sep] + [line(k, r) for k, r in enumerate(A, 1)]
O.append(f'\n## 5. T strokes (order as table 2b of r2_flat_strokes.md)\n')
O += [hdr, sep] + [line(k, r) for k, r in enumerate(B, 1)]
O.append('\n## 6. Deviations / failures\n')
nt = int(np.nansum(arr(big, 'body_touches_window')))
O.append(f'- Bodies touching the window border (area then truncated by the window): {nt}/{len(big)}.')
O.append(f'- Windows clipped by the image edge: {sum(r["win_clipped"] for r in big)}.')
O.append(f'- Strokes with no body (max g in stroke below base + H/2): {len(notes)}' + (': ' + '; '.join(notes) if notes else '.'))
nl0 = sum(1 for r in big if np.isfinite(r['lobes']) and r['lobes'] == 0)
O.append(f'- Bodies with lobes = 0: {nl0}.')
open(RES + '.md', 'w').write('\n'.join(O) + '\n')
print('\n'.join(O))
