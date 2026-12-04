"""Mine detector for paired visible / thermal drone frames -- model and operator steps (round 2).

Model (reports/FINAL_REPORT.md):
  * a mine is a compact man-made object bounded by a closed regular rim: in the visible image the rim is an edge or a
    thin line, strong for the frame, whose normal points along the radius [statistic V]; in the thermal image the mine
    differs from its surround in level (either sign) and shows a rim or crescent [statistic Th];
  * the background is a texture whose statistics are estimated in every frame: each evidence is u = -ln(tail
    probability) under the law of the frame's own candidates, so it means the same on every frame;
  * the candidates of a frame are a mixture of background and mines. On background the evidences are independent
    Exp(1) variables with an atom at 0. A mine shows in sensor k with probability q_k and its evidence then has an
    exponential law of rate a_k < 1 (a Lehmann alternative); otherwise it is silent there. The number of mines in
    view has a Gamma-Poisson law. a_k, q_k and the share of mines are estimated in the frame, with priors;
  * mines were laid in a regular pattern: the distance from a mine to the nearest other mine, in units of the frame's
    own typical spacing, has a narrow law, while a background object falls anywhere [spacing evidence];
  * the answer is the set of objects whose posterior probability of being a mine is at least 1/2.

Every constant is in PARAMS with its origin (the report tabulates them).
"""
import numpy as np
import scipy.fft as sfft
from scipy import ndimage as ndi

PARAMS = dict(
    # ---- geometry of the measurement
    radii=np.round(2.0 * 1.25 ** np.arange(13), 2),  # ring radii 2..29 px: mine radii seen from 5 m to above 20 m
    bands=[(0, 3), (3, 6), (6, 9), (9, 13)],         # bands of radii: 2-3.1, 3.9-6.1, 7.6-11.9, 14.9-29 px
    sigma_v=1.0,       # px, derivative scale in the visible image (its resolution is about one frame pixel)
    sigma_t=2.0,       # px, derivative scale in the thermal image (native 336x256 shown at 640x512: 1.9 px per sample)
    w_cap=5.0,         # cap of the gradient surprise -ln(1 - rank) (Winsorisation at the top 0.7% of the frame)
    ring_hw=0.75,      # px, half-width of the visible ring
    ring_hw_t=(1.0, 0.15),  # thermal ring half-width max(1, 0.15 r): blur of the thermal camera
    annulus=(1.3, 2.0),     # surround of the thermal contrast, in units of r
    q_tail=(0.90, 0.99),    # quantiles of the per-radius transform that makes radii commensurable
    peak_max=400,      # peaks kept per band and statistic
    # ---- law of a list of peaks (statistic x band): what n values certify
    tail_frac=0.30, tail_min=40,   # the tail starts at the top 30% of the list (at least 40 values)
    tail_keep=0.70,                # its scale is estimated with the largest 30% of the excesses censored (mines are there)
    s_ref=2.0,         # level (nats) above which the calibration on the band's candidates is a constant shift
    # ---- mixture
    prior_a=((9.06, 107.24), (1.29, 5.47)),   # Gamma(shape, rate) law of a_k across frames, k = visible, thermal
    prior_q=((8.95, 1.02), (1.92, 1.55)),     # Beta law of q_k across frames
    mines_shape=5.39, mines_rate=0.399 / 3.4, # Gamma law of the expected number of mine CANDIDATES in view: mines in
                                              # view have mean 13.5, sd 5.8; a mine gives 3.4 candidates
    band_smooth=0.25,  # pseudo-count per band in the split of the expected number of mines among the bands
    max_iter=300, tol=1e-4,
    link=-2.0,         # log-odds above which a concentric candidate extends an object (posterior 12%)
    # ---- spacing law (dimensionless: distances in units of the frame's own median nearest-neighbour distance)
    layout=dict(miss=dict(m=-0.149, sigma=0.275, eta=0.015),   # a mine the sensors did not answer
                ans=dict(m=0.004, sigma=0.123, eta=0.103),     # a mine the sensors answered
                min_anchors=4, cv_max=0.5, grid=4, bin=0.1, max_iter=6),
    threshold=0.0,     # posterior log-odds 0: P(mine | evidence) >= 1/2, the Bayes rule for misses + false answers
    # ---- built, measured and not adopted (report, section 7); the values below switch them off
    orders='sum',      # 'cov': the two orders of the visible vote combined through their background covariance (C7)
    eta_two=None,      # 0.65: frames lit by two illuminants get log colours with the illuminant direction removed (C8)
    log_offset=16.0,   # grey levels, used only with eta_two: log(1 + I/16)
)

# ---------------------------------------------------------------- image algebra
_KC = {}
class Conv:
    """correlation with radial kernels by FFT, reflecting boundary; kernels cached per process"""
    def __init__(self, shape, pad):
        self.H, self.W = shape; self.pad = pad
        self.fs = (sfft.next_fast_len(self.H + 2 * pad, real=True), sfft.next_fast_len(self.W + 2 * pad, real=True))
        if self.fs not in _KC:
            yy, xx = np.meshgrid(np.fft.fftfreq(self.fs[0]) * self.fs[0], np.fft.fftfreq(self.fs[1]) * self.fs[1], indexing='ij')
            _KC[self.fs] = dict(yy=yy.astype(np.float32), xx=xx.astype(np.float32), rr=np.hypot(yy, xx).astype(np.float32), k={})
        c = _KC[self.fs]; self.yy = c['yy']; self.xx = c['xx']; self.rr = c['rr']; self.kc = c['k']
    def fft(self, im):
        return sfft.rfft2(np.pad(np.asarray(im, np.float32), self.pad, mode='reflect'), s=self.fs)
    def corr(self, F, key, fn, normalise=False):
        if key not in self.kc:
            k = fn(self.yy, self.xx, self.rr).astype(np.float32)
            if normalise: k = k / max(float(k.sum()), 1e-9)
            self.kc[key] = np.conj(sfft.rfft2(k))
        out = sfft.irfft2(F * self.kc[key], s=self.fs); p = self.pad
        return out[p:p + self.H, p:p + self.W]

def thermal_scalar(lw):
    """an increasing function of the camera's scaled value. Grey rendering: the grey level. Palette rendering
    (black-purple-red-yellow-white): R+G increases along the palette up to yellow, then B increases to white."""
    lw = lw.astype(np.float32); R, G, B = lw[..., 0], lw[..., 1], lw[..., 2]
    if np.mean(np.abs(R - B)) < 4 and np.mean(np.abs(R - G)) < 4:
        return (R + G + B) / 3.0
    return R + G + B * np.clip((G - 160.0) / 60.0, 0, 1)

def whiten(rgb):
    """colour coordinates in which the frame's colours have zero mean and unit covariance"""
    X = rgb.reshape(-1, 3).astype(np.float64); mu = X[::9].mean(0); C = np.cov(X[::9].T) + 1e-6 * np.eye(3)
    ev, U = np.linalg.eigh(C)
    return ((rgb.astype(np.float64) - mu) @ (U / np.sqrt(ev))).astype(np.float32)

def _otsu(a, nbins=256):
    """Otsu's threshold of the values a and its separability eta = between-class variance / total variance"""
    h, e = np.histogram(a, bins=nbins); c = 0.5 * (e[:-1] + e[1:]); h = h.astype(np.float64)
    w0 = np.cumsum(h); w1 = np.cumsum(h[::-1])[::-1]; m0 = np.cumsum(h * c) / np.maximum(w0, 1e-12); m1 = (np.cumsum((h * c)[::-1]) / np.maximum(w1[::-1], 1e-12))[::-1]
    v = w0[:-1] * w1[1:] * (m0[:-1] - m1[1:]) ** 2; t = c[int(np.argmax(v))]
    lo = a[a <= t]; hi = a[a > t]
    if lo.size == 0 or hi.size == 0: return float(t), 0.0
    f0 = lo.size / a.size; return float(t), float(f0 * (1 - f0) * (lo.mean() - hi.mean()) ** 2 / max(a.var(), 1e-12))

def two_phases(rgb, P):
    """is the frame lit by two illuminants (sun and sky-lit shadow)? The blue chromaticity B/(R+G+B), smoothed at
    2 px, is split by Otsu's threshold; the frame is two-phase if the split separates better than it separates a
    single Gaussian law (eta > P['eta_two'], just above 2/pi). Returns None, or the masks (shadow, sun): shadow =
    bluer and darker than the two Otsu thresholds, sun = neither."""
    f = rgb.astype(np.float32); R, G, B = f[..., 0], f[..., 1], f[..., 2]
    Ls = ndi.gaussian_filter((R + G + B) / 3, 2); bs = ndi.gaussian_filter(B / (R + G + B + 1), 2)
    tb, eb = _otsu(bs[::2, ::2].ravel()); tL, _ = _otsu(Ls[::2, ::2].ravel())
    if eb <= P['eta_two']: return None
    blue = bs > tb; dark = Ls < tL; sh = blue & dark; su = ~blue & ~dark
    if sh.sum() < 100 or su.sum() < 100: return None
    return sh, su

def colour_coordinates(rgb, P):
    """one-phase frame: whitened colours (3 channels). Two-phase frame: log colours with the direction of the change
    of illuminant (mean log colour of shadow minus that of sun) projected out, then whitened (2 channels): an edge
    of illumination alone has no contrast in these coordinates."""
    ph = two_phases(rgb, P) if P.get('eta_two') else None
    if ph is None:
        Y = whiten(rgb); return [Y[..., c] for c in range(3)]
    X = np.log1p(rgb.astype(np.float32) / P['log_offset']); e = X[ph[0]].mean(0) - X[ph[1]].mean(0); e = e / np.linalg.norm(e)
    ev, U = np.linalg.eigh(np.eye(3) - np.outer(e, e)); Z = (X.reshape(-1, 3) @ U[:, ev > 0.5]).astype(np.float64)
    mu = Z[::9].mean(0); C = np.cov(Z[::9].T) + 1e-6 * np.eye(2); lam, W = np.linalg.eigh(C)
    Y = ((Z - mu) @ (W / np.sqrt(lam))).astype(np.float32).reshape(rgb.shape[:2] + (2,))
    return [Y[..., c] for c in range(2)]

def rank01(a):
    h, e = np.histogram(a, bins=4096); cdf = np.concatenate([[0], np.cumsum(h)]) / a.size
    return np.interp(a, e, cdf).astype(np.float32)

def orientation_field(chans, sigma, w_cap):
    """(w cos 2theta, w sin 2theta): theta = orientation of the gradient (principal axis of the structure tensor
    summed over channels); w = -ln P(gradient energy >= observed) under the frame's own law (Exp(1) on background)"""
    Jxx = Jyy = Jxy = 0
    for c in chans:
        gy = ndi.gaussian_filter(c, sigma, order=(1, 0)); gx = ndi.gaussian_filter(c, sigma, order=(0, 1))
        Jxx = Jxx + gx * gx; Jyy = Jyy + gy * gy; Jxy = Jxy + gx * gy
    tr = Jxx + Jyy; nrm = np.sqrt((Jxx - Jyy) ** 2 + 4 * Jxy ** 2) + 1e-12
    w = np.minimum(-np.log(1 - rank01(tr) + 1e-6), w_cap)
    return ((Jxx - Jyy) / nrm * w).astype(np.float32), (2 * Jxy / nrm * w).astype(np.float32)

def line_field(chans, sigma, w_cap):
    """second-order companion of orientation_field for thin lines (rims, grooves, small dots): theta = principal axis
    of the squared Hessian summed over channels (the direction across the line); w = surprise of its trace."""
    Sxx = Syy = Sxy = 0
    for c in chans:
        hxx = ndi.gaussian_filter(c, sigma, order=(0, 2)); hyy = ndi.gaussian_filter(c, sigma, order=(2, 0))
        hxy = ndi.gaussian_filter(c, sigma, order=(1, 1))
        Sxx = Sxx + hxx * hxx + hxy * hxy; Syy = Syy + hyy * hyy + hxy * hxy; Sxy = Sxy + hxy * (hxx + hyy)
    tr = Sxx + Syy; nrm = np.sqrt((Sxx - Syy) ** 2 + 4 * Sxy ** 2) + 1e-12
    w = np.minimum(-np.log(1 - rank01(tr) + 1e-6), w_cap)
    return ((Sxx - Syy) / nrm * w).astype(np.float32), (2 * Sxy / nrm * w).astype(np.float32)

def ring_alignment(cv, F1, F2, r, hw):
    """A(x,r) = mean over the ring | |y-x| - r | <= hw of  w(y) cos 2(theta(y) - phi),  phi = polar angle of y-x"""
    def k1(y, x, rr): return np.where(np.abs(rr - r) <= hw, (x * x - y * y) / np.maximum(rr * rr, 1e-9), 0.0)
    def k2(y, x, rr): return np.where(np.abs(rr - r) <= hw, (2 * x * y) / np.maximum(rr * rr, 1e-9), 0.0)
    if ('n', r, hw) not in cv.kc: cv.kc[('n', r, hw)] = float((np.abs(cv.rr - r) <= hw).sum())
    return (cv.corr(F1, ('rc', r, hw), k1) + cv.corr(F2, ('rs', r, hw), k2)) / cv.kc[('n', r, hw)]

def combine_orders(a, b):
    """a, b: ring means of the first- and second-order votes at one radius. Over the frame (background) they have
    medians (ma, mb) and a covariance S, estimated robustly (scales by the median absolute deviation, correlation by
    the Gnanadesikan-Kettenring identity). A rim shifts both by the same amount (its mean surprise). The linear
    statistic with the largest ratio of shift to background spread is (1,1) S^-1 (a - ma, b - mb)."""
    def mad(v): m = np.median(v); return m, 1.4826 * np.median(np.abs(v - m)) + 1e-12
    sa_ = a.ravel()[::3]; sb_ = b.ravel()[::3]; ma, sa = mad(sa_); mb, sb = mad(sb_)
    u = (sa_ - ma) / sa; v = (sb_ - mb) / sb; sp = mad(u + v)[1]; sm = mad(u - v)[1]
    rho = float(np.clip((sp ** 2 - sm ** 2) / (sp ** 2 + sm ** 2), -0.99, 0.99))
    g = np.linalg.solve(np.array([[sa * sa, rho * sa * sb], [rho * sa * sb, sb * sb]]), np.ones(2))
    return (g[0] * (a - ma) + g[1] * (b - mb)).astype(np.float32)

def tail_logp(z, q0, q1, nb=4096):
    """-ln P(Z >= z) under the law of the field itself: empirical up to the quantile q0, exponential beyond with the
    rate given by the quantiles q0, q1. A per-scale increasing transform that puts all scales on one footing."""
    a = z.ravel()[::3]; lo, hi = np.percentile(a, [0.01, 99.99]); hi = max(hi, lo + 1e-6)
    h, e = np.histogram(a, bins=nb, range=(lo, hi)); cdf = np.concatenate([[0], np.cumsum(h)]) / len(a)
    z0 = np.interp(q0, cdf, e); z1 = np.interp(q1, cdf, e); beta = max((z1 - z0) / np.log((1 - q0) / (1 - q1)), 1e-9)
    F = np.interp(z, e, cdf)
    return np.where(z > z0, -np.log(1 - q0) + (z - z0) / beta, -np.log(np.maximum(1 - F, 1 - q0))).astype(np.float32)


# ---------------------------------------------------------------- REVIEW (m2_ringlr): derived visible statistic
# P['vis_form']: 'ref' (unchanged), 'L0' (operator form, exact uncapped w), 'H1' (c1(w) weight), 'H1E' (+ e(w)+c0(w)),
# 'H12E' (+ c2(w) cos 2psi). P['vis_table']: npz with, per order k, arrays wk (grid of w), c0e_k, c1_k, c2_k
# (built by reviews/m2_ringlr_derive.py from the Part-1 tables). P['_Th']: precomputed thermal stack (optional).
def w_exact(tr):
    """exact empirical ranks, no cap: w = -ln((N-k+1)/N), max ln N"""
    a = tr.ravel(); N = a.size; k = np.empty(N, np.float64); k[np.argsort(a, kind='stable')] = np.arange(1, N + 1)
    return (-np.log((N - k + 1) / N)).reshape(tr.shape).astype(np.float32)

def unit_fields(chans, sigma):
    """[(cos 2theta, sin 2theta, exact w)] of orientation_field and line_field (same tensors as model.py)"""
    Jxx = Jyy = Jxy = 0; Sxx = Syy = Sxy = 0
    for c in chans:
        gy = ndi.gaussian_filter(c, sigma, order=(1, 0)); gx = ndi.gaussian_filter(c, sigma, order=(0, 1))
        Jxx = Jxx + gx * gx; Jyy = Jyy + gy * gy; Jxy = Jxy + gx * gy
        hxx = ndi.gaussian_filter(c, sigma, order=(0, 2)); hyy = ndi.gaussian_filter(c, sigma, order=(2, 0))
        hxy = ndi.gaussian_filter(c, sigma, order=(1, 1))
        Sxx = Sxx + hxx * hxx + hxy * hxy; Syy = Syy + hyy * hyy + hxy * hxy; Sxy = Sxy + hxy * (hxx + hyy)
    out = []
    for a, b, c in ((Jxx, Jyy, Jxy), (Sxx, Syy, Sxy)):
        nrm = np.sqrt((a - b) ** 2 + 4 * c ** 2) + 1e-12
        out.append(((a - b) / nrm, 2 * c / nrm, w_exact(a + b)))
    return out

_TAB = {}
def _table(path):
    if path not in _TAB: z = np.load(path); _TAB[path] = {k: z[k] for k in z.files}
    return _TAB[path]

def visible_derived(rgb, cv, P):
    form = P['vis_form']; radii = P['radii']; hw = P['ring_hw']; q0, q1 = P['q_tail']
    U = unit_fields(colour_coordinates(rgb, P), P['sigma_v'])
    tab = _table(P['vis_table']) if form not in ('L0',) else None
    A1 = A2 = B1 = B2 = G = 0
    for k, (c2, s2, w) in enumerate(U):
        if form == 'L0': a = w
        else: a = np.interp(w, tab['w%d' % k], tab['c1_%d' % k]).astype(np.float32)
        A1 = A1 + a * c2; A2 = A2 + a * s2
        if form in ('H1E', 'H12E'): G = G + np.interp(w, tab['w%d' % k], tab['c0e_%d' % k]).astype(np.float32)
        if form == 'H12E':
            b = np.interp(w, tab['w%d' % k], tab['c2_%d' % k]).astype(np.float32)
            B1 = B1 + b * (c2 * c2 - s2 * s2); B2 = B2 + b * (2 * s2 * c2)          # c2(w) (cos 4theta, sin 4theta)
    FA = (cv.fft(A1), cv.fft(A2))
    FB = (cv.fft(B1), cv.fft(B2)) if form == 'H12E' else None
    FG = cv.fft(G) if form in ('H1E', 'H12E') else None
    out = []
    for r in radii:
        z = ring_alignment(cv, FA[0], FA[1], r, hw); n = cv.kc[('n', r, hw)]
        if FB is not None:
            def k4c(y, x, rr, r=r): return np.where(np.abs(rr - r) <= hw, ((x * x - y * y) ** 2 - 4 * x * x * y * y) / np.maximum(rr ** 4, 1e-9), 0.0)
            def k4s(y, x, rr, r=r): return np.where(np.abs(rr - r) <= hw, (4 * x * y * (x * x - y * y)) / np.maximum(rr ** 4, 1e-9), 0.0)
            z = z + (cv.corr(FB[0], ('r4c', r, hw), k4c) + cv.corr(FB[1], ('r4s', r, hw), k4s)) / n
        if FG is not None:
            z = z + cv.corr(FG, ('rm', r, hw), lambda y, x, rr, r=r: (np.abs(rr - r) <= hw).astype(np.float64)) / n
        out.append(tail_logp(z, q0, q1))
    return np.stack(out)

def thermal_stat(rgb, lwir, P=PARAMS):
    radii = P['radii']; H, W = rgb.shape[:2]; cv = Conv((H, W), int(2.5 * radii.max()) + 4)
    T = thermal_scalar(lwir); q0, q1 = P['q_tail']
    FT = cv.fft(T); a0, a1 = P['annulus']
    def contrast(r):
        return np.abs(cv.corr(FT, ('d', r), lambda y, x, rr: rr <= r, True) - cv.corr(FT, ('a', r), lambda y, x, rr: (rr > a0 * r) & (rr <= a1 * r), True))
    t1, t2 = orientation_field([T], P['sigma_t'], P['w_cap'])
    FA = (cv.fft(t1), cv.fft(t2)); hw0, hw1 = P['ring_hw_t']
    return np.stack([tail_logp(contrast(r), q0, q1) + tail_logp(ring_alignment(cv, FA[0], FA[1], r, max(hw0, hw1 * r)), q0, q1) for r in radii])

# ---------------------------------------------------------------- step 1: the statistics, at every position and radius
def statistics(rgb, lwir, P=PARAMS):
    """{name: field stack (radius, y, x)}. V: visible rim statistic; Th: thermal statistic (contrast + rim).
    Each is -ln of its per-radius tail, which makes radii commensurable."""
    radii = P['radii']; H, W = rgb.shape[:2]; cv = Conv((H, W), int(2.5 * radii.max()) + 4)
    if P.get('vis_form', 'ref') != 'ref':     # REVIEW: derived statistic
        V = visible_derived(rgb, cv, P)
        Th = P['_Th'] if P.get('_Th') is not None else thermal_stat(rgb, lwir, P)
        return {'V': V, 'Th': Th}
    ch = colour_coordinates(rgb, P); T = thermal_scalar(lwir); q0, q1 = P['q_tail']
    e1, e2 = orientation_field(ch, P['sigma_v'], P['w_cap']); l1, l2 = line_field(ch, P['sigma_v'], P['w_cap'])
    if P.get('orders', 'sum') == 'sum':        # the two orders vote together
        FV = (cv.fft(e1 + l1), cv.fft(e2 + l2))
        V = np.stack([tail_logp(ring_alignment(cv, FV[0], FV[1], r, P['ring_hw']), q0, q1) for r in radii])
    else:                                      # 'cov': two correlated measurements of one shift (see combine_orders)
        FE = (cv.fft(e1), cv.fft(e2)); FL = (cv.fft(l1), cv.fft(l2))
        V = np.stack([tail_logp(combine_orders(ring_alignment(cv, FE[0], FE[1], r, P['ring_hw']), ring_alignment(cv, FL[0], FL[1], r, P['ring_hw'])), q0, q1) for r in radii])
    if P.get('_Th') is not None: return {'V': V, 'Th': P['_Th']}
    FT = cv.fft(T); a0, a1 = P['annulus']
    def contrast(r):
        return np.abs(cv.corr(FT, ('d', r), lambda y, x, rr: rr <= r, True) - cv.corr(FT, ('a', r), lambda y, x, rr: (rr > a0 * r) & (rr <= a1 * r), True))
    t1, t2 = orientation_field([T], P['sigma_t'], P['w_cap'])
    FA = (cv.fft(t1), cv.fft(t2)); hw0, hw1 = P['ring_hw_t']
    Th = np.stack([tail_logp(contrast(r), q0, q1) + tail_logp(ring_alignment(cv, FA[0], FA[1], r, max(hw0, hw1 * r)), q0, q1) for r in radii])
    return {'V': V, 'Th': Th}
GROUPS = [['V'], ['Th']]     # sensors; the statistics inside a group are alternative signatures of one sensor

# ---------------------------------------------------------------- step 2: candidates
def peaks(X, radii, maxn):
    """local maxima of max_r X(.,r), strongest first, with exclusion: no peak inside the disc of a stronger one"""
    M = X.max(0); A = X.argmax(0)
    pk = np.argwhere(M == ndi.maximum_filter(M, 5)); v = M[pk[:, 0], pk[:, 1]]; o = np.argsort(-v)[:6 * maxn]
    pk = pk[o]; rs = radii[A[pk[:, 0], pk[:, 1]]]
    keep = []; ky = []; kx = []; kr = []
    for i in range(len(pk)):
        if keep:
            d2 = (pk[i, 0] - np.array(ky)) ** 2 + (pk[i, 1] - np.array(kx)) ** 2
            if (d2 < np.maximum(rs[i], np.array(kr)) ** 2).any(): continue
        keep.append(i); ky.append(pk[i, 0]); kx.append(pk[i, 1]); kr.append(rs[i])
        if len(keep) >= maxn: break
    return np.column_stack([pk[keep], rs[keep]]).astype(float)

def peak_table(fields, P=PARAMS):
    """candidates: the peaks of every statistic in every band. rows: y, x, r, statistic, band, then one reading per
    statistic: the maximum of that statistic over the radii of the band within r_band/3 of the peak (the two images
    are registered to a few pixels only); for the peak's own statistic, its own value."""
    names = list(fields); K = len(names); rows = []
    for bi, (a, b) in enumerate(P['bands']):
        h = max(1, int(round(P['radii'][(a + b) // 2] / 3)))
        M = [fields[n_][a:b].max(0) for n_ in names]; F = [ndi.maximum_filter(m_, 2 * h + 1) for m_ in M]
        for k in range(K):
            p = peaks(fields[names[k]][a:b], P['radii'][a:b], P['peak_max'])
            if len(p) == 0: continue
            yi = p[:, 0].astype(int); xi = p[:, 1].astype(int)
            R_ = np.column_stack([F[j][yi, xi] if j != k else M[k][yi, xi] for j in range(K)])
            rows.append(np.column_stack([p, np.full(len(p), k), np.full(len(p), bi), R_]))
    return np.concatenate(rows) if rows else np.zeros((0, 5 + K))

# ---------------------------------------------------------------- step 3: what a list of values certifies
def fit_law(x, P=PARAMS):
    """law of a list of n background values. Below the tail level t (top tail_frac of the list): the empirical
    survival function. Above: exponential excesses whose scale is known only through the r smallest of the m tail
    values (the largest are censored: mines are there); with the scale integrated out,
    P(X > t + e) = (m/n) (1 + e/S)^(-r), S = total time on test = r * (censored maximum-likelihood scale).
    A list that is too short or whose tail is tied (flat or saturated image) certifies nothing: None."""
    n = len(x)
    if n < 5: return None
    xs = np.sort(x)[::-1]; it = int(np.ceil(max(P['tail_min'], P['tail_frac'] * n))) - 1; it = min(max(it, 1), n - 1); t = xs[it]
    exc = np.maximum(xs[:it] - t, 0)
    if len(np.unique(np.round(xs[:it], 6))) < max(5, 0.2 * it) or xs[0] - t < 1e-6: return None
    ea = exc[::-1]; r = min(max(int(np.ceil(P['tail_keep'] * it)), 1), it)      # uncensored excesses (smallest r of m)
    S = float(ea[:r].sum() + (it - r) * ea[r - 1])                               # total time on test = r * (ML scale)
    Sb = np.minimum(np.arange(1, n + 1) / n, 1.0)
    return dict(xa=xs[::-1].copy(), ub=(-np.log(np.maximum(Sb, 1.0 / (n + 1.0))))[::-1].copy(), t=float(t),
                m=float(it), r=float(r), S=max(S, 1e-9), n=float(n))

def apply_law(law, x):
    """u = -ln P0(X >= x) under the law of fit_law; 0 below every value of the list and when there is no law"""
    if law is None: return np.zeros(len(x))
    ub = np.interp(x, law['xa'], law['ub'], left=0.0)
    ut = -np.log(law['m'] / law['n']) + law['r'] * np.log1p(np.maximum(x - law['t'], 0) / law['S'])
    u = np.where(x > law['t'], np.maximum(ut, ub), ub)
    return np.where(x < law['xa'][0], 0.0, u)

def evidences(T, K, groups, names, P=PARAMS):
    """evidence of every candidate for every sensor (group). Level 1: each statistic, read in the candidate's band,
    under the law of the peaks of that statistic and band; a group keeps the largest of its statistics. Level 2: the
    group evidence is calibrated on the candidates of the band: v = -ln(share of the band's candidates with at least
    that evidence), empirical below s_ref and a constant shift above; 0 stays 0. Returns U (candidates x groups)."""
    n = len(T); nb = len(P['bands']); gidx = [[names.index(nm) for nm in g if nm in names] for g in groups]
    U = np.zeros((n, len(groups)))
    for b in range(nb):
        inb = T[:, 4] == b; nin = int(inb.sum())
        if nin < 5: continue
        u = np.zeros((nin, K))
        for k in range(K):
            sel = inb & (T[:, 3] == k)
            u[:, k] = apply_law(fit_law(T[sel, 5 + k], P) if sel.sum() >= 5 else None, T[inb, 5 + k])
        for gi, mem in enumerate(gidx):
            sv = u[:, mem].max(1) if mem else np.zeros(nin)
            oo = np.argsort(-sv); v = np.zeros(nin); v[oo] = -np.log(np.arange(1, nin + 1) / nin)
            hi = sv >= P['s_ref']; c = max(hi.sum(), 1e-9) / nin / np.exp(-P['s_ref'])
            v[hi] = sv[hi] - np.log(max(c, 1e-6)); v[sv <= 0] = 0.0
            U[inb, gi] = np.maximum(v, 0)
    return U

# ---------------------------------------------------------------- step 4: mixture of background and mines
def _pava_increasing(v, w):
    v = list(map(float, v)); w = list(map(float, w)); idx = [[i] for i in range(len(v))]; i = 0
    while i < len(v) - 1:
        if v[i] > v[i + 1] + 1e-12:
            tot = w[i] + w[i + 1]; v[i] = (v[i] * w[i] + v[i + 1] * w[i + 1]) / max(tot, 1e-12); w[i] = tot
            idx[i] += idx[i + 1]; del v[i + 1], w[i + 1], idx[i + 1]; i = max(i - 1, 0)
        else: i += 1
    out = np.zeros(sum(len(g) for g in idx))
    for val, g in zip(v, idx): out[g] = val
    return out

def em(U, band, P=PARAMS, start=None):
    """Background: u_k = 0 with probability p0_k(band), else u_k - u_min ~ Exp(1), u_min = -ln(1 - p0_k).
    Mine: in sensor k it shows with probability q_k(band) and then u_k - u_min ~ Exp(a_k); else u_k has the
    background law. Sensors independent given the class. Number of mines in view ~ Poisson(lambda), lambda ~ Gamma.
    Maximum a posteriori by EM. q of the first sensor is common to the bands; q of the others is non-decreasing with
    the band (resolution). Returns the log-odds L of every candidate and the parameters."""
    n, K = U.shape; nb = len(P['bands'])
    a = np.full(K, 0.3); q = np.full((nb, K), 0.8); pi = np.full(nb, 0.01)
    if start is not None: a = np.full(K, start[0]); q = np.full((nb, K), start[1]); pi = np.full(nb, start[2])
    nband = np.array([(band == b).sum() for b in range(nb)]); um = np.zeros((nb, K))
    for b in range(nb):
        if nband[b]: um[b] = -np.log(np.maximum((U[band == b] > 0).mean(0), 1e-6))
    E = np.maximum(U - um[band], 0.0)
    def lr():
        qq = q[band]; shown = np.where(U > 0, qq * a * np.exp(np.clip((1 - a) * E + um[band], -60, 60)), 0.0)
        return shown, shown + (1 - qq)
    rho = np.zeros(n); lam = float(pi[band].sum())
    for it in range(int(P['max_iter'])):
        shown, tot = lr(); ll = np.log(tot).sum(1); pr = pi[band]
        new = 1 / (1 + (1 - pr) / pr * np.exp(-np.clip(ll, -60, 60))); w = new[:, None] * shown / tot
        for k in range(K):
            sh, rt = P['prior_a'][k]; qa, qb = P['prior_q'][k]
            a[k] = min(max(max(w[:, k].sum() + sh - 1, 1e-6) / max((w[:, k] * E[:, k]).sum() + rt, 1e-9), 1e-3), 1.0)
            if k > 0:
                num = np.array([w[band == b, k].sum() for b in range(nb)]); den = np.array([new[band == b].sum() for b in range(nb)])
                q[:, k] = np.clip(_pava_increasing((num + qa - 1) / (den + qa + qb - 2), den + qa + qb - 2), 0.02, 0.999)
            else: q[:, k] = np.clip((w[:, k].sum() + qa - 1) / (new.sum() + qa + qb - 2), 0.02, 0.999)
        Rb = np.array([new[band == b].sum() for b in range(nb)]); R = Rb.sum()
        lam = max(R + P['mines_shape'] - 1, 1e-3) / (1 + P['mines_rate'])
        pi = np.clip(lam * (Rb + P['band_smooth']) / (R + nb * P['band_smooth']) / np.maximum(nband, 1), 1e-6, 0.3)
        d = np.abs(new - rho).max(); rho = new
        if d < P['tol'] and it > 5: break
    shown, tot = lr(); ll = np.log(tot).sum(1); pr = pi[band]
    # the objective the iteration climbs: log-likelihood of the candidates relative to 'all background' + log priors
    J = float(np.logaddexp(np.log(1 - pr), np.log(pr) + ll).sum())
    for k in range(K):
        sh, rt = P['prior_a'][k]; qa, qb = P['prior_q'][k]; qs = q[:, k] if k > 0 else q[:1, k]
        J += (sh - 1) * np.log(a[k]) - rt * a[k] + float(((qa - 1) * np.log(qs) + (qb - 1) * np.log(1 - qs)).sum())
    J += (P['mines_shape'] - 1) * np.log(max(lam, 1e-9)) - P['mines_rate'] * lam
    J += P['band_smooth'] * float(np.log(np.maximum(pi * np.maximum(nband, 1) / max(lam, 1e-9), 1e-12)).sum())
    return ll + np.log(pr / (1 - pr)), dict(a=a.copy(), q=q.copy(), pi=pi.copy(), lam=float(lam), iters=it + 1, J=J)

def mixture(U, band, P=PARAMS):
    """EM from two starts (mines far from background and rare; mines close to background and very rare); the fit
    with the larger objective (log-likelihood + log priors) is kept."""
    L1, p1 = em(U, band, P); L2, p2 = em(U, band, P, (0.9, 0.5, 1e-3))
    if p2['J'] > p1['J'] + 1e-6: p2['mode'] = 2; return L2, p2
    p1['mode'] = 1; return L1, p1

# ---------------------------------------------------------------- step 5: objects
def objects(c, lo, link, tie):
    """candidates in decreasing order of log-odds (equal log-odds: smaller `tie` first, i.e. the peak of the visible
    statistic, which is the better localised); a candidate whose disc overlaps the extent of an object belongs to
    it (two mines do not overlap); the extent grows through members centred inside the founder's disc whose log-odds
    reach `link`. Returns rows y, x, log-odds, extent and the founder (candidate index) of each object."""
    o = np.lexsort((np.arange(len(lo)), tie, -lo)); n = len(o)
    oy = np.zeros(n); ox = np.zeros(n); oR = np.zeros(n); orf = np.zeros(n); ol = np.zeros(n); fo = np.zeros(n, int); m = 0
    for i in o:
        y, x, r = c[i, :3]
        if m:
            d = np.hypot(oy[:m] - y, ox[:m] - x); hit = np.nonzero(d < oR[:m] + r)[0]
            if len(hit):
                k = hit[np.argmin(d[hit])]
                if lo[i] >= link and d[k] < orf[k]: oR[k] = max(oR[k], d[k] + r)
                continue
        oy[m] = y; ox[m] = x; oR[m] = r; orf[m] = r; ol[m] = lo[i]; fo[m] = i; m += 1
    return np.column_stack([oy[:m], ox[:m], ol[:m], oR[:m]]), fo[:m]

# ---------------------------------------------------------------- step 6: the spacing law
def _spacing_unit(pts, lp):
    """d0 = median nearest-neighbour distance of the anchors; None when the law does not apply (fewer than
    min_anchors, or nearest-neighbour distances as irregular as those of random points: cv >= cv_max)"""
    if len(pts) < lp['min_anchors']: return None
    d = np.hypot(pts[:, 0][:, None] - pts[:, 0][None], pts[:, 1][:, None] - pts[:, 1][None]); np.fill_diagonal(d, np.inf)
    nn = d.min(1); d0 = float(np.median(nn))
    if d0 <= 0 or nn.std() / max(nn.mean(), 1e-9) >= lp['cv_max']: return None
    return d0

def _spacing_evidence(y, x, A, d0, shape, lp, sensor):
    """ln [density of rho under 'mine' / density under 'background'], rho = distance to the nearest anchor other
    than itself / d0. Mine: (1 - eta) LogNormal(m, sigma) + eta * background, with (m, sigma, eta) of an answered
    mine if the sensors answered the object, of a missed mine otherwise. Background: the law of rho for a point
    uniform over the frame (histogram over a grid of the frame, for this set of anchors)."""
    H, W = shape; P_ = np.column_stack([y[A], x[A]]); n = len(y); g = lp['grid']
    gy, gx = np.mgrid[g // 2:H:g, g // 2:W:g]; gy = gy.ravel(); gx = gx.ravel()
    dg = np.hypot(gy[:, None] - P_[:, 0][None], gx[:, None] - P_[:, 1][None])
    o = np.argsort(dg, 1)[:, :2]; d1 = np.take_along_axis(dg, o[:, :1], 1)[:, 0]; d2 = np.take_along_axis(dg, o[:, 1:2], 1)[:, 0]; first = o[:, 0]
    do = np.hypot(y[:, None] - P_[:, 0][None], x[:, None] - P_[:, 1][None])
    edges = np.arange(0, max(dg.max() / d0, 4.0) + 2 * lp['bin'], lp['bin'])
    def bg_density(dist):
        h, _ = np.histogram(dist / d0, bins=edges); h = np.convolve(h.astype(float), [0.25, 0.5, 0.25], mode='same')
        return (h + 0.5) / (h.sum() + 0.5 * len(h)) / lp['bin']
    def ln_lr(rho, fb, law):
        b = fb[np.clip((rho / lp['bin']).astype(int), 0, len(fb) - 1)]; r_ = np.maximum(rho, 1e-6)
        f = np.exp(-0.5 * ((np.log(r_) - law['m']) / law['sigma']) ** 2) / (r_ * law['sigma'] * np.sqrt(2 * np.pi))
        return np.log(((1 - law['eta']) * f + law['eta'] * b) / b)
    out = np.zeros(n); amap = {a: j for j, a in enumerate(A)}; non = np.array([i not in amap for i in range(n)])
    f_all = bg_density(d1)
    for law, sel in ((lp['miss'], non & ~sensor), (lp['ans'], non & sensor)):   # the law follows what the SENSORS said
        if sel.any(): out[sel] = ln_lr(do[sel].min(1) / d0, f_all, law)
    for i, j in amap.items():           # an anchor: nearest OTHER anchor, and the background law without itself
        dd = do[i].copy(); dd[j] = np.inf
        out[i] = ln_lr(np.array([dd.min() / d0]), bg_density(np.where(first == j, d2, d1)), lp['ans'] if sensor[i] else lp['miss'])[0]
    return out

def spacing(y, x, L, shape, lp):
    """adds the spacing evidence to the sensor log-odds L. Anchors: objects with log-odds >= 0. d0 comes from the
    objects the SENSORS answer and is not re-estimated; objects admitted by the pattern become anchors (positions
    only) until nothing changes."""
    A = np.nonzero(L >= 0)[0]; d0 = _spacing_unit(np.column_stack([y[A], x[A]]), lp)
    if d0 is None: return L.copy(), None
    sensor = L >= 0; Ln = L.copy()
    for it in range(lp['max_iter']):
        Ln = L + _spacing_evidence(y, x, A, d0, shape, lp, sensor); A2 = np.nonzero(Ln >= 0)[0]
        if len(A2) < 2 or set(A2) == set(A): break
        A = A2
    return Ln, d0

# ---------------------------------------------------------------- the operator
def _own_strength(T, K, P):
    s = np.zeros(len(T))
    for k in range(K):
        for b in range(len(P['bands'])):
            sel = (T[:, 3] == k) & (T[:, 4] == b)
            if sel.sum() >= 5: s[sel] = apply_law(fit_law(T[sel, 5 + k], P), T[sel, 5 + k])
    return s

def detect(rgb, lwir, P=PARAMS, return_all=False):
    """rows y, x, score (posterior log-odds of 'mine'), one per object, best first"""
    fields = statistics(rgb, lwir, P); names = list(fields); K = len(names)
    T = peak_table(fields, P)
    if len(T) == 0: return np.zeros((0, 3))
    T = T[np.lexsort((-T[:, 2], -_own_strength(T, K, P)))]         # a fixed order: strongest in its own list first
    U = evidences(T, K, GROUPS, names, P); band = T[:, 4].astype(int)
    Lc, par = mixture(U, band, P)
    ob, founder = objects(T[:, :3], Lc, P['link'], T[:, 3])
    L, d0 = spacing(ob[:, 0], ob[:, 1], ob[:, 2], rgb.shape[:2], P['layout'])
    o = np.argsort(-L); out = np.column_stack([ob[o, 0], ob[o, 1], L[o]])
    if return_all: return out, dict(T=T, U=U, Lc=Lc, par=par, ob=ob[o], founder=founder[o], L_sensor=ob[o, 2], d0=d0)
    return out
