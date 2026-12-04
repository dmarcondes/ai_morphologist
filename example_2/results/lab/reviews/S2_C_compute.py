"""S2-C compute: per-box thermal contrast z1 (disc r vs annulus 1.3r..2r) and z2 (disc 2r vs annulus 2.6r..4r),
normalised by frame clutter (1.4826*MAD over 3000 random non-box centres, same r), with a frame-common lwir shift
(+-8 px) maximising sum |z1|+|z2| over boxes; background stats; null of the shift procedure; visible CIELAB stats.
usage: python3 reviews/S2_C_compute.py -> /tmp/S2/C/raw.pkl, /tmp/S2/C/boxes.tsv"""
import sys, json, pickle, os, numpy as np
from scipy import fft as sfft
from multiprocessing import Pool
from skimage.color import rgb2lab

D = '/lab'
OUT = '/tmp/S2/C'
RC = np.array([2, 3, 4, 5, 6, 8, 10, 13, 16, 20, 25], float)
H, W = 512, 640
PH, PW = 768, 896      # >= 512 + 2*100, 640 + 2*100 (max kernel radius 4*25)
SS = 4
NR = 3000
SH = range(-8, 9)
NNULL = 5


def session(fid):
    return 'morning' if fid <= 75 else ('noon' if fid <= 158 else 'afternoon')


def rclass(r):
    return float(RC[np.argmin(np.abs(RC - r))])


def tau_of(lw):
    lw = lw.astype(float)
    spread = lw.max(2) - lw.min(2)
    if np.percentile(spread, 99) <= 4:
        return lw.mean(2), True
    R, G, B = lw[..., 0], lw[..., 1], lw[..., 2]
    return R + G + B * np.clip((G - 160) / 60, 0, 1), False


def kern(a, b):
    """FFT of annulus a<=rho<=b kernel (supersampled), and its weight"""
    n = int(np.ceil(b)) + 1
    o = (np.arange(SS) + .5) / SS - .5
    y = np.arange(-n, n + 1)[:, None, None, None] + o[None, None, :, None]
    x = np.arange(-n, n + 1)[None, :, None, None] + o[None, None, None, :]
    rr = np.hypot(y, x)
    k = ((rr >= a) & (rr <= b)).mean((2, 3))
    K = np.zeros((PH, PW)); idx = np.arange(-n, n + 1)
    K[np.ix_(idx % PH, idx % PW)] = k
    return sfft.rfft2(K)


_K = {}


def kernels(r):
    if r not in _K:
        _K[r] = dict(d1=kern(-1, r), a1=kern(1.3 * r, 2 * r), d2=kern(-1, 2 * r), a2=kern(2.6 * r, 4 * r))
    return _K[r]


def fields(tau, r):
    M = np.zeros((PH, PW)); M[:H, :W] = 1
    Z = np.zeros((PH, PW)); Z[:H, :W] = tau
    FM, FZ = sfft.rfft2(M), sfft.rfft2(Z)
    k = kernels(r); m = {}; cov = None
    for n in ('d1', 'a1', 'd2', 'a2'):
        c = sfft.irfft2(FM * k[n], s=(PH, PW))[:H, :W]
        m[n] = sfft.irfft2(FZ * k[n], s=(PH, PW))[:H, :W] / np.maximum(c, 1e-6)
        if n == 'a2': cov = c
    # coverage of outer annulus relative to full annulus weight
    wfull = np.real(k['a2'][0, 0])
    return m['d1'] - m['a1'], m['d2'] - m['a2'], cov / wfull


def disc_stats(img, cy, cx, r0, r1):
    n = int(np.ceil(r1)) + 1
    y0, y1 = max(int(cy) - n, 0), min(int(cy) + n + 2, H)
    x0, x1 = max(int(cx) - n, 0), min(int(cx) + n + 2, W)
    yy, xx = np.mgrid[y0:y1, x0:x1]
    rho = np.hypot(yy - cy, xx - cx)
    m = (rho >= r0) & (rho <= r1)
    if m.sum() == 0: return np.full(img.shape[2], np.nan)
    return img[y0:y1, x0:x1][m].mean(0)


def frame(fid):
    fn = f'{D}/data/f{fid:04d}'
    lw = np.load(f'{fn}/lwir.npy'); rgb = np.load(f'{fn}/rgb.npy')
    t = np.load(f'{fn}/frame_target.npz', allow_pickle=True)
    boxes = np.asarray(t['boxes']).reshape(-1, 4); cls = [str(c) for c in t['classes']]
    ses = session(fid)
    assert json.load(open(f'{fn}/frame.json'))['time_of_day'] == ses
    tau, grey = tau_of(lw)
    rng = np.random.default_rng(1000 + fid)
    inbox = np.zeros((H, W), bool)
    for (y0, x0, y1, x1) in boxes: inbox[max(y0, 0):y1 + 1, max(x0, 0):x1 + 1] = True
    hh = boxes[:, 2] - boxes[:, 0]; ww = boxes[:, 3] - boxes[:, 1]
    rr = 0.5 * np.sqrt(np.maximum(hh * ww, 1))
    cy = (boxes[:, 0] + boxes[:, 2]) / 2; cx = (boxes[:, 1] + boxes[:, 3]) / 2
    rk = np.array([rclass(r) for r in rr])
    at = np.array([c.startswith('at') for c in cls])
    r_at = float(np.median(rr[at])) if at.any() else np.nan
    if not np.isfinite(r_at):
        sys.path.insert(0, f'{D}/work/r2/layout'); import layout_tools as lt
        r_at = lt.frame_at_size(f'f{fid:04d}') / 2
    rb1, rb2 = rclass(r_at), rclass(r_at / 2)
    need = sorted(set(rk.tolist()) | {rb1, rb2})
    F = {}; scale = {}; bg = {}; med = {}
    for r in need:
        k1, k2, cov = fields(tau, r)
        ok = np.flatnonzero((~inbox & (cov >= .6)).ravel())
        idx = rng.choice(ok, NR, replace=len(ok) < NR)
        v1, v2 = k1.ravel()[idx], k2.ravel()[idx]
        s1 = 1.4826 * np.median(np.abs(v1 - np.median(v1))); s2 = 1.4826 * np.median(np.abs(v2 - np.median(v2)))
        scale[r] = (s1, s2); med[r] = (np.median(v1) / s1, np.median(v2) / s2)
        F[r] = (k1 / s1, k2 / s2)
        bg[r] = (v1 / s1, v2 / s2, idx)

    def read(r, y, x):
        iy, ix = int(round(y)), int(round(x))
        if 0 <= iy < H and 0 <= ix < W: return F[r][0][iy, ix], F[r][1][iy, ix]
        return np.nan, np.nan

    def best_shift(ys, xs, rs):
        best, bs = -1, (0, 0)
        for sy in SH:
            for sx in SH:
                e = 0
                for y, x, r in zip(ys, xs, rs):
                    a, b = read(r, y + sy, x + sx)
                    if np.isfinite(a): e += abs(a) + abs(b)
                if e > best: best, bs = e, (sy, sx)
        return bs

    sy, sx = best_shift(cy, cx, rk)
    rows = []
    lab = rgb2lab(rgb)
    for i in range(len(boxes)):
        z1u, z2u = read(rk[i], cy[i], cx[i]); z1, z2 = read(rk[i], cy[i] + sy, cx[i] + sx)
        inner = disc_stats(lab, cy[i], cx[i], -1, 0.7 * rr[i])
        ring = disc_stats(lab, cy[i], cx[i], 1.5 * rr[i], 2.5 * rr[i])
        rows.append(dict(frame=fid, ses=ses, box=i, cls=cls[i], r=rr[i], rk=rk[i], cy=cy[i], cx=cx[i],
                         z1=z1, z2=z2, z1u=z1u, z2u=z2u, sy=sy, sx=sx,
                         Lbody=inner[0], dL=inner[0] - ring[0], chroma=np.hypot(inner[1], inner[2])))
    # null of the shift procedure: the frame's box radii placed at random non-box centres, shift optimised the same way
    null = []
    okall = np.flatnonzero(~inbox.ravel())
    for rep in range(NNULL):
        j = rng.choice(okall, len(boxes)); ny, nx = j // W, j % W
        nsy, nsx = best_shift(ny, nx, rk)
        for y, x, r in zip(ny, nx, rk):
            a, b = read(r, y, x); c, d = read(r, y + nsy, x + nsx)
            null.append((rep, r, a, b, c, d))
    fr = dict(frame=fid, ses=ses, grey=grey, sy=sy, sx=sx, r_at=r_at, rb1=rb1, rb2=rb2,
              bg={r: (bg[r][0], bg[r][1]) for r in (rb1, rb2)}, med=med, scale=scale, null=np.array(null))
    return rows, fr


def main():
    os.makedirs(OUT, exist_ok=True)
    ids = list(range(1, 218)) if len(sys.argv) < 2 else [int(a) for a in sys.argv[1:]]
    with Pool(4) as p:
        res = p.map(frame, ids, chunksize=2)
    sys.path.insert(0, f'{D}/work/r2/layout'); import layout_tools as lt
    rows = []; frs = []
    for rw, fr in res:
        bs = lt.box_sites(f'f{fr["frame"]:04d}')
        for r in rw:
            r['site'] = int(bs[r['box']]) if len(bs) else -1
        rows += rw; frs.append(fr)
    pickle.dump(dict(rows=rows, frames=frs), open(f'{OUT}/raw.pkl', 'wb'))
    with open(f'{OUT}/boxes.tsv', 'w') as f:
        f.write('frame\tsession\tbox\tclass\tsite\tr\tr_class\tz1\tz2\tz1_unshifted\tz2_unshifted\tshift_y\tshift_x\tLbody\tdL\tchroma\n')
        for r in rows:
            f.write(f"f{r['frame']:04d}\t{r['ses']}\t{r['box']}\t{r['cls']}\t{r['site']}\t{r['r']:.2f}\t{r['rk']:g}\t"
                    f"{r['z1']:.3f}\t{r['z2']:.3f}\t{r['z1u']:.3f}\t{r['z2u']:.3f}\t{r['sy']}\t{r['sx']}\t"
                    f"{r['Lbody']:.2f}\t{r['dL']:.2f}\t{r['chroma']:.2f}\n")
    print(len(rows), 'boxes', sum(fr['grey'] for fr in frs), 'grey frames')


if __name__ == '__main__':
    main()
