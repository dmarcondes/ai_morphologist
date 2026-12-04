"""Round-2 visible statistics, variants of V (commitments C7, C8a, C8b).  Every fields_* returns {name: (13,H,W) float32},
always including the thermal field 'Th' unchanged from operators/round1/model.py:statistics (loaded by path).

Reused code (read, adapted, not imported):
  * reviews/S1_B_compute.py: otsu_eta (Otsu separability of the sigma=2 smoothed blue chromaticity B/(R+G+B+1)),
    the shadow mask (blue chromaticity above Otsu AND luminance below Otsu), the level eta_b > 0.65 for "two-phase".
  * reviews/P1_radial.py: the concentricity statistic (share of the disc variance explained by the radial mean profile,
    rings 1 px wide, noise floor 2 grey levels, the three colour channels summed, rgb pre-smoothed at 0.7 px).
  * reviews/S1_E_rimphase.py: same shadow mask (used only to report phases).

Constants and their origin
  SIGMA (P['sigma_v']=1 px), RING_HW (P['ring_hw']=0.75 px), w_cap 5, q_tail: unchanged from the model (PARAMS).
  exact ranks: w_k = -ln((N-k+1)/N), k = 1..N ascending rank of the energy: the empirical law itself (max ln N).
  ETA_2PHASE = 0.65: referee S1-B level, just above 2/pi = 0.637 (Otsu separability of one Gaussian); set on the
    distribution of eta over frames, not on errors.
  LOG_OFS = 16 grey levels: log(1 + I/16). The multiplicative illumination model holds above the camera's offset/noise
    floor; shadowed red is at 0-15 grey levels in its 1st percentile and 28-44 in its 10th, where log(I+1) would amplify
    the 1-level quantisation step ~10x relative to the shadow median (75) -- log(1+I/16) is linear below 1/16 of the
    8-bit range and logarithmic above it (README's first option).
  D: eps = 2 grey levels (referee P), rings 1 px, presmoothing 0.7 px (referee P).
  Robust covariance of L3: Gnanadesikan-Kettenring with the MAD scale (1.4826 MAD), a convention; correlation clipped
    to |rho| <= 0.99 only to keep Sigma invertible.
"""
import os, importlib.util, numpy as np
import scipy.fft as sfft
from scipy import ndimage as ndi
from scipy.special import i0e
from skimage.filters import threshold_otsu

_HERE = os.path.dirname(os.path.abspath(__file__))
_MODEL = os.path.normpath(os.path.join(_HERE, '..', '..', '..', 'operators', 'round1', 'model.py'))
_sp = importlib.util.spec_from_file_location('r1_model_vis2', _MODEL); B = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(B)

ETA_2PHASE = 0.65
LOG_OFS = 16.0
EPS_D = 2.0
W_CAP = 5.0

# ---------------------------------------------------------------- weights (gradient surprise)
def w_cap(tr, cap=W_CAP):
    """the model's weight: -ln(1 - F(e)), F by 4096-bin histogram, capped"""
    return np.minimum(-np.log(1 - B.rank01(tr) + 1e-6), cap).astype(np.float32)

def w_exact(tr):
    """exact empirical ranks, no cap: w = -ln((N-k+1)/N), max ln N"""
    a = tr.ravel(); N = a.size; k = np.empty(N, np.float64); k[np.argsort(a, kind='stable')] = np.arange(1, N + 1)
    return (-np.log((N - k + 1) / N)).reshape(tr.shape).astype(np.float32)

def w_phase(tr, mask, cap=W_CAP):
    """capped weight, F = empirical law of the energy within the pixel's own phase (mask / ~mask)"""
    w = np.empty(tr.shape, np.float32)
    for m in (mask, ~mask):
        if m.sum() > 100: w[m] = np.minimum(-np.log(1 - B.rank01(tr[m]) + 1e-6), cap)
        else: w[m] = w_cap(tr)[m]
    return w

def lnI0(w):
    w = w.astype(np.float64); return (np.log(i0e(w)) + w).astype(np.float32)

# ---------------------------------------------------------------- orientation tensors (as model.orientation_field / line_field)
def tensors(chans, sigma):
    """[(cos2theta, sin2theta, trace) of the first-order tensor, (...) of the squared Hessian]"""
    Jxx = Jyy = Jxy = 0; Sxx = Syy = Sxy = 0
    for c in chans:
        gy = ndi.gaussian_filter(c, sigma, order=(1, 0)); gx = ndi.gaussian_filter(c, sigma, order=(0, 1))
        Jxx = Jxx + gx * gx; Jyy = Jyy + gy * gy; Jxy = Jxy + gx * gy
        hxx = ndi.gaussian_filter(c, sigma, order=(0, 2)); hyy = ndi.gaussian_filter(c, sigma, order=(2, 0))
        hxy = ndi.gaussian_filter(c, sigma, order=(1, 1))
        Sxx = Sxx + hxx * hxx + hxy * hxy; Syy = Syy + hyy * hyy + hxy * hxy; Sxy = Sxy + hxy * (hxx + hyy)
    out = []
    for (a, b, c) in ((Jxx, Jyy, Jxy), (Sxx, Syy, Sxy)):
        nrm = np.sqrt((a - b) ** 2 + 4 * c ** 2) + 1e-12
        out.append(((a - b) / nrm, 2 * c / nrm, a + b))
    return out

# ---------------------------------------------------------------- ring machinery
class Ring:
    def __init__(self, shape, P):
        self.P = P; self.radii = P['radii']; self.hw = P['ring_hw']
        self.cv = B.Conv(shape, int(2.5 * self.radii.max()) + 4)
    def n(self, r):
        return float((np.abs(self.cv.rr - r) <= self.hw).sum())
    def aligned(self, c, s, w):
        """per radius: ring mean of w cos 2(theta - phi)"""
        F1 = self.cv.fft(c * w); F2 = self.cv.fft(s * w)
        return [B.ring_alignment(self.cv, F1, F2, r, self.hw) for r in self.radii]
    def scalar(self, g):
        """per radius: ring mean of the scalar image g"""
        F = self.cv.fft(g); hw = self.hw
        return [self.cv.corr(F, ('ringm', r, hw), lambda y, x, rr, r=r: np.abs(rr - r) <= hw) / self.n(r) for r in self.radii]

def _tail(stack, P):
    q0, q1 = P['q_tail']; return np.stack([B.tail_logp(a, q0, q1) for a in stack]).astype(np.float32)

def thermal(rgb, lwir, P):
    return B.statistics(rgb, lwir, P)[1]

# ---------------------------------------------------------------- colour inputs
def whiten_n(X):
    """as model.whiten for any number of channels (H,W,k)"""
    k = X.shape[-1]; Z = X.reshape(-1, k).astype(np.float64); mu = Z[::9].mean(0); C = np.cov(Z[::9].T) + 1e-6 * np.eye(k)
    ev, U = np.linalg.eigh(C)
    return ((X.astype(np.float64) - mu) @ (U / np.sqrt(ev))).astype(np.float32)

def otsu_eta(a):
    """reviews/S1_B_compute.py: Otsu threshold and separability eta = between-class / total variance"""
    v = a[::2, ::2].ravel(); t = threshold_otsu(v, nbins=256)
    lo = v[v <= t]; hi = v[v > t]; w0 = lo.size / v.size; w1 = 1 - w0
    eta = w0 * w1 * (lo.mean() - hi.mean()) ** 2 / v.var() if lo.size and hi.size else 0.0
    return float(t), float(eta)

def phases(rgb):
    """two-phase decision from the frame alone. returns dict(eta_b, eta_L, two=bool, shadow=mask, sun=mask)"""
    f = rgb.astype(np.float32); R, G, Bc = f[..., 0], f[..., 1], f[..., 2]
    Ls = ndi.gaussian_filter((R + G + Bc) / 3, 2); bs = ndi.gaussian_filter(Bc / (R + G + Bc + 1), 2)
    tb, eb = otsu_eta(bs); tL, eL = otsu_eta(Ls)
    blue = bs > tb; dark = Ls < tL
    return dict(eta_b=eb, eta_L=eL, two=eb > ETA_2PHASE, shadow=blue & dark, sun=~blue & ~dark)

def logrgb(rgb):
    return np.log1p(rgb.astype(np.float32) / LOG_OFS)

def project_out(X, e):
    """coordinates of X (H,W,3) in the plane orthogonal to e (2 channels)"""
    e = e / np.linalg.norm(e); M = np.eye(3) - np.outer(e, e); ev, U = np.linalg.eigh(M)
    U2 = U[:, ev > 0.5]                                     # orthonormal basis of the plane
    return (X.reshape(-1, 3) @ U2).reshape(X.shape[:2] + (2,)).astype(np.float32)

def chans_P2(rgb):
    ph = phases(rgb)
    if not ph['two']: Y = B.whiten(rgb)
    else:
        X = logrgb(rgb); e = X[ph['shadow']].mean(0) - X[ph['sun']].mean(0)
        Y = whiten_n(project_out(X, e))
    return [Y[..., c] for c in range(Y.shape[-1])], ph

def chans_P2b(rgb):
    X = logrgb(rgb); Z = X.reshape(-1, 3)[::9].astype(np.float64); ev, U = np.linalg.eigh(np.cov(Z.T))
    Y = whiten_n(project_out(X, U[:, -1]))
    return [Y[..., c] for c in range(2)]

def chans_default(rgb):
    Y = B.whiten(rgb); return [Y[..., c] for c in range(3)]

# ---------------------------------------------------------------- the visible ring statistics
def V_present(chans, P, wfun=w_cap, ring=None):
    """the model's V: added orders, w = wfun(trace)"""
    ring = ring or Ring(chans[0].shape, P); t1 = 0; t2 = 0
    for (c, s, tr) in tensors(chans, P['sigma_v']):
        w = wfun(tr); t1 = t1 + c * w; t2 = t2 + s * w
    return _tail(ring.aligned(t1, t2, 1.0), P)

def robust_comb(a, b):
    """(1,1) Sigma^-1 (a - med a, b - med b), Sigma the Gnanadesikan-Kettenring/MAD covariance over the frame"""
    def mad(v): m = np.median(v); return m, 1.4826 * np.median(np.abs(v - m)) + 1e-12
    sa_ = a.ravel()[::3]; sb_ = b.ravel()[::3]
    ma, sa = mad(sa_); mb, sb = mad(sb_)
    u = (sa_ - ma) / sa; v = (sb_ - mb) / sb
    _, sp = mad(u + v); _, sm = mad(u - v); rho = np.clip((sp ** 2 - sm ** 2) / (sp ** 2 + sm ** 2), -0.99, 0.99)
    S = np.array([[sa * sa, rho * sa * sb], [rho * sa * sb, sb * sb]]); g = np.linalg.solve(S, np.ones(2))
    return (g[0] * (a - ma) + g[1] * (b - mb)).astype(np.float32)

def visible_variant(rgb, P, form, chans=None):
    chans = chans if chans is not None else chans_default(rgb); ring = Ring(rgb.shape[:2], P)
    if form == 'ref': return V_present(chans, P, w_cap, ring)
    if form == 'L0': return V_present(chans, P, w_exact, ring)
    wf = w_cap if form == 'L3cap' else w_exact
    T = tensors(chans, P['sigma_v']); per = []
    for (c, s, tr) in T:
        w = wf(tr); A = np.stack(ring.aligned(c, s, w))
        if form == 'L3cap': per.append(A); continue
        G = np.stack(ring.scalar(lnI0(w))); M = np.stack(ring.scalar(w)) if form == 'L2' else 0
        per.append(A - G + M)
    if form == 'L1_1': return _tail(per[0], P)
    if form == 'L1_2': return _tail(per[1], P)
    if form in ('L1', 'L2'): return _tail(per[0] + per[1], P)
    if form in ('L3cap', 'L3L1'):
        return _tail(np.stack([robust_comb(per[0][i], per[1][i]) for i in range(len(P['radii']))]), P)
    raise ValueError(form)

# ---------------------------------------------------------------- concentricity D (reviews/P1_radial.py, every pixel, every radius)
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
    """D(x,R) = sum_c [sum_k n_k (m_k - m)^2] / sum_c [sum_D (I - m)^2 + N eps^2], rings k: (k-1/2, k+1/2] (k=0: the
    centre pixel), the last ring (K-1/2, R+1/2], disc rho <= R+1/2 (as reviews/P1_radial.py, non-integer R allowed)"""
    radii = P['radii']; H, W = rgb.shape[:2]; cv = Conv64((H, W), int(np.ceil(radii.max())) + 3)
    img = ndi.gaussian_filter(rgb.astype(np.float64), (0.7, 0.7, 0))
    Ks = [int(np.floor(R + 0.5)) for R in radii]; kmax = max(Ks)
    num = np.zeros((len(radii), H, W)); den = np.zeros((len(radii), H, W))
    for c in range(3):
        I = img[..., c] - img[..., c].mean(); FI = cv.fft(I); FI2 = cv.fft(I * I)
        s1 = np.zeros((H, W)); s2 = np.zeros((H, W)); k = 0       # running sums over the full rings: n m, n m^2
        for i, R in enumerate(radii):
            while k < Ks[i]:
                m, n = cv.mean(FI, ('ring', k), lambda rr, k=k: (rr > k - 0.5) & (rr <= k + 0.5)); s1 += n * m; s2 += n * m * m; k += 1
            mL, nL = cv.mean(FI, ('last', R), lambda rr, R=R, K=Ks[i]: (rr > K - 0.5) & (rr <= R + 0.5))
            m2, N = cv.mean(FI2, ('disc', R), lambda rr, R=R: rr <= R + 0.5)
            m = (s1 + nL * mL) / N                                  # disc mean = weighted ring means
            num[i] += s2 + nL * mL * mL - N * m * m                 # sum_k n_k (m_k - m)^2
            den[i] += N * np.maximum(m2 - m * m, 0) + N * eps * eps
    return (num / den).astype(np.float32)

# ---------------------------------------------------------------- the statistics functions for run3.py
def _mk(form):
    def f(rgb, lwir, P): return {'V': visible_variant(rgb, P, form), 'Th': thermal(rgb, lwir, P)}
    f.__name__ = 'fields_' + form; return f
fields_ref = _mk('ref'); fields_L0 = _mk('L0'); fields_L1_1 = _mk('L1_1'); fields_L1_2 = _mk('L1_2'); fields_L1 = _mk('L1')
fields_L2 = _mk('L2'); fields_L3cap = _mk('L3cap'); fields_L3L1 = _mk('L3L1')

def V_P2(rgb, P):
    chans, ph = chans_P2(rgb); return V_present(chans, P)
def V_P2b(rgb, P):
    return V_present(chans_P2b(rgb), P)
def V_P2c(rgb, P):
    ph = phases(rgb); chans = chans_default(rgb)
    if not ph['two']: return V_present(chans, P)
    return V_present(chans, P, lambda tr: w_phase(tr, ph['shadow']))

def fields_P2(rgb, lwir, P): return {'V': V_P2(rgb, P), 'Th': thermal(rgb, lwir, P)}
def fields_P2b(rgb, lwir, P): return {'V': V_P2b(rgb, P), 'Th': thermal(rgb, lwir, P)}
def fields_P2c(rgb, lwir, P): return {'V': V_P2c(rgb, P), 'Th': thermal(rgb, lwir, P)}

def D_field(rgb, P): return _tail(concentricity(rgb, P), P)
def fields_D(rgb, lwir, P):
    V, Th = B.statistics(rgb, lwir, P)            # V = the default statistic (identical to visible_variant 'ref')
    return {'V': V, 'D': D_field(rgb, P), 'Th': Th}
def fields_Donly(rgb, lwir, P):
    return {'D': D_field(rgb, P), 'Th': thermal(rgb, lwir, P)}
def _best_P2(rgb, P):
    return {'P2': V_P2, 'P2b': V_P2b, 'P2c': V_P2c}[P.get('vis2_best', 'P2')](rgb, P)
def fields_P2D(rgb, lwir, P):
    return {'V': _best_P2(rgb, P), 'D': D_field(rgb, P), 'Th': thermal(rgb, lwir, P)}

