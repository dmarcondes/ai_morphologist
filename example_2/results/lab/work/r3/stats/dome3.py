"""dome3: for commitment R9 (dome at the frame's own scale, read later by the lab). Fields and cache only.

cand(rgb, lwir, P) -> (T, names, aux):
  T     = M.candidates(rgb, lwir, P) (delivered table: y, x, r, statistic, band, V reading, Th reading) with 13 EXTRA
          columns: column 7 + k = max of the raw concentricity D_k within max(1, round(r_k / 3)) px of the candidate
          (scipy.ndimage.maximum_filter, square of that half-size, then indexed at the candidate's integer position).
          r_k / 3 is the half-size of the reading window of peak_table (registration tolerance of a reading).
  names = ['V', 'Th'] (unchanged: the extra columns are not statistics of the mixture).
  aux   = {'dome_lists': [a_0 .. a_12], 'dome_pos': [(n_k, 2) int16 y, x], 'dome_seconds': s}; a_k = values of the
          local maxima of D_k over the frame (D_k == max in a (2h+1)^2 window, h = max(2, round(r_k / 2))), strongest
          first, at most 400 (P['peak_max']); dome_pos gives their positions (same order).
Concentricity D (copied from work/r2/stats/visible2.py, which adapted reviews/P1_radial.py of referee P; not imported
because that module loads the round-1 operator): D(x, R) = sum_c [sum_k n_k (m_k - m)^2] / sum_c [sum_disc (I - m)^2
+ N eps^2], rings k of 1 px ((k - 1/2, k + 1/2], k = 0 the centre pixel), last ring (K - 1/2, R + 1/2], disc
rho <= R + 1/2, three rgb channels summed, rgb presmoothed by a Gaussian of 0.7 px, eps = 2 grey levels (referee P).
Raw values in [0, 1]."""
import os, sys, time
import numpy as np
import scipy.fft as sfft
from scipy import ndimage as ndi
_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(_HERE)); import lab
M = lab.model()
EPS_D = 2.0

_K64 = {}
class Conv64:
    """float64 FFT correlation with radial kernels (reflecting boundary), for the variance ratios of D"""
    def __init__(self, shape, pad):
        self.H, self.W = shape; self.pad = pad
        self.fs = (sfft.next_fast_len(self.H + 2 * pad, real=True), sfft.next_fast_len(self.W + 2 * pad, real=True))
        if self.fs not in _K64:
            yy, xx = np.meshgrid(np.fft.fftfreq(self.fs[0]) * self.fs[0], np.fft.fftfreq(self.fs[1]) * self.fs[1], indexing='ij')
            _K64[self.fs] = dict(rr=np.hypot(yy, xx), k={})
        self.rr = _K64[self.fs]['rr']; self.kc = _K64[self.fs]['k']
    def fft(self, im): return sfft.rfft2(np.pad(np.asarray(im, np.float64), self.pad, mode='reflect'), s=self.fs)
    def kern(self, key, mask):
        if key not in self.kc: m = mask(self.rr); self.kc[key] = (np.conj(sfft.rfft2(m.astype(np.float64))), float(m.sum()))
        return self.kc[key]
    def mean(self, F, key, mask):
        K, n = self.kern(key, mask); out = sfft.irfft2(F * K, s=self.fs); p = self.pad
        return out[p:p + self.H, p:p + self.W] / n, n

def concentricity(rgb, P, eps=EPS_D):
    """(13, H, W) float32 in [0, 1] (work/r2/stats/visible2.py, verbatim)"""
    radii = P['radii']; H, W = rgb.shape[:2]; cv = Conv64((H, W), int(np.ceil(radii.max())) + 3)
    img = ndi.gaussian_filter(rgb.astype(np.float64), (0.7, 0.7, 0))
    Ks = [int(np.floor(R + 0.5)) for R in radii]
    num = np.zeros((len(radii), H, W)); den = np.zeros((len(radii), H, W))
    for c in range(3):
        I = img[..., c] - img[..., c].mean(); FI = cv.fft(I); FI2 = cv.fft(I * I)
        s1 = np.zeros((H, W)); s2 = np.zeros((H, W)); k = 0
        for i, R in enumerate(radii):
            while k < Ks[i]:
                m, n = cv.mean(FI, ('ring', k), lambda rr, k=k: (rr > k - 0.5) & (rr <= k + 0.5)); s1 += n * m; s2 += n * m * m; k += 1
            mL, nL = cv.mean(FI, ('last', R), lambda rr, R=R, K=Ks[i]: (rr > K - 0.5) & (rr <= R + 0.5))
            m2, N = cv.mean(FI2, ('disc', R), lambda rr, R=R: rr <= R + 0.5)
            m = (s1 + nL * mL) / N
            num[i] += s2 + nL * mL * mL - N * m * m
            den[i] += N * np.maximum(m2 - m * m, 0) + N * eps * eps
    return (num / den).astype(np.float32)

def local_maxima(F, h, nmax):
    pk = np.argwhere(F == ndi.maximum_filter(F, 2 * h + 1, mode='nearest')); v = F[pk[:, 0], pk[:, 1]]
    o = np.argsort(-v, kind='stable')[:nmax]; return v[o].astype(np.float32), pk[o].astype(np.int16)

def cand(rgb, lwir, P):
    T, names = M.candidates(rgb, lwir, P)
    t = time.time(); D = concentricity(rgb, P); radii = P['radii']
    yi = T[:, 0].astype(int); xi = T[:, 1].astype(int); extra = np.zeros((len(T), len(radii)))
    lists, pos = [], []
    for k, r in enumerate(radii):
        h = max(1, int(round(r / 3))); extra[:, k] = ndi.maximum_filter(D[k], 2 * h + 1, mode='nearest')[yi, xi]
        v, p = local_maxima(D[k], max(2, int(round(r / 2))), P['peak_max']); lists.append(v); pos.append(p)
    sec = time.time() - t
    return np.column_stack([T, extra]), list(names), dict(dome_lists=lists, dome_pos=pos, dome_seconds=sec)
