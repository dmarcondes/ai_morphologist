"""P2_scale_fields.py fid [fid...] -> /tmp/p2/scale/fr/<fid>.npz
Scale-specific whole-frame fields F1..F6 at the frame scale (R_est and R_true), AT and AP scale classes, and their local maxima.
Read-only on the lab. Resumable: skips frames whose output exists.
  F1 dome   : P1_radial S(x, rho) (RGB smoothed by Gaussian 0.7 px as in P1; integer radius round(rho), min 2; eps = 2 grey levels)
  F2 blob   : sigma^2 * || LoG_sigma * Y || over the 3 whitened channels, sigma = rho / sqrt 2
  F3 disc   : || mean_disc(rho) Y - mean_annulus(1.3 rho, 2 rho] Y ||
  F4 rim    : || ring mean (|d - rho| <= 1) of the radial Gaussian derivative (sigma = 1) of Y ||
  F5 therm  : | mean_disc(rho) tau - mean_annulus tau |   (registration tolerance 6 px applied at matching, not as a max filter)
  F6        : z(F1) + z(F2) (sum of the robust-standardised combined maps)
Combination over the factor set (AT: {0.8,1,1.25} R; AP: {0.3,0.45,0.65} R, min 1.5): max of robust z-scores
z = (v - median) / (1.4826 MAD). Local maxima: v == max over a disc of radius rho0 (AT rho0 = R, AP rho0 = max(0.45 R, 1.5))."""
import sys, os, pickle, time, json
import numpy as np
import scipy.fft as sfft
from scipy import ndimage as ndi
sys.path.insert(0, 'operators/final'); sys.path.insert(0, 'reviews')
from model import whiten, thermal_scalar
from P2_scale_common import r_est, r_true, FULLP
OUT = '/tmp/p2/scale/fr'
H, W = 512, 640
FULL = pickle.load(open(FULLP, 'rb'))
FIELDS = ['F1', 'F2', 'F3', 'F4', 'F5', 'F6']


class FF:
    def __init__(self, pad):
        self.pad = pad
        self.fs = (sfft.next_fast_len(H + 2 * pad, real=True), sfft.next_fast_len(W + 2 * pad, real=True))
        yy, xx = np.meshgrid(np.round(np.fft.fftfreq(self.fs[0]) * self.fs[0]), np.round(np.fft.fftfreq(self.fs[1]) * self.fs[1]), indexing='ij')
        self.yy, self.xx, self.rr = yy, xx, np.hypot(yy, xx)
        wy = 2 * np.pi * np.fft.fftfreq(self.fs[0])[:, None]; wx = 2 * np.pi * np.fft.rfftfreq(self.fs[1])[None, :]
        self.wy, self.wx, self.w2 = wy, wx, wy ** 2 + wx ** 2

    def fft(self, im):
        return sfft.rfft2(np.pad(np.asarray(im, np.float64), self.pad, mode='reflect'), s=self.fs)

    def back(self, X):
        p = self.pad; return sfft.irfft2(X, s=self.fs)[p:p + H, p:p + W]

    def K(self, k):  # correlation transfer for a real kernel given on the wrapped grid
        return np.conj(sfft.rfft2(k))


def rz(v):
    s = v[::3, ::3].ravel(); m = np.median(s); d = 1.4826 * np.median(np.abs(s - m)) + 1e-12
    return (v - m) / d


def disc_fp(r):
    R = int(np.ceil(r)); yy, xx = np.mgrid[-R:R + 1, -R:R + 1]; return np.hypot(yy, xx) <= r


def maxima(v, r0):
    mf = ndi.maximum_filter(v, footprint=disc_fp(r0), mode='nearest')
    m = (v == mf)
    # plateaus: keep one pixel per connected plateau component
    lab, n = ndi.label(m)
    if n < m.sum():
        idx = ndi.find_objects(lab)
        ys, xs = [], []
        pos = ndi.labeled_comprehension(np.arange(v.size).reshape(v.shape), lab, np.arange(1, n + 1), np.min, np.int64, -1)
        ys, xs = np.unravel_index(pos, v.shape)
    else:
        ys, xs = np.nonzero(m)
    vv = v[ys, xs]; o = np.argsort(-vv, kind='stable')
    return ys[o].astype(np.int16), xs[o].astype(np.int16), vv[o].astype(np.float32)


def frame(fid):
    t0 = time.time()
    rgb = np.load(f'data/{fid}/rgb.npy'); lw = np.load(f'data/{fid}/lwir.npy')
    scales = {'est': r_est(FULL[fid]), 'true': r_true(fid)}
    rhos = set()
    plan = {}
    for mode, R in scales.items():
        if R is None: continue
        plan[(mode, 'AT')] = ([f * R for f in (0.8, 1.0, 1.25)], R)
        plan[(mode, 'AP')] = ([max(f * R, 1.5) for f in (0.3, 0.45, 0.65)], max(0.45 * R, 1.5))
        for v in plan.values(): rhos.update(v[0])
    rmax = max(rhos); pad = int(np.ceil(2 * rmax)) + 4
    T = FF(pad)
    Y = whiten(rgb).astype(np.float64); tau = thermal_scalar(lw).astype(np.float64)
    FY = [T.fft(Y[..., c]) for c in range(3)]; Ft = T.fft(tau)
    # gaussian derivatives sigma 1 of Y
    G1 = np.exp(-0.5 * T.w2)
    gy = [T.back(F * 1j * T.wy * G1) for F in FY]; gx = [T.back(F * 1j * T.wx * G1) for F in FY]
    Fgy = [T.fft(g) for g in gy]; Fgx = [T.fft(g) for g in gx]
    # ---- F1 dome: cumulative ring sums ----
    Rint = sorted(set(max(int(round(r)), 2) for r in rhos)); Rm = max(Rint)
    sm = ndi.gaussian_filter(rgb.astype(np.float64), (0.7, 0.7, 0))
    FI = [T.fft(sm[..., c]) for c in range(3)]; FI2 = [T.fft(sm[..., c] ** 2) for c in range(3)]
    A1 = [np.zeros((H, W)) for _ in range(3)]; A2 = [np.zeros((H, W)) for _ in range(3)]; E = [np.zeros((H, W)) for _ in range(3)]
    Ncum = 0.0; dome = {}
    for r in range(0, Rm + 1):
        k = ((T.rr > r - 0.5) & (T.rr <= r + 0.5)).astype(np.float64); n = k.sum(); K = T.K(k); Ncum += n
        for c in range(3):
            s1 = T.back(FI[c] * K); A1[c] += s1; A2[c] += T.back(FI2[c] * K); E[c] += s1 * s1 / n
        if r in Rint:
            N = Ncum; expl = 0; tot = 0
            for c in range(3):
                mm = A1[c] / N; expl = expl + E[c] - N * mm * mm; tot = tot + A2[c] - N * mm * mm
            dome[r] = np.maximum(expl, 0) / (np.maximum(tot, 0) + 3 * N * 4.0)
    del A1, A2, E, FI, FI2
    cache = {}

    def single(rho):
        if rho in cache: return cache[rho]
        out = {'F1': dome[max(int(round(rho)), 2)]}
        s = rho / np.sqrt(2); Lg = -T.w2 * np.exp(-0.5 * s * s * T.w2) * s * s
        out['F2'] = np.sqrt(sum(T.back(F * Lg) ** 2 for F in FY))
        kd = (T.rr <= rho).astype(np.float64); kd /= kd.sum(); ka = ((T.rr > 1.3 * rho) & (T.rr <= 2 * rho)).astype(np.float64); ka /= ka.sum()
        KDA = T.K(kd) - T.K(ka)
        out['F3'] = np.sqrt(sum(T.back(F * KDA) ** 2 for F in FY))
        ring = (np.abs(T.rr - rho) <= 1).astype(np.float64); n = ring.sum(); rr = np.where(T.rr > 0, T.rr, 1)
        Ky = T.K(ring * T.yy / rr / n); Kx = T.K(ring * T.xx / rr / n)
        out['F4'] = np.sqrt(sum(T.back(Fgy[c] * Ky + Fgx[c] * Kx) ** 2 for c in range(3)))
        out['F5'] = np.abs(T.back(Ft * KDA))
        cache[rho] = out; return out

    res = {'R_est': -1.0 if scales['est'] is None else scales['est'], 'R_true': -1.0 if scales['true'] is None else scales['true']}
    for (mode, cls), (rl, r0) in plan.items():
        comb = {}
        for Fn in FIELDS[:5]:
            comb[Fn] = np.max([rz(single(rho)[Fn]) for rho in rl], 0)
        comb['F6'] = rz(comb['F1']) + rz(comb['F2'])
        for Fn in FIELDS:
            ys, xs, vv = maxima(comb[Fn], r0)
            key = f'{mode}_{cls}_{Fn}'
            res[key + '_y'] = ys; res[key + '_x'] = xs; res[key + '_v'] = vv
        res[f'{mode}_{cls}_rho0'] = r0
    res['seconds'] = time.time() - t0
    np.savez_compressed(f'{OUT}/{fid}.npz', **res)
    return res['seconds']


if __name__ == '__main__':
    for fid in sys.argv[1:]:
        if os.path.exists(f'{OUT}/{fid}.npz'): continue
        try:
            s = frame(fid); print(fid, f'{s:.1f}s', flush=True)
        except Exception as e:
            import traceback; traceback.print_exc(); print(fid, 'FAILED', e, flush=True)
