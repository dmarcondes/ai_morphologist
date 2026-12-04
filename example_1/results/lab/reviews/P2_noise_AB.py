"""P2 noise review, parts A and B: contact sheets, wide tiles and per-mark visibility numbers.
python3 -B reviews/P2_noise_AB.py   (from the lab root). Writes /tmp/p2/noise/{sheet_*,wide_*}.png and AB_marks.csv"""
import sys, os, csv
sys.path.insert(0, 'reviews')
import numpy as np
from scipy import ndimage as ndi
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from P2_noise_common import *

os.makedirs(OUT, exist_ok=True)
K_MED = 0.8621          # robust sd of (x - med3x3(x)) for unit white Gaussian noise (simulated, 4e6 px)
NOISE_F = 1/(3*K_MED)   # -> sd of a 3x3 mean of white noise = 1.4826 MAD(r) / (3 K_MED) = 0.387 * 1.4826 MAD(r)
DISK2 = (lambda r: (np.mgrid[-r:r+1, -r:r+1]**2).sum(0) <= r*r)(2)


def crop(a, y, x, h, pad=0):
    """crop [y-h-pad, y+h+pad) with reflect padding where it leaves the image (float64)."""
    H, W = a.shape; y0, y1, x0, x1 = y-h-pad, y+h+pad, x-h-pad, x+h+pad
    c = a[max(0, y0):min(H, y1), max(0, x0):min(W, x1)].astype(np.float64)
    return np.pad(c, ((max(0, -y0), max(0, y1-H)), (max(0, -x0), max(0, x1-W))), mode='reflect')


def robust(v):
    v = v[np.isfinite(v)]
    return 1.4826*np.median(np.abs(v-np.median(v)))


def metrics(a, m, dsk, dcw, y, x):
    H, W = a.shape
    # brightest pixel within 2 px (disk) of the mark
    c5 = crop(a, y, x, 3)[1:6, 1:6]
    v = np.where(DISK2, c5, -np.inf); iy, ix = np.unravel_index(np.argmax(v), v.shape)
    py, px_ = y+iy-2, x+ix-2
    peak = crop(a, py, px_, 2)[1:4, 1:4].mean()
    ann = crop(a, y, x, 13)
    yy, xx = np.mgrid[-13:13, -13:13]; rr = np.hypot(yy, xx)
    bg = np.median(ann[(rr >= 6) & (rr <= 12)])
    # local noise: 96x96 neighbourhood, residual raw - med3(raw), breast pixels only
    c = crop(a, y, x, 48, 1); r = (c-ndi.median_filter(c, 3))[1:-1, 1:-1]
    mk = crop(m.view(np.uint8), y, x, 48).astype(bool)
    s_r = robust(r[mk]) if mk.sum() > 500 else robust(r)
    noise = s_r*NOISE_F
    # area above half contrast: connected set containing the brightest pixel, within the 48x48 tile
    t = crop(a, y, x, 24); cy, cx = 24+(py-y), 24+(px_-x)
    if peak > bg:
        lab, _ = ndi.label(t > bg+(peak-bg)/2); area = int((lab == lab[cy, cx]).sum()) if lab[cy, cx] else 0
    else:
        area = 0
    yc, xc = min(max(y, 0), H-1), min(max(x, 0), W-1)
    return dict(peak=peak, bg=bg, noise=noise, cnr=(peak-bg)/noise, area=area, dcw=float(dcw[xc]), dskin=float(dsk[yc, xc]),
                inbreast=bool(m[yc, xc]))


def tiles(a, y, x):
    t = crop(a, y, x, 24); big = crop(a, y, x, 24, 32)
    res = (big-ndi.gaussian_filter(big, 8.0))[32:-32, 32:-32]
    return t, res, robust(res)


def sheet(a, marks, title, path):
    n = len(marks); nc = 4; nr = max(1, -(-n//nc))
    fig, ax = plt.subplots(nr, 2*nc, figsize=(2*nc*2.9, nr*3.3), squeeze=False)
    for k in range(nr*nc):
        i, j = divmod(k, nc); A, B = ax[i, 2*j], ax[i, 2*j+1]
        A.axis('off'); B.axis('off')
        if k >= n: continue
        y, x, s = marks[k]
        t, res, sd = tiles(a, int(round(y)), int(round(x)))
        z = lambda u: np.kron(u, np.ones((6, 6)))
        A.imshow(z(t), cmap='gray', vmin=t.min(), vmax=t.max(), interpolation='nearest')
        B.imshow(z(res), cmap='gray', vmin=-5*sd, vmax=5*sd, interpolation='nearest')
        A.set_title(f'({int(y)},{int(x)}) s={s:.2f}\nraw min-max', fontsize=8)
        B.set_title(f'({int(y)},{int(x)}) s={s:.2f}\nbg-sub(8) +-5sd', fontsize=8)
        for u in (A, B): u.plot([146.5], [146.5], marker='+', color='r', ms=6, mew=0.5, alpha=0.5)
    fig.suptitle(title, fontsize=10); plt.tight_layout(); plt.savefig(path, dpi=100); plt.close()


def wide(a, m, cy, cx, inn, others, title, path):
    H, W = a.shape; h = 200
    cy = min(max(cy, h), H-h); cx = min(max(cx, h), W-h)
    big = crop(a, cy, cx, h, 60); res = (big-ndi.gaussian_filter(big, 20.0))[60:-60, 60:-60]
    mk = m[cy-h:cy+h, cx-h:cx+h]; sd = robust(res[mk]) if mk.sum() > 1000 else robust(res)
    fig, ax = plt.subplots(1, 2, figsize=(16, 8.3))
    for u in ax:
        u.imshow(res, cmap='gray', vmin=-5*sd, vmax=5*sd, extent=(cx-h-.5, cx+h-.5, cy+h-.5, cy-h-.5), interpolation='nearest')
    ax[1].scatter(inn[:, 1], inn[:, 0], s=160, facecolors='none', edgecolors='r', linewidths=0.8)
    if len(others): ax[1].scatter(others[:, 1], others[:, 0], s=90, facecolors='none', edgecolors='y', linewidths=0.6, linestyle='--')
    ax[0].set_title(title+'  (400x400, bg-sub sigma 20, +-5 sd)', fontsize=9)
    ax[1].set_title('red: answers in the false region; yellow dashed: other answers in the tile', fontsize=9)
    plt.tight_layout(); plt.savefig(path, dpi=80); plt.close()


rows = []; fscores = []
for w, im, cy, cx in FALSE:
    a, px = load(w, im); m, fld = lab_mask_full(a, px); dsk, dcw, dtb = dist_maps(m, fld, px)
    l, R, inn, thr, o = false_region(w, im, cy, cx)
    mc = o['mc']; ans = mc[mc[:, 2] >= thr]
    tile_sel = (np.abs(ans[:, 0]-cy) < 200) & (np.abs(ans[:, 1]-cx) < 200)
    others = np.array([p for p in ans[tile_sel] if not any((p == q).all() for q in inn)]).reshape(-1, 3)
    sheet(a, inn, f'{w} {im} false region {l} (centre {cy},{cx}): {len(inn)} answers (thr {thr:.3f})', f'{OUT}/sheet_{w}_{im}.png')
    wide(a, m, cy, cx, inn, others, f'{w} {im} false region {l}', f'{OUT}/wide_{w}_{im}.png')
    for y, x, s in inn:
        d = metrics(a, m, dsk, dcw, int(round(y)), int(round(x))); fscores.append(s)
        rows.append(dict(group='false', img=f'{w}_{im}', y=int(y), x=int(x), score=s, px=px, **d))
    del a, m, dsk, dcw, dtb, R
smin, smax, smed = min(fscores), max(fscores), float(np.median(fscores))
print('false score range', smin, smax, smed)
for w, im in CMP:
    a, px = load(w, im); m, fld = lab_mask_full(a, px); dsk, dcw, dtb = dist_maps(m, fld, px)
    t = np.load(f'{D}/{w}/{im}_target.npz'); paint = ndi.binary_dilation(t['mc_mask'], structure=DISK2); rm = t['region_mask']
    o = np.load(f'{O}/{w}/{im}.npz'); thr = float(o['mc_threshold']); mc = o['mc']
    yi, xi = mc[:, 0].astype(int), mc[:, 1].astype(int)
    c = mc[(mc[:, 2] >= thr) & (mc[:, 2] >= smin) & (mc[:, 2] <= smax) & paint[yi, xi] & rm[yi, xi]]
    c = c[np.argsort(np.abs(np.log(c[:, 2]/smed)), kind='stable')][:12]
    print(w, im, 'candidates kept', len(c))
    sheet(a, c, f'{w} {im} comparison: answers on paint (dil 2) in target regions, score in [{smin:.2f},{smax:.2f}]',
          f'{OUT}/sheet_cmp_{w}_{im}.png')
    for y, x, s in c:
        d = metrics(a, m, dsk, dcw, int(round(y)), int(round(x)))
        rows.append(dict(group='cmp', img=f'{w}_{im}', y=int(y), x=int(x), score=s, px=px, **d))
    del a, m, dsk, dcw, dtb, paint, rm, t
with open(f'{OUT}/AB_marks.csv', 'w', newline='') as f:
    wr = csv.DictWriter(f, fieldnames=list(rows[0].keys())); wr.writeheader(); wr.writerows(rows)
print('done', len(rows))
