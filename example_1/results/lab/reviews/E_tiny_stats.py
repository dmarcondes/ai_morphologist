# E_tiny_stats.py (reviewer E): independent local-contrast statistics under paint strokes vs displaced controls.
# Reads data/ only; writes /tmp/reviewE/tiny/strokes.csv and controls.csv
import sys, json, numpy as np, csv
from multiprocessing import Pool
from scipy import ndimage as ndi
from numpy.lib.stride_tricks import sliding_window_view
D = '/lab/data'; OUT = '/tmp/reviewE/tiny'
W = [f'w{i:02d}' for i in range(1, 39)]; IM = ['CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior']
RADII = (0, 1, 2, 3, 5); PAD = 6
OFFS = [(60, 0), (-60, 0), (0, 60), (0, -60), (42, 42), (42, -42), (-42, 42), (-42, -42)]
STATS = ("t7loc", "t11loc", "t7lev", "zloc")  # t*: white top-hat (disc 7 or 11 px) of Gaussian(0.7); loc: / 1.4826 MAD(a - med3x3) in 64x64 window at the stroke; lev: level-conditional scale; zloc: (a - med3x3)/loc


def disk(d):
    r = (d-1)/2; y, x = np.mgrid[-int(r):int(r)+1, -int(r):int(r)+1]; return x*x+y*y <= r*r+1e-9


def breast(a):
    m = ndi.uniform_filter(a.astype(np.float32), 15) > 100
    lab, n = ndi.label(m[::4, ::4])
    sz = ndi.sum(np.ones_like(lab), lab, range(1, n+1)); big = ndi.binary_fill_holes(lab == 1+np.argmax(sz))
    return np.kron(big, np.ones((4, 4), bool))[:a.shape[0], :a.shape[1]] & (a > 0)


def local_mad(R, mm, win=64, step=32):
    H, Wd = R.shape; Rn = np.where(mm, R, np.nan).astype(np.float32)
    ph = (-(H-win)) % step; pw = (-(Wd-win)) % step
    Rn = np.pad(Rn, ((0, ph), (0, pw)), constant_values=np.nan)
    v = sliding_window_view(Rn, (win, win))[::step, ::step]
    ny, nx = v.shape[:2]; out = np.full((ny, nx), np.nan, np.float32)
    for i in range(ny):
        blk = v[i].reshape(nx, -1); good = np.isfinite(blk).mean(1) >= 0.5
        if good.any():
            b = blk[good]; med = np.nanmedian(b, 1); out[i, good] = 1.4826*np.nanmedian(np.abs(b-med[:, None]), 1)
    ok = np.isfinite(out) & (out > 0)
    if not ok.all():
        _, idx = ndi.distance_transform_edt(~ok, return_indices=True); out = out[idx[0], idx[1]]
    # window centres at win/2 + step*k ; interpolate to full res
    yy = (np.arange(H) - win/2)/step; xx = (np.arange(Wd) - win/2)/step
    yy = np.clip(yy, 0, ny-1); xx = np.clip(xx, 0, nx-1)
    Y, X = np.meshgrid(yy, xx, indexing='ij')
    return ndi.map_coordinates(out, [Y, X], order=1).astype(np.float32)


def level_scale(R, lev, mm, nb=30):
    e = ndi.binary_erosion(mm, iterations=20)
    L = lev[e][::7]; Rr = R[e][::7]; q = np.quantile(L, np.linspace(0, 1, nb+1)); cen, sg = [], []
    for a_, b_ in zip(q[:-1], q[1:]):
        s = (L >= a_) & (L <= b_)
        if s.sum() < 200: continue
        x = Rr[s]; cen.append(np.median(L[s])); sg.append(1.4826*np.median(np.abs(x-np.median(x))))
    return np.interp(lev, cen, sg).astype(np.float32)


M = 40  # crop margin (>= 32 for the 64x64 noise window, + opening support)


def feats(a, mm, y0, y1, x0, x1, cen, sg):
    """features on the crop [y0-M:y1+M, x0-M:x1+M] -> dict of arrays on the inner box [y0:y1, x0:x1]"""
    H, Wd = a.shape; Y0, Y1, X0, X1 = max(0, y0-M), min(H, y1+M), max(0, x0-M), min(Wd, x1+M)
    c = a[Y0:Y1, X0:X1]; m = mm[Y0:Y1, X0:X1]
    g = ndi.gaussian_filter(c, 0.7)
    t7 = g - ndi.grey_opening(g, footprint=disk(7)); t11 = g - ndi.grey_opening(g, footprint=disk(11))
    R = c - ndi.median_filter(c, size=3)
    cy, cx = (y0+y1)//2 - Y0, (x0+x1)//2 - X0
    w = R[max(0, cy-32):cy+32, max(0, cx-32):cx+32][m[max(0, cy-32):cy+32, max(0, cx-32):cx+32]]
    sloc = max(1.4826*np.median(np.abs(w-np.median(w))), 1.0) if w.size > 200 else np.nan
    lev = ndi.gaussian_filter(c, 8.0); slev = np.maximum(np.interp(lev, cen, sg), 1.0)
    iy, ix = slice(y0-Y0, y1-Y0), slice(x0-X0, x1-X0)
    return {'t7loc': t7[iy, ix]/sloc, 't11loc': t11[iy, ix]/sloc, 't7lev': (t7/slev)[iy, ix], 'zloc': R[iy, ix]/sloc}


def one(job):
    w, im = job
    T = np.load(f'{D}/{w}/{im}_target.npz'); t = T['mc_mask'] > 0
    if not t.any(): return [], []
    reg = T['region_mask'] > 0
    a = np.load(f'{D}/{w}/{im}.npy').astype(np.float32); px = json.load(open(f'{D}/{w}/{im}.json'))['pixel_size_mm']
    mm = breast(a); mme = ndi.binary_erosion(mm, iterations=5)
    # level-conditional noise scale from a sample of the breast (eroded 20 px): R = a - median3x3, level = Gaussian(8)
    a2 = a[::2, ::2]; lev2 = ndi.gaussian_filter(a2, 4.0); e = ndi.binary_erosion(mm, iterations=20)
    ys, xs = np.nonzero(e[1:-1:7, 1:-1:7]); ys = ys*7+1; xs = xs*7+1
    nb = np.stack([a[ys+dy, xs+dx] for dy in (-1, 0, 1) for dx in (-1, 0, 1)]); Rs = a[ys, xs]-np.median(nb, 0)
    Ls = lev2[np.minimum(ys//2, lev2.shape[0]-1), np.minimum(xs//2, lev2.shape[1]-1)]
    q = np.quantile(Ls, np.linspace(0, 1, 31)); cen, sg = [], []
    for a_, b_ in zip(q[:-1], q[1:]):
        s = (Ls >= a_) & (Ls <= b_)
        if s.sum() < 100: continue
        x = Rs[s]; cen.append(np.median(Ls[s])); sg.append(1.4826*np.median(np.abs(x-np.median(x))))
    sl, n = ndi.label(t, structure=np.ones((3, 3))); objs = ndi.find_objects(sl)
    ar = np.bincount(sl.ravel(), minlength=n+1)[1:]; diam = 2*np.sqrt(ar/np.pi)*px
    big = np.isin(sl, 1+np.nonzero(diam >= 0.3)[0])
    dbig = ndi.distance_transform_edt(~big) if big.any() else None
    H, Wd = a.shape; rng = np.random.default_rng(abs(hash((w, im))) % 2**32)
    S, C = [], []
    for k in range(n):
        lab = k+1; sy, sx = objs[k]
        y0, y1, x0, x1 = sy.start-PAD, sy.stop+PAD, sx.start-PAD, sx.stop+PAD
        if y0 < 0 or x0 < 0 or y1 > H or x1 > Wd: continue
        st = sl[y0:y1, x0:x1] == lab; ds = ndi.distance_transform_edt(~st)
        yy, xx = np.nonzero(st); cy, cx = yy.mean()+y0, xx.mean()+x0
        other = t[y0:y1, x0:x1] & ~st
        dother = float(np.min(ds[other])) if other.any() else 99.
        fp = ds <= 5
        rec = dict(w=w, im=im, lab=lab, y=round(cy, 1), x=round(cx, 1), area=int(ar[k]), diam=round(diam[k], 4), px=px,
                   inreg_any=int(reg[y0:y1, x0:x1][st].any()), inreg_cen=int(reg[int(round(cy)), int(round(cx))]),
                   recent=int('recent' in im), dbig_mm=round(float(dbig[y0:y1, x0:x1][st].min()*px), 3) if dbig is not None else 99.,
                   self_big=int(diam[k] >= 0.3), dother_px=round(dother, 2), inbreast=int(mm[y0:y1, x0:x1][st].all()))
        F = feats(a, mm, y0, y1, x0, x1, cen, sg)
        for s in STATS:
            for r in RADII: rec[f'{s}_r{r}'] = round(float(F[s][ds <= r].max()), 3)
        S.append(rec)
        got = 0
        for oi in rng.permutation(len(OFFS)):
            dy, dx = OFFS[oi]; Y0, Y1, X0, X1 = y0+dy, y1+dy, x0+dx, x1+dx
            if Y0 < 0 or X0 < 0 or Y1 > H or X1 > Wd: continue
            if not mme[Y0:Y1, X0:X1][fp].all(): continue
            q0, q1, p0, p1 = max(0, Y0-6), min(H, Y1+6), max(0, X0-6), min(Wd, X1+6)
            dp = ndi.distance_transform_edt(~t[q0:q1, p0:p1])[Y0-q0:Y1-q0, X0-p0:X1-p0]
            if dp[fp].min() <= 5: continue
            c = dict(w=w, im=im, lab=lab, dy=dy, dx=dx, y=round(cy+dy, 1), x=round(cx+dx, 1))
            F = feats(a, mm, Y0, Y1, X0, X1, cen, sg)
            for s in STATS:
                for r in RADII: c[f'{s}_r{r}'] = round(float(F[s][ds <= r].max()), 3)
            C.append(c); got += 1
            if got == 3: break
    return S, C


def write(fn, rows):
    with open(fn, 'w', newline='') as f:
        wr = csv.DictWriter(f, fieldnames=list(rows[0].keys())); wr.writeheader(); wr.writerows(rows)


if __name__ == '__main__':
    jobs = [(w, im) for w in W for im in IM]
    if len(sys.argv) > 1: jobs = jobs[:int(sys.argv[1])]
    S, C = [], []
    with Pool(2) as p:
        for s, c in p.imap(one, jobs):
            S += s; C += c; print(len(S), len(C), flush=True)
    write(f'{OUT}/strokes.csv', S); write(f'{OUT}/controls.csv', C)
