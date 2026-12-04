"""P2_body_cues.py fid [fid...] -> /tmp/p2/body/cues/<fid>.npz
Body cues c1..c9 for every object of the lab's final_r2 run, at (y, x, r). Read-only on the lab."""
import sys, os, pickle, time
import numpy as np
from scipy import ndimage as ndi
from scipy.signal import fftconvolve
from scipy.spatial import ConvexHull
sys.path.insert(0, 'operators/final')
from model import whiten, thermal_scalar

OUT = '/tmp/p2/body/cues'
os.makedirs(OUT, exist_ok=True)
FULL = pickle.load(open('work/r2/runs/final_r2/full.pkl', 'rb'))
H, W = 512, 640
PAD = 100


class GaussF:
    """Gaussian-family filters in the Fourier domain on a reflect-padded image (exact Gaussian transfer)."""
    def __init__(self, img):
        import scipy.fft as sf
        self.sf = sf
        hy, wx_ = sf.next_fast_len(H + 2 * PAD, real=True), sf.next_fast_len(W + 2 * PAD, real=True)
        P = np.pad(img.astype(np.float64), ((PAD, hy - H - PAD), (PAD, wx_ - W - PAD)), mode='reflect')
        self.s = P.shape
        self.F = sf.rfft2(P)
        wy = 2 * np.pi * np.fft.fftfreq(self.s[0])[:, None]
        wx = 2 * np.pi * np.fft.rfftfreq(self.s[1])[None, :]
        self.wy, self.wx, self.w2 = wy, wx, wy ** 2 + wx ** 2

    def _back(self, T):
        o = self.sf.irfft2(self.F * T, s=self.s)
        return o[PAD:PAD + H, PAD:PAD + W]

    def gauss(self, s):
        return self._back(np.exp(-0.5 * s * s * self.w2))

    def log(self, s):  # Laplacian of Gaussian
        return self._back(-self.w2 * np.exp(-0.5 * s * s * self.w2))

    def dy(self, s):
        return self._back(1j * self.wy * np.exp(-0.5 * s * s * self.w2))

    def dx(self, s):
        return self._back(1j * self.wx * np.exp(-0.5 * s * s * self.w2))


def disc_kernel(rho):
    R = int(np.ceil(rho)); yy, xx = np.mgrid[-R:R + 1, -R:R + 1]; d = np.hypot(yy, xx)
    return (d <= rho).astype(np.float64)


def ann_kernel(r0, r1):
    R = int(np.ceil(r1)); yy, xx = np.mgrid[-R:R + 1, -R:R + 1]; d = np.hypot(yy, xx)
    return ((d > r0) & (d <= r1)).astype(np.float64)


def offsets_disc(rad):
    R = int(np.ceil(rad)); yy, xx = np.mgrid[-R:R + 1, -R:R + 1]; m = np.hypot(yy, xx) <= rad
    return yy[m], xx[m]


def gather(M, yi, xi, oy, ox):
    """M[yi+oy, xi+ox] for (N,) centres, (K,) offsets; out-of-frame -> nan"""
    Y = yi[:, None] + oy[None, :]; X = xi[:, None] + ox[None, :]
    ok = (Y >= 0) & (Y < H) & (X >= 0) & (X < W)
    v = M[np.clip(Y, 0, H - 1), np.clip(X, 0, W - 1)].astype(np.float64)
    v[~ok] = np.nan
    return v


def region(img, cy, cx, r):
    """c8 attributes on one image for one object: (solidity-or-0, stability, area_ratio, leak)"""
    R = int(np.ceil(2.5 * r)) + 2
    y0, y1, x0, x1 = max(cy - R, 0), min(cy + R + 1, H), max(cx - R, 0), min(cx + R + 1, W)
    w = img[y0:y1, x0:x1]; yy, xx = np.mgrid[y0:y1, x0:x1]; d = np.hypot(yy - cy, xx - cx)
    ra = max(1.5, 0.5 * r)
    a = w[d <= ra].mean()
    ann = (d >= 1.5 * r) & (d <= 2.5 * r)
    if ann.sum() == 0:
        return 0.0, 0.0, 0.0, 1
    b = np.median(w[ann])
    if a == b:
        return 0.0, 0.0, 0.0, 1

    def comp(f):
        thr = a + f * (b - a)
        S = (w < thr) if a < b else (w > thr)
        lab, n = ndi.label(S)
        ly, lx = cy - y0, cx - x0
        if S[ly, lx]:
            L = lab[ly, lx]
        else:
            near = S & (d <= r / 2.0)
            if not near.any():
                return None
            k = np.argmin(np.where(near, d, np.inf)); L = lab.flat[k]
        C = lab == L
        leak = bool((d[C] > 2.5 * r).any()) or C[0, :].any() and y0 > 0 or C[-1, :].any() and y1 < H \
            or C[:, 0].any() and x0 > 0 or C[:, -1].any() and x1 < W
        return C, leak

    c = comp(0.5)
    if c is None:
        return 0.0, 0.0, 0.0, 0
    C, leak = c
    area = C.sum()
    ys, xs = np.nonzero(C)
    pts = np.concatenate([np.c_[ys + dy, xs + dx] for dy in (-0.5, 0.5) for dx in (-0.5, 0.5)])
    try:
        hull = ConvexHull(pts).volume
    except Exception:
        hull = float(area)
    sol = area / max(hull, 1e-9)
    c8 = 0.0 if leak else sol
    c35, c65 = comp(0.35), comp(0.65)
    if c35 is None or c65 is None or c35[1] or c65[1] or leak:
        stab = 0.0
    else:
        A1, A2 = c35[0].sum(), c65[0].sum(); stab = min(A1, A2) / max(A1, A2, 1)
    return c8, stab, area / (np.pi * r * r), int(leak)


def frame(fid):
    t0 = time.time()
    o = FULL[fid]
    yi = np.round(o['y']).astype(int).clip(0, H - 1); xi = np.round(o['x']).astype(int).clip(0, W - 1)
    r = o['r'].astype(np.float64); N = len(r)
    rgb = np.load(f'data/{fid}/rgb.npy'); lw = np.load(f'data/{fid}/lwir.npy')
    Y = whiten(rgb).astype(np.float64)
    lum = rgb.astype(np.float64).mean(2)
    tau = thermal_scalar(lw).astype(np.float64)
    Q = (Y ** 2).sum(2)
    ones = np.ones((H, W))
    out = {k: np.zeros(N) for k in ['c1', 'c2', 'c3', 'c4', 'c5', 'c5y', 'c6', 'c7', 'c8', 'c8b', 'c8area', 'c8leak',
                                    'c8y', 'c8yb', 'c9', 'c9sign', 'c9s', 'dlum', 'ych']}
    radii = np.unique(r)
    maps_disc = [Y[..., 0], Y[..., 1], Y[..., 2], Q, lum, ones]
    maps_ann = [Y[..., 0], Y[..., 1], Y[..., 2], Q, lum, ones]
    GL = GaussF(lum); GY = [GaussF(Y[..., c]) for c in range(3)]; GT = GaussF(tau)
    # gaussian derivatives sigma=1 of Y
    dYy = np.stack([g.dy(1.0) for g in GY], -1); dYx = np.stack([g.dx(1.0) for g in GY], -1)
    ych_best = np.zeros(N, int)
    for rv in radii:
        idx = np.nonzero(r == rv)[0]; yy_, xx_ = yi[idx], xi[idx]
        best_c1 = np.zeros(len(idx)); best_c2 = np.zeros(len(idx))
        for j, rho0 in enumerate((0.7 * rv, rv)):
            rho = max(rho0, 1.5)
            kd = disc_kernel(rho); ka = ann_kernel(1.3 * rho, 2 * rho)
            D = [fftconvolve(m, kd, mode='same') for m in maps_disc]
            A = [fftconvolve(m, ka, mode='same') for m in maps_ann]
            nd = np.maximum(D[5], 1e-9); na = np.maximum(A[5], 1e-9)
            md = np.stack([D[c] / nd for c in range(3)], -1); ma = np.stack([A[c] / na for c in range(3)], -1)
            vd = D[3] / nd - (md ** 2).sum(-1); va = A[3] / na - (ma ** 2).sum(-1)
            dif = md[yy_, xx_] - ma[yy_, xx_]
            dd = np.linalg.norm(dif, axis=1)
            vdo = np.maximum(vd[yy_, xx_], 0)
            best_c1 = np.maximum(best_c1, dd)
            best_c2 = np.maximum(best_c2, dd / np.sqrt(vdo + 0.05))
            if j == 1:
                out['c3'][idx] = np.maximum(va[yy_, xx_], 0) / (vdo + 0.05)
                ych_best[idx] = np.argmax(np.abs(dif), axis=1)
                lm = D[4] / nd; la = A[4] / na
                out['dlum'][idx] = lm[yy_, xx_] - la[yy_, xx_]
                # c4: tail probability among same-radius disc means of the whole frame (centres >= r from border)
                R = int(np.ceil(rv))
                ref = np.sort(lm[R:H - R:2, R:W - R:2].ravel()) if (H > 2 * R + 2) else np.sort(lm.ravel())
                v = lm[yy_, xx_]
                n = len(ref)
                F = (np.searchsorted(ref, v, 'left') + np.searchsorted(ref, v, 'right')) / (2.0 * n)
                p = np.clip(2 * np.minimum(F, 1 - F), 1.0 / n, 1)
                out['c4'][idx] = -np.log(p)
            del D, A
        out['c1'][idx] = best_c1; out['c2'][idx] = best_c2
        # c5: scale-normalised LoG, max over sigma and positions within r/2
        oy, ox = offsets_disc(max(rv / 2.0, 1.0))
        b5 = np.zeros(len(idx)); b5y = np.zeros(len(idx))
        for s in (0.5 * rv, 0.7 * rv, rv):
            Ll = np.abs(s * s * GL.log(s))
            b5 = np.maximum(b5, np.nanmax(gather(Ll, yy_, xx_, oy, ox), 1))
            Ly = s * s * np.sqrt(sum(g.log(s) ** 2 for g in GY))
            b5y = np.maximum(b5y, np.nanmax(gather(Ly, yy_, xx_, oy, ox), 1))
        out['c5'][idx] = b5; out['c5y'][idx] = b5y
        # c6/c7 radial derivative on ring
        best6 = np.zeros(len(idx)); c7 = np.zeros(len(idx))
        for j, rho in enumerate((rv, 1.25 * rv)):
            R = int(np.ceil(rho + 1)); gy, gx = np.mgrid[-R:R + 1, -R:R + 1]; dist = np.hypot(gy, gx)
            m = (np.abs(dist - rho) <= 1) & (dist > 0)
            oy2, ox2 = gy[m], gx[m]; uy, ux = oy2 / dist[m], ox2 / dist[m]
            ang = np.arctan2(oy2, ox2); sec = ((ang + np.pi) / (2 * np.pi) * 12).astype(int) % 12
            g = np.zeros((len(idx), len(oy2), 3))
            for c in range(3):
                g[..., c] = gather(dYy[..., c], yy_, xx_, oy2, ox2) * uy + gather(dYx[..., c], yy_, xx_, oy2, ox2) * ux
            gm = np.nanmean(g, 1); gm = np.nan_to_num(gm)
            n6 = np.linalg.norm(gm, axis=1)
            best6 = np.maximum(best6, n6)
            if j == 0:
                u = gm / np.maximum(n6, 1e-12)[:, None]
                proj = np.einsum('nkc,nc->nk', g, u)
                ms = np.full((len(idx), 12), np.nan)
                for s_ in range(12):
                    ss = sec == s_
                    if ss.any():
                        with np.errstate(all='ignore'):
                            ms[:, s_] = np.nanmean(proj[:, ss], 1)
                with np.errstate(all='ignore'):
                    c7 = np.nan_to_num(np.nanpercentile(ms, 25, axis=1))
        out['c6'][idx] = best6; out['c7'][idx] = c7
    # c9 DoG of tau, sigma in {r, 1.5 r}: G(sigma/1.6) - G(sigma), extreme within 8 px
    oy9, ox9 = offsets_disc(8.0)
    cache = {}
    def G(s):
        k = round(s, 4)
        if k not in cache:
            cache[k] = GT.gauss(s)
        return cache[k]
    for rv in radii:
        idx = np.nonzero(r == rv)[0]; yy_, xx_ = yi[idx], xi[idx]
        best = np.zeros(len(idx)); sgn = np.zeros(len(idx))
        for s in (rv, 1.5 * rv):
            Dg = G(s / 1.6) - G(s)
            v = gather(Dg, yy_, xx_, oy9, ox9)
            k = np.nanargmax(np.abs(v), 1); val = v[np.arange(len(idx)), k]
            upd = np.abs(val) > best
            best[upd] = np.abs(val[upd]); sgn[upd] = np.sign(val[upd])
        out['c9'][idx] = best; out['c9sign'][idx] = sgn
    out['c9s'] = out['c9'] * out['c9sign']
    # c8 region, on lum and on the whitened channel with largest |disc-annulus|
    for i in range(N):
        c8, st, ar, lk = region(lum, yi[i], xi[i], r[i])
        out['c8'][i], out['c8b'][i], out['c8area'][i], out['c8leak'][i] = c8, st, ar, lk
        c8y, sty, _, _ = region(Y[..., ych_best[i]], yi[i], xi[i], r[i])
        out['c8y'][i], out['c8yb'][i] = c8y, sty
    out['ych'] = ych_best.astype(float)
    np.savez(f'{OUT}/{fid}.npz', **out)
    return time.time() - t0, N


if __name__ == '__main__':
    for fid in sys.argv[1:]:
        if os.path.exists(f'{OUT}/{fid}.npz'):
            continue
        try:
            dt, N = frame(fid)
            print(fid, N, f'{dt:.1f}s', flush=True)
        except Exception as e:
            import traceback; traceback.print_exc()
            print(fid, 'FAILED', e, flush=True)
