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
    ph = two_phases(rgb, P) if (P.get('eta_two') and P.get('_two_ok', True)) else None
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

def exact_surprise(e):
    """w = -ln((N - k + 1)/N), k the ascending rank of e among the N pixels of the frame (no cap)"""
    a = e.ravel(); N = a.size; k = np.empty(N, np.float64); k[np.argsort(a, kind='stable')] = np.arange(1, N + 1)
    return (-np.log((N - k + 1) / N)).reshape(e.shape)

def vote_weight(tr, P, order):
    """weight of a pixel's vote from the surprise w of its energy. 'cap': min(w, w_cap) (rounds 1-2). 'R': the first
    harmonic c1(w) of the likelihood ratio of a contaminated rim (model R), one table per order, w by exact ranks."""
    if P.get('weights', 'cap') == 'R' and order is not None:
        c1 = P['c1'] if not (P.get('c1_lo') and P.get('_tod')) else P['c1_lo'][P['_tod']]   # c1_lo: tables estimated without the frame's session (test only)
        return np.interp(exact_surprise(tr), P['c1_w'], c1[order]).astype(np.float32)
    return np.minimum(-np.log(1 - rank01(tr) + 1e-6), P['w_cap'])

def orientation_field(chans, sigma, w_cap, P=None, order=None):
    """(w cos 2theta, w sin 2theta): theta = orientation of the gradient (principal axis of the structure tensor
    summed over channels); w = -ln P(gradient energy >= observed) under the frame's own law (Exp(1) on background)"""
    Jxx = Jyy = Jxy = 0
    for c in chans:
        gy = ndi.gaussian_filter(c, sigma, order=(1, 0)); gx = ndi.gaussian_filter(c, sigma, order=(0, 1))
        Jxx = Jxx + gx * gx; Jyy = Jyy + gy * gy; Jxy = Jxy + gx * gy
    tr = Jxx + Jyy; nrm = np.sqrt((Jxx - Jyy) ** 2 + 4 * Jxy ** 2) + 1e-12
    w = np.minimum(-np.log(1 - rank01(tr) + 1e-6), w_cap) if P is None else vote_weight(tr, P, order)
    return ((Jxx - Jyy) / nrm * w).astype(np.float32), (2 * Jxy / nrm * w).astype(np.float32)

def line_field(chans, sigma, w_cap, P=None, order=None):
    """second-order companion of orientation_field for thin lines (rims, grooves, small dots): theta = principal axis
    of the squared Hessian summed over channels (the direction across the line); w = surprise of its trace."""
    Sxx = Syy = Sxy = 0
    for c in chans:
        hxx = ndi.gaussian_filter(c, sigma, order=(0, 2)); hyy = ndi.gaussian_filter(c, sigma, order=(2, 0))
        hxy = ndi.gaussian_filter(c, sigma, order=(1, 1))
        Sxx = Sxx + hxx * hxx + hxy * hxy; Syy = Syy + hyy * hyy + hxy * hxy; Sxy = Sxy + hxy * (hxx + hyy)
    tr = Sxx + Syy; nrm = np.sqrt((Sxx - Syy) ** 2 + 4 * Sxy ** 2) + 1e-12
    w = np.minimum(-np.log(1 - rank01(tr) + 1e-6), w_cap) if P is None else vote_weight(tr, P, order)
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


# ---------------------------------------------------------------- step 1: the statistics, at every position and radius
def statistics(rgb, lwir, P=PARAMS):
    """{name: field stack (radius, y, x)}. V: visible rim statistic; Th: thermal statistic (contrast + rim).
    Each is -ln of its per-radius tail, which makes radii commensurable."""
    radii = P['radii']; H, W = rgb.shape[:2]; cv = Conv((H, W), int(2.5 * radii.max()) + 4)
    ch = colour_coordinates(rgb, P); T = thermal_scalar(lwir); q0, q1 = P['q_tail']
    e1, e2 = orientation_field(ch, P['sigma_v'], P['w_cap'], P, 0); l1, l2 = line_field(ch, P['sigma_v'], P['w_cap'], P, 1)
    if P.get('orders', 'sum') == 'sum':        # the two orders vote together
        FV = (cv.fft(e1 + l1), cv.fft(e2 + l2))
        V = np.stack([tail_logp(ring_alignment(cv, FV[0], FV[1], r, P['ring_hw']), q0, q1) for r in radii])
    else:                                      # 'cov': two correlated measurements of one shift (see combine_orders)
        FE = (cv.fft(e1), cv.fft(e2)); FL = (cv.fft(l1), cv.fft(l2))
        V = np.stack([tail_logp(combine_orders(ring_alignment(cv, FE[0], FE[1], r, P['ring_hw']), ring_alignment(cv, FL[0], FL[1], r, P['ring_hw'])), q0, q1) for r in radii])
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
            if M[k].max() <= 0: continue                      # a statistic that says nothing in this band has no peaks
            p = peaks(fields[names[k]][a:b], P['radii'][a:b], P['peak_max'])
            if len(p) == 0: continue
            yi = p[:, 0].astype(int); xi = p[:, 1].astype(int)
            R_ = np.column_stack([F[j][yi, xi] if j != k else M[k][yi, xi] for j in range(K)])
            rows.append(np.column_stack([p, np.full(len(p), k), np.full(len(p), bi), R_]))
    return np.concatenate(rows) if rows else np.zeros((0, 5 + K))


# ======================================================================= round 3: inference from the candidate table
PARAMS.update(dict(
    sensors=[[['V']], [['Th']]],   # sensors -> exclusive states -> alternative statistics (the state keeps the largest)
    q_mono=(False, True),          # per state: q non-decreasing with the band
    tail_shape=None,               # {statistic: per band} power of the excess that is exponential (None or missing: 1)
    censor='fixed',                # 'fit': the censored count of a list is what a first fit says may be mines
    unit_c=None,                   # candidates per mine: weight of every prior against the composite likelihood (None: round 2)
    object_level='max',            # 'max' (round 2) or 'level3'
    link_s=3.0,                    # geometry grouping: a member with own evidence >= 3 nats inside the founder extends it
    place='founder',               # 'visible': an object sits at its best visible member
    obj_prior_a=(2.0, 20.0), obj_prior_q=(5.0, 2.0), obj_mines=(6.16, 0.534), obj_nlaw=None, obj_pool=True, obj_group='own', obj_deconv=False, obj_stat='L',
    spacing_mode='r2', use_active=False, scale=None, state_clamp=None,
    register=None,                 # dict(smax=10, min_answers=3): thermal fields shifted by the frame's offset
    two_gate=None,                 # 'morning': eta_two is used only when the metadata say morning
    weights='cap',                 # 'R': model R weights below
    c1_w=np.arange(0, 12.5, 0.5),
    c1=((0.704, 0.848, 1.137, 1.350, 1.509, 1.664, 1.784, 1.904, 2.062, 2.251, 2.384, 2.543, 2.661, 2.801, 2.920) + (2.920,) * 10,
        (0.611, 0.746, 0.929, 1.056, 1.182, 1.275, 1.334, 1.397, 1.445, 1.496, 1.555, 1.617, 1.622, 1.626, 1.638, 1.669, 1.702, 1.738, 1.777, 1.789) + (1.789,) * 5),
    layout3=dict(min_anchors=4, link=3.0, level=0.05, cv_max=0.5, grid=4, bin=0.1, max_iter=6, foreign=0.0,
                 ans=dict(m=0.0, s=0.12, m2=0.0, s2=0.4, w=(0.1, 0.1, 0.1)), miss=dict(m=-0.15, s=0.27, m2=-0.15, s2=0.6, w=(0.05, 0.05, 0.05))),
))

# ---------------------------------------------------------------- step 3: what a list of values certifies
def fit_law(x, P=PARAMS, k=1.0, ncens=None):
    """law of a list of n background values. Below the tail level t (top tail_frac of the list): the empirical
    survival function. Above: the excesses raised to the power k are exponential with a scale known only through
    the r smallest of the m tail values (the largest are censored: mines are there); with the scale integrated out,
    P(X > t + e) = (m/n) (1 + e^k/S)^(-r), S = total time on test. ncens: number of largest values censored (default:
    the share 1 - tail_keep). A list that is too short or whose tail is tied certifies nothing: None."""
    n = len(x)
    if n < 5: return None
    xs = np.sort(x)[::-1]; it = int(np.ceil(max(P['tail_min'], P['tail_frac'] * n))) - 1; it = min(max(it, 1), n - 1); t = xs[it]
    exc = np.maximum(xs[:it] - t, 0)
    if len(np.unique(np.round(xs[:it], 6))) < max(5, 0.2 * it) or xs[0] - t < 1e-6: return None
    ea = exc[::-1] ** k
    r = int(np.ceil(P['tail_keep'] * it)) if ncens is None else it - int(ncens)
    r = min(max(r, min(it, 10)), it)
    S = float(ea[:r].sum() + (it - r) * ea[r - 1])
    Sb = np.minimum(np.arange(1, n + 1) / n, 1.0)
    return dict(xa=xs[::-1].copy(), ub=(-np.log(np.maximum(Sb, 1.0 / (n + 1.0))))[::-1].copy(), t=float(t),
                m=float(it), r=float(r), S=max(S, 1e-9), n=float(n), k=float(k))

def apply_law(law, x):
    """u = -ln P0(X >= x): the larger of the empirical and the predictive value above the tail level; 0 below every
    value of the list and when there is no law"""
    if law is None: return np.zeros(len(x))
    ub = np.interp(x, law['xa'], law['ub'], left=0.0)
    ut = -np.log(law['m'] / law['n']) + law['r'] * np.log1p(np.maximum(x - law['t'], 0) ** law['k'] / law['S'])
    u = np.where(x > law['t'], np.maximum(ut, ub), ub)
    return np.where(x < law['xa'][0], 0.0, u)

def fit_law_w(x, w, P=PARAMS):
    """as fit_law for values with weights w in [0, 1] (the probability that each value is background): weighted
    empirical survival below the tail level; above, exponential excesses whose scale is known through the weighted
    tail values (weight r, total weighted excess S), integrated out. No censoring: the weights do that."""
    n = len(x); o = np.argsort(-x); xs = x[o]; ws = w[o]; cw = np.cumsum(ws); W = cw[-1]
    if n < 5 or W < 5: return None
    it = int(np.searchsorted(cw, max(min(P['tail_min'], 0.5 * W), P['tail_frac'] * W))); it = min(max(it, 1), n - 1); t = xs[it]
    exc = np.maximum(xs[:it] - t, 0); r = float(ws[:it].sum()); S = float((ws[:it] * exc).sum())
    if r < 3 or S <= 1e-9: return None
    Sb = np.minimum(np.maximum(cw, 1e-9) / W, 1.0)
    return dict(xa=xs[::-1].copy(), ub=(-np.log(np.maximum(Sb, 1.0 / (W + 1.0))))[::-1].copy(), t=float(t), m=float(cw[it - 1]) if it > 0 else 1.0, r=r, S=S, n=float(W), k=1.0)

def states_of(P, names):
    """flatten sensors -> states: list of (sensor index, [statistic indices])"""
    out = []
    for si, sens in enumerate(P['sensors']):
        for st in sens: out.append((si, [names.index(nm) for nm in st if nm in names]))
    return out

def evidences(T, names, P=PARAMS, cens=None):
    """evidence of every candidate for every state. Level 1: each statistic, read in the candidate's band, under the
    law of the peaks of that statistic and band; a state keeps the largest of its statistics. Level 2: the state's
    evidence is calibrated on the candidates of the band: v = -ln(share of the band's candidates with at least that
    evidence), empirical below s_ref and a constant shift above; 0 stays 0.
    Returns U (candidates x states) and the level-1 evidence of every candidate in its own list."""
    K = len(names); n = len(T); nb = len(P['bands']); states = states_of(P, names)
    U = np.zeros((n, len(states))); own = np.zeros(n); ks = P.get('tail_shape')
    for b in range(nb):
        inb = T[:, 4] == b; nin = int(inb.sum())
        if nin < 5: continue
        u = np.zeros((nin, K))
        for k in range(K):
            sel = inb & (T[:, 3] == k)
            law = fit_law(T[sel, 5 + k], P, 1.0 if not ks else ks.get(names[k], (1.0,) * nb)[b], None if cens is None else cens.get((k, b))) if sel.sum() >= 5 else None
            u[:, k] = apply_law(law, T[inb, 5 + k])
        own[inb] = u[np.arange(nin), T[inb, 3].astype(int)]
        for gi, (si, mem) in enumerate(states):
            sv = u[:, mem].max(1) if mem else np.zeros(nin)
            oo = np.argsort(-sv); v = np.zeros(nin); v[oo] = -np.log(np.arange(1, nin + 1) / nin)
            hi = sv >= P['s_ref']; c = max(hi.sum(), 1e-9) / nin / np.exp(-P['s_ref'])
            v[hi] = sv[hi] - np.log(max(c, 1e-6)); v[sv <= 0] = 0.0
            U[inb, gi] = np.maximum(v, 0)
    return U, own

# ---------------------------------------------------------------- step 4: mixture of background and mines (candidates)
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

def em(U, band, sens, P=PARAMS, start=None, piw=None, act=None):
    """Background: per state, v = 0 with probability p0(band), else v - u_min ~ Exp(1), u_min = -ln(1 - p0).
    Mine: each sensor is in one of its states j with probability q_j(band) (then v_j - u_min ~ Exp(a_j)) or silent
    (probability 1 - sum_j q_j: background law). Likelihood ratio of a sensor: (1 - sum q_j) + sum_j q_j a_j
    exp((1 - a_j)(v_j - u_min) + u_min) 1{v_j > 0}. Sensors independent given the class.
    Number of mines in view ~ Poisson(mu), mu ~ Gamma; a mine gives c candidates (unit_c), so R candidate-posteriors
    carry the information of R/c mines against every prior. Maximum a posteriori by EM."""
    n, G = U.shape; nb = len(P['bands']); sens = np.asarray(sens); nS = sens.max() + 1; c = P.get('unit_c')
    qm = tuple(P['q_mono']) + (True,) * G
    a = np.full(G, 0.3); q = np.full((nb, G), 0.8); pi = np.full(nb, 0.01)
    if start is not None: a = np.full(G, start[0]); q = np.full((nb, G), start[1]); pi = np.full(nb, start[2])
    for s in range(nS):
        g = np.nonzero(sens == s)[0]
        if len(g) > 1: q[:, g] = q[:, g] / len(g)
    nband = np.array([(band == b).sum() for b in range(nb)]); um = np.zeros((nb, G))
    for b in range(nb):
        if nband[b]: um[b] = -np.log(np.maximum((U[band == b] > 0).mean(0), 1e-6))
    E = np.maximum(U - um[band], 0.0); cc = 1.0 if c is None else float(c)
    # a state is active for a candidate if its statistic can speak there: by default, if any candidate of the band has
    # positive evidence in it (a band without a list law, a flat image); `act` may restrict it further. Where a state
    # is inactive its likelihood ratio is 1 and it takes no part in the estimates.
    actb = np.array([[(U[band == b, g] > 0).any() if nband[b] else False for g in range(G)] for b in range(nb)]) if P.get('use_active', True) else np.ones((nb, G), bool)
    A_ = actb[band] if act is None else (actb[band] & act)
    ms, mr = P['mines_shape'], P['mines_rate']
    def lr():
        qq = np.where(A_, q[band], 0.0); shown = np.where(U > 0, qq * a * np.exp(np.clip((1 - a) * E + um[band], -60, 60)), 0.0)
        tot = np.zeros((n, nS)); sil = np.ones((n, nS))
        for g in range(G): tot[:, sens[g]] += shown[:, g]; sil[:, sens[g]] -= qq[:, g]
        tot = tot + np.maximum(sil, 1e-9)
        for s_, how in (P.get('state_clamp') or {}).items():     # a sensor allowed only to raise, or only to lower
            if int(s_) >= nS: continue
            tot[:, int(s_)] = np.maximum(tot[:, int(s_)], 1.0) if how == 'raise' else np.minimum(tot[:, int(s_)], 1.0)
        return shown, tot
    rho = np.zeros(n); lam = float(pi[band].sum())
    prior_of = (lambda: pi[band]) if piw is None else (lambda: np.clip(lam * piw, 1e-6, 0.3))
    for it in range(int(P['max_iter'])):
        shown, tot = lr(); ll = np.log(tot).sum(1); pr = prior_of()
        new = 1 / (1 + (1 - pr) / pr * np.exp(-np.clip(ll, -60, 60))); w = new[:, None] * shown / tot[:, sens]
        Rb = np.array([new[band == b].sum() for b in range(nb)]); R = Rb.sum()
        for g in range(G):
            sh, rt = P['prior_a'][g]; qa, qb = P['prior_q'][g]
            a[g] = min(max(max(w[:, g].sum() + cc * (sh - 1), 1e-6) / max((w[:, g] * E[:, g]).sum() + cc * rt, 1e-9), 1e-3), 1.0)
            Rg = np.array([new[(band == b) & A_[:, g]].sum() for b in range(nb)]); ab = np.nonzero(actb[:, g])[0]
            if len(ab) == 0: continue
            if qm[g]:
                num = np.array([w[band == b, g].sum() for b in range(nb)])
                q[ab, g] = np.clip(_pava_increasing((num[ab] + cc * (qa - 1)) / (Rg[ab] + cc * (qa + qb - 2)), Rg[ab] + cc * (qa + qb - 2)), 0.02, 0.999)
            else: q[:, g] = np.clip((w[:, g].sum() + cc * (qa - 1)) / (Rg.sum() + cc * (qa + qb - 2)), 0.02, 0.999)
        for s in range(nS):                      # exclusive states of one sensor: their q sum to at most 0.999
            g = np.nonzero(sens == s)[0]
            if len(g) > 1:
                tot_q = q[:, g].sum(1, keepdims=True); q[:, g] = q[:, g] * np.minimum(1.0, 0.999 / np.maximum(tot_q, 1e-9))
        if c is None: lam = max(R + ms - 1, 1e-3) / (1 + mr)                 # round-2 form (rate already divided by c)
        else: lam = max(R + cc * (ms - 1), 1e-3) / (1 + mr)                  # mines ~ Gamma(ms, mr); lam counts candidates
        sm = P['band_smooth'] * cc
        pi = np.clip(lam * (Rb + sm) / (R + nb * sm) / np.maximum(nband, 1), 1e-6, 0.3)
        d = np.abs(new - rho).max(); rho = new
        if d < P['tol'] and it > 5: break
    shown, tot = lr(); ll = np.log(tot).sum(1); pr = prior_of()
    J = float(np.logaddexp(np.log(1 - pr), np.log(pr) + ll).sum()) / cc
    for g in range(G):
        sh, rt = P['prior_a'][g]; qa, qb = P['prior_q'][g]; qs = q[:, g] if qm[g] else q[:1, g]
        J += (sh - 1) * np.log(a[g]) - rt * a[g] + float(((qa - 1) * np.log(qs) + (qb - 1) * np.log(np.maximum(1 - qs, 1e-9))).sum())
    mu = lam / cc if c is not None else lam
    J += (ms - 1) * np.log(max(mu, 1e-9)) - mr * mu
    J += P['band_smooth'] * float(np.log(np.maximum(pi * np.maximum(nband, 1) / max(lam, 1e-9), 1e-12)).sum())
    J0 = 0.0
    return ll + np.log(pr / (1 - pr)), dict(a=a.copy(), q=q.copy(), pi=pi.copy(), lam=float(lam), iters=it + 1, J=J, um=um, ll=ll,
                                            ll_gain=float(np.logaddexp(np.log(1 - pr), np.log(pr) + ll).sum()))

def mixture(U, band, sens, P=PARAMS, piw=None, act=None):
    """EM from two starts; the fit with the larger objective (log-likelihood + log priors) is kept."""
    L1, p1 = em(U, band, sens, P, None, piw, act); L2, p2 = em(U, band, sens, P, (0.9, 0.5, 1e-3), piw, act)
    if p2['J'] > p1['J'] + 1e-6: p2['mode'] = 2; return L2, p2
    p1['mode'] = 1; return L1, p1

# ---------------------------------------------------------------- step 5: objects
def objects(c, lo, link, tie):
    """round 2: candidates in decreasing order of log-odds (equal: smaller `tie` first); a candidate whose disc
    overlaps the extent of an object belongs to it; the extent grows through members centred inside the founder's
    disc whose log-odds reach `link`. Returns rows y, x, log-odds, extent; founder and owner indices."""
    o = np.lexsort((np.arange(len(lo)), tie, -lo)); n = len(o)
    oy = np.zeros(n); ox = np.zeros(n); oR = np.zeros(n); orf = np.zeros(n); ol = np.zeros(n); fo = np.zeros(n, int); owner = np.zeros(n, int); m = 0
    for i in o:
        y, x, r = c[i, :3]
        if m:
            d = np.hypot(oy[:m] - y, ox[:m] - x); hit = np.nonzero(d < oR[:m] + r)[0]
            if len(hit):
                k = hit[np.argmin(d[hit])]; owner[i] = k
                if lo[i] >= link and d[k] < orf[k]: oR[k] = max(oR[k], d[k] + r)
                continue
        oy[m] = y; ox[m] = x; oR[m] = r; orf[m] = r; ol[m] = lo[i]; fo[m] = i; owner[i] = m; m += 1
    return np.column_stack([oy[:m], ox[:m], ol[:m], oR[:m]]), fo[:m], owner

def object_level(T, own, Lc, P=PARAMS, cens=None, wbg=None, npass=0, ll=None, khat=None):
    """round 3. Objects by geometry alone: candidates in decreasing order of their own level-1 evidence, grouped by
    overlap as above with the own evidence in place of the log-odds. The statistic of an object is the largest
    candidate log-odds among its members; it is expressed under the law of the frame's objects of the same band
    (band of the founder), z = -ln P0(M >= m) by the list law of step 3 (level 3). The objects are then a mixture:
    background z ~ Exp(1); a mine shows with probability q (z ~ Exp(a), a < 1) or is silent (background law); the
    number n of candidates of an object has one law per band on background (the frame's own) and one on mines
    (obj_nlaw); mines in view ~ Poisson(mu), mu ~ Gamma. Returns per object: founder, decider, n, band, z, L."""
    if P.get('obj_group', 'own') == 'own': ob, founder, owner = objects(T[:, :3], own, P['link_s'], T[:, 3])
    else: ob, founder, owner = objects(T[:, :3], Lc, P['link'], T[:, 3])          # round-2 grouping, by the candidates' log-odds
    m = len(founder); nb = len(P['bands'])
    M = np.full(m, -np.inf); dec = founder.copy(); cnt = np.bincount(owner, minlength=m)
    stat = Lc if (ll is None or P.get('obj_stat', 'L') == 'L') else ll     # 'lr': the evidence alone; the prior enters below
    order = np.lexsort((np.arange(len(Lc)), T[:, 3], -stat))
    for i in order[::-1]: M[owner[i]] = stat[i]; dec[owner[i]] = i        # the last write is the largest
    bo = T[founder, 4].astype(int); z = np.zeros(m)
    if P.get('obj_pool', True):               # one list for the frame: the band shares are already in the log-odds
        if m >= 5 and wbg is None: z = apply_law(fit_law(M, P, 1.0, None if cens is None else cens.get(('obj', -1))), M)
        elif m >= 5: z = apply_law(fit_law_w(M, wbg, P), M)
        bt = bo.copy(); nbt = nb
        if P.get('obj_stat', 'L') == 'L': bo = np.zeros(m, int); nb = 1  # the band shares are already in the log-odds
        else: bo = T[dec, 4].astype(int); bt = bo                        # evidence pooled, prior by band of the deciding candidate
    else:
        bt = bo; nbt = nb
        for b in range(nb):
            s = bo == b
            if s.sum() >= 5 and wbg is None: z[s] = apply_law(fit_law(M[s], P, 1.0, None if cens is None else cens.get(('obj', b))), M[s])
            elif s.sum() >= 5: z[s] = apply_law(fit_law_w(M[s], wbg[s], P), M[s])
    # number of candidates: classes 1, 2, 3, 4, 5-6, 7-9, 10+
    ncls = np.searchsorted(np.array([1.5, 2.5, 3.5, 4.5, 6.5, 9.5]), cnt); lrn = np.zeros(m)
    if P.get('obj_nlaw') is not None:
        for b in range(nbt):
            s = bt == b
            if s.sum() < 5: continue
            pb = (np.bincount(ncls[s], minlength=7) + 0.5) / (s.sum() + 3.5); lrn[s] = np.log(np.asarray(P['obj_nlaw'][b])[ncls[s]] / pb[ncls[s]])
    # mixture on objects
    sh, rt = P['obj_prior_a']; qa, qb = P['obj_prior_q']; ms, mr = P['obj_mines']; a = 0.3; q = 0.8
    nbo = np.array([(bo == b).sum() for b in range(nb)]); pi = np.full(nb, 10.0 / max(m, 1)); rho = np.zeros(m); opw = None
    if khat is not None and P.get('scale') and P['scale'].get('g') is not None:
        # size law at object level: the prior of an object is proportional to g(k - k_hat) / (number of objects with radius index k)
        g = np.asarray(P['scale']['g']); J0 = (len(g) - 1) // 2; ko = radius_index(T[dec, 2]); nk = np.bincount(ko, minlength=14).astype(float)
        opw = g[np.clip(ko - khat, -J0, J0) + J0] / nk[ko]; opw = opw / opw.sum()
    prior_o = (lambda: pi[bo]) if opw is None else (lambda: np.clip(mu * opw, 1e-6, 0.5)); mu = 10.0
    for it in range(200):
        shown = q * a * np.exp(np.clip((1 - a) * z, -60, 60)); tot = shown + (1 - q); pr = prior_o()
        new = 1 / (1 + (1 - pr) / pr * np.exp(-np.clip(np.log(tot) + lrn, -60, 60))); w = new * shown / tot
        a = min(max((w.sum() + sh - 1) / max((w * z).sum() + rt, 1e-9), 1e-3), 1.0)
        q = min(max((w.sum() + qa - 1) / (new.sum() + qa + qb - 2), 0.02), 0.999)
        Rb = np.array([new[bo == b].sum() for b in range(nb)]); R = Rb.sum(); mu = max(R + ms - 1, 1e-3) / (1 + mr)
        pi = np.clip(mu * (Rb + P['band_smooth']) / (R + nb * P['band_smooth']) / np.maximum(nbo, 1), 1e-6, 0.5)
        d = np.abs(new - rho).max(); rho = new
        if d < P['tol'] and it > 5: break
    shown = q * a * np.exp(np.clip((1 - a) * z, -60, 60)); pr = prior_o()
    L = np.log(shown + (1 - q)) + lrn + np.log(pr / (1 - pr))
    if P.get('obj_deconv') and npass < int(P['obj_deconv']):
        # the list law above is that of all objects, mines included; one more pass with every object weighted by the
        # probability that it is background gives the law of the background objects
        return object_level(T, own, Lc, P, cens, 1 - 1 / (1 + np.exp(-np.clip(L, -50, 50))), npass + 1, ll, khat)
    return dict(founder=founder, decider=dec, n=cnt, band=bt, z=z, L=L, M=M, R=ob[:, 3], owner=owner, par=dict(a=a, q=q, mu=float(mu), pi=pi.copy(), iters=it + 1,
                gain=float(np.logaddexp(np.log(1 - pr), np.log(pr) + np.log(shown + (1 - q)) + lrn).sum()), top=float(np.sort(L)[-3:].sum())))

# ---------------------------------------------------------------- step 6: the spacing law
def _spacing_unit(pts, lp):
    if len(pts) < lp['min_anchors']: return None
    d = np.hypot(pts[:, 0][:, None] - pts[:, 0][None], pts[:, 1][:, None] - pts[:, 1][None]); np.fill_diagonal(d, np.inf)
    nn = d.min(1); d0 = float(np.median(nn))
    if d0 <= 0 or nn.std() / max(nn.mean(), 1e-9) >= lp['cv_max']: return None
    return d0

def _spacing_evidence(y, x, A, d0, shape, lp, sensor):
    """round 2: ln [density of rho under 'mine' / under 'background'], rho = distance to the nearest anchor other than
    itself / d0; mine: (1 - eta) LogNormal(m, sigma) + eta * background, by sensor status; background: rho of a point
    uniform over the frame."""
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
    for law, sel in ((lp['miss'], non & ~sensor), (lp['ans'], non & sensor)):
        if sel.any(): out[sel] = ln_lr(do[sel].min(1) / d0, f_all, law)
    for i, j in amap.items():
        dd = do[i].copy(); dd[j] = np.inf
        out[i] = ln_lr(np.array([dd.min() / d0]), bg_density(np.where(first == j, d2, d1)), lp['ans'] if sensor[i] else lp['miss'])[0]
    return out

def spacing(y, x, L, shape, lp):
    """round 2: anchors = objects with log-odds >= 0; law applied with >= 4 anchors of cv < cv_max; growth."""
    A = np.nonzero(L >= 0)[0]; d0 = _spacing_unit(np.column_stack([y[A], x[A]]), lp)
    if d0 is None: return L.copy(), None
    sensor = L >= 0; Ln = L.copy()
    for it in range(lp['max_iter']):
        Ln = L + _spacing_evidence(y, x, A, d0, shape, lp, sensor); A2 = np.nonzero(Ln >= 0)[0]
        if len(A2) < 2 or set(A2) == set(A): break
        A = A2
    return Ln, d0

_NULL = {}
def null_cv(n, h, shape, level=0.05, draws=400):
    """the `level` quantile of the coefficient of variation of nearest-neighbour distances of n points thrown
    uniformly in the frame that may not lie closer than h to each other (simulation with a fixed seed)"""
    H, W = shape; h = float(int(round(min(h, 0.5 * np.sqrt(H * W / max(n, 1)))))); key = (int(n), int(h), H, W, level)
    if key in _NULL: return _NULL[key]
    rng = np.random.default_rng(1000 * int(n) + int(round(h))); Q = np.zeros((draws, n, 2))
    for j in range(n):
        todo = np.arange(draws)
        for _ in range(300):
            c = rng.random((len(todo), 2)) * [H, W]
            ok = np.ones(len(todo), bool) if j == 0 else np.hypot(Q[todo, :j, 0] - c[:, None, 0], Q[todo, :j, 1] - c[:, None, 1]).min(1) >= h
            Q[todo[ok], j] = c[ok]; todo = todo[~ok]
            if len(todo) == 0: break
    d = np.hypot(Q[:, :, None, 0] - Q[:, None, :, 0], Q[:, :, None, 1] - Q[:, None, :, 1]); i = np.arange(n); d[:, i, i] = np.inf
    nn = d.min(2); _NULL[key] = float(np.quantile(nn.std(1) / nn.mean(1), level)); return _NULL[key]

_NULLN = {}
def null_lncv(n, h, shape, draws=400):
    """mean and standard deviation of ln(coefficient of variation of nearest-neighbour distances) for n points thrown
    uniformly in the frame, no two closer than h (the simulation of null_cv, same seed)"""
    H, W = shape; h = float(int(round(min(h, 0.5 * np.sqrt(H * W / max(n, 1)))))); key = (int(n), int(h), H, W)     # h in whole pixels: the result depends on the key only
    if key in _NULLN: return _NULLN[key]
    rng = np.random.default_rng(1000 * int(n) + int(round(h))); Q = np.zeros((draws, n, 2))
    for j in range(n):
        todo = np.arange(draws)
        for _ in range(300):
            c = rng.random((len(todo), 2)) * [H, W]
            ok = np.ones(len(todo), bool) if j == 0 else np.hypot(Q[todo, :j, 0] - c[:, None, 0], Q[todo, :j, 1] - c[:, None, 1]).min(1) >= h
            Q[todo[ok], j] = c[ok]; todo = todo[~ok]
            if len(todo) == 0: break
    d = np.hypot(Q[:, :, None, 0] - Q[:, None, :, 0], Q[:, :, None, 1] - Q[:, None, :, 1]); i = np.arange(n); d[:, i, i] = np.inf
    nn = d.min(2); lc = np.log(np.maximum(nn.std(1) / nn.mean(1), 1e-3)); _NULLN[key] = (float(lc.mean()), float(lc.std())); return _NULLN[key]

def pattern_probability(n, cv, h, shape, pat):
    """P(the anchors were laid in a regular pattern | cv of the nearest-neighbour distances of the n anchors of the main
    group). Two hypotheses: pattern (ln cv ~ Normal(m1, s1), pat['m'], pat['s'] by size class n < pat['split'] / n >=
    pat['split'], estimated on the dev frames) and random non-overlapping points (ln cv ~ Normal(m0, s0), by simulation
    for this n). The likelihood ratio is kept within [1/cap, cap]: a simulation of 400 draws certifies no more."""
    m0, s0 = null_lncv(n, h, shape); k = 0 if n < pat['split'] else 1; m1, s1 = pat['m'][k], pat['s'][k]; lc = np.log(max(cv, 1e-3))
    lr = (s0 / s1) * np.exp(-0.5 * ((lc - m1) / s1) ** 2 + 0.5 * ((lc - m0) / s0) ** 2); lr = min(max(lr, 1.0 / pat['cap']), pat['cap']); pr = pat['prior']
    return float(pr * lr / (pr * lr + 1 - pr))

def _groups(pts, link):
    """connected components of the points under 'closer than link'; returns the label of each point"""
    n = len(pts); d = np.hypot(pts[:, 0][:, None] - pts[:, 0][None], pts[:, 1][:, None] - pts[:, 1][None]) < link
    lab = -np.ones(n, int); k = 0
    for s in range(n):
        if lab[s] >= 0: continue
        st = [s]; lab[s] = k
        while st:
            u = st.pop()
            for v in np.nonzero(d[u] & (lab < 0))[0]: lab[v] = k; st.append(v)
        k += 1
    return lab

def _nn(pts):
    d = np.hypot(pts[:, 0][:, None] - pts[:, 0][None], pts[:, 1][:, None] - pts[:, 1][None]); np.fill_diagonal(d, np.inf); return d.min(1)

def _main_group(pts, lp):
    """the anchors that hang together: the largest group of anchors linked at lp['link'] spacings (spacing = median
    nearest-neighbour distance of all anchors); None if it has fewer than min_anchors members or is not the unique largest"""
    if len(pts) < lp['min_anchors']: return None
    lab = _groups(pts, lp['link'] * float(np.median(_nn(pts)))); cnt = np.bincount(lab); k = int(np.argmax(cnt))
    if cnt[k] < lp['min_anchors'] or (cnt == cnt[k]).sum() > 1: return None
    return lab == k

def _lognorm(rho, m, s):
    r_ = np.maximum(rho, 1e-6); return np.exp(-0.5 * ((np.log(r_) - m) / s) ** 2) / (r_ * s * np.sqrt(2 * np.pi))

def _spacing_evidence3(y, x, A, d0, shape, lp, sensor):
    """ln [density of rho under 'mine' / under 'background'] given the border class of the object.
    rho = distance to the nearest anchor other than itself / d0; border class by (distance to the frame border)/d0
    in [0, 0.5), [0.5, 1), [1, inf). Mine: (1 - w) LogNormal(m, s) + w LogNormal(m2, s2), w by border class (a mine
    near the border may have its nearest neighbour out of view), parameters by sensor status. Background: rho of a
    point uniform over the frame within the same border class (grid of the frame, for this set of anchors)."""
    H, W = shape; P_ = np.column_stack([y[A], x[A]]); n = len(y); g = lp['grid']
    gy, gx = np.mgrid[g // 2:H:g, g // 2:W:g]; gy = gy.ravel(); gx = gx.ravel()
    dg = np.hypot(gy[:, None] - P_[:, 0][None], gx[:, None] - P_[:, 1][None])
    o = np.argsort(dg, 1)[:, :2]; d1 = np.take_along_axis(dg, o[:, :1], 1)[:, 0]; d2 = np.take_along_axis(dg, o[:, 1:2], 1)[:, 0]; first = o[:, 0]
    do = np.hypot(y[:, None] - P_[:, 0][None], x[:, None] - P_[:, 1][None])
    edges = np.arange(0, max(dg.max() / d0, 4.0) + 2 * lp['bin'], lp['bin'])
    bcls = lambda yy, xx: np.searchsorted(np.array([0.5, 1.0]), np.minimum(np.minimum(yy, H - 1 - yy), np.minimum(xx, W - 1 - xx)) / d0, side='right')
    gb = bcls(gy, gx); ob = bcls(y, x)
    def bg_density(dist, cls):
        sel = gb == cls
        if sel.sum() < 50: sel = np.ones(len(gb), bool)
        h, _ = np.histogram(dist[sel] / d0, bins=edges); h = np.convolve(h.astype(float), [0.25, 0.5, 0.25], mode='same')
        return (h + 0.5) / (h.sum() + 0.5 * len(h)) / lp['bin']
    def ln_lr(rho, fb, law, cls):
        b = fb[np.clip((rho / lp['bin']).astype(int), 0, len(fb) - 1)]; w = law['w'][cls]
        f = (1 - w) * _lognorm(rho, law['m'], law['s']) + w * _lognorm(rho, law['m2'], law['s2'])
        return np.maximum(np.log(np.maximum(f, 1e-300) / b), -30.0)
    out = np.zeros(n); amap = {a: j for j, a in enumerate(A)}; non = np.array([i not in amap for i in range(n)])
    fbs = [bg_density(d1, c) for c in range(3)]
    for law, st in ((lp['miss'], ~sensor), (lp['ans'], sensor)):
        for c in range(3):
            sel = non & st & (ob == c)
            if sel.any(): out[sel] = ln_lr(do[sel].min(1) / d0, fbs[c], law, c)
    for i, j in amap.items():
        dd = do[i].copy(); dd[j] = np.inf; c = int(ob[i])
        out[i] = ln_lr(np.array([dd.min() / d0]), bg_density(np.where(first == j, d2, d1), c), lp['ans'] if sensor[i] else lp['miss'], c)[0]
    return out

def spacing3(y, x, L, r, shape, lp):
    """round 3. Anchors: the objects the sensors answer (L >= 0) that hang together (main group). The law is applied
    only if the nearest-neighbour distances of the main group are more regular than those of as many non-overlapping
    random points (test at level lp['level']). An object far from the group is compared with a foreign body (same
    evidence as a mine, anywhere in the frame; lp['foreign'] foreign bodies per mine): L - ln(1 + foreign e^L).
    Objects admitted become anchors (positions only) until nothing changes."""
    info = dict(applied=False); A0 = np.nonzero(L >= 0)[0]
    if len(A0) < lp['min_anchors']: info['why'] = 'few'; return L.copy(), info
    pts = np.column_stack([y[A0], x[A0]]); mg = _main_group(pts, lp)
    if mg is None: info['why'] = 'group'; return L.copy(), info
    A = A0[mg]; nn = _nn(pts[mg]); d0 = float(np.median(nn)); cv = float(nn.std() / max(nn.mean(), 1e-9))
    info.update(n_anchors=len(A0), n_main=int(mg.sum()), d0=d0, cv=cv)
    P1 = 1.0
    if lp.get('gate') == 'bayes':     # the law holds with the posterior probability that the anchors are a pattern
        P1 = pattern_probability(int(mg.sum()), cv, 2.0 * float(np.median(r[A])), shape, lp['pat']); info['p_pattern'] = P1
    elif lp.get('level') is not None:
        q = null_cv(int(mg.sum()), 2.0 * float(np.median(r[A])), shape, lp['level']); info['cv_null'] = q
        if cv >= q: info['why'] = 'irregular'; return L.copy(), info
    elif cv >= lp['cv_max']: info['why'] = 'irregular'; return L.copy(), info
    sensor = L >= 0; cap = np.log1p(lp.get('foreign', 0.0) * np.exp(np.clip(L, -50, 50))); Ln = L.copy()
    for it in range(lp['max_iter']):
        ev = _spacing_evidence3(y, x, A, d0, shape, lp, sensor)
        if P1 < 1.0: ev = np.log(P1 * np.exp(np.clip(ev, -50, 50)) + 1 - P1)
        Ln = L + ev - cap; A2 = np.nonzero(Ln >= 0)[0]
        if len(A2) >= 2:                              # only objects that hang with the group can be anchors
            lab = _groups(np.column_stack([y[A2], x[A2]]), lp['link'] * d0); cnt = np.bincount(lab); A2 = A2[lab == int(np.argmax(cnt))]
        if len(A2) < 2 or set(A2) == set(A): break
        A = A2
    info.update(applied=True, iters=it + 1, n_final=int((Ln >= 0).sum())); return Ln, info

# ---------------------------------------------------------------- the operator
def _own_strength(T, names, P):
    s = np.zeros(len(T)); ks = P.get('tail_shape'); nb = len(P['bands'])
    for k in range(len(names)):
        for b in range(nb):
            sel = (T[:, 3] == k) & (T[:, 4] == b)
            if sel.sum() >= 5: s[sel] = apply_law(fit_law(T[sel, 5 + k], P, 1.0 if not ks else ks.get(names[k], (1.0,) * nb)[b]), T[sel, 5 + k])
    return s

def _translate(F, t, ms):
    """out(x) = F(x + t) with edge padding"""
    if tuple(t) == (0, 0): return F
    H, W = F.shape[1:]; src = np.pad(F, ((0, 0), (ms, ms), (ms, ms)), mode='edge')
    return src[:, ms + t[0]:ms + t[0] + H, ms + t[1]:ms + t[1] + W].copy()

def registration(fields, P):
    """the offset of the thermal image, one vector per frame. Pass 1: the objects that the visible image alone answers
    (the inference of steps 3-7 on the visible statistic only, posterior >= 1/2). The shift t (integer, |t| <= smax)
    is the one that maximises the sum over those objects of the thermal statistic (maximum over the radii of the
    object's band) read at object + t; ties go to the smallest |t|; fewer than min_answers objects: no shift."""
    rg = P['register']; smax = int(rg['smax']); V = fields['V']; F = fields['Th']
    Pv = dict(P, sensors=[[['V']]], prior_a=(P['prior_a'][0],), prior_q=(P['prior_q'][0],), q_mono=(False,), object_level='max', spacing_mode='none', scale=None, place='founder', register=None)
    Tv = peak_table({'V': V}, Pv); out, info = infer(Tv, ['V'], V.shape[1:], Pv, True); sel = out[:, 2] >= 0
    if sel.sum() < rg['min_answers']: return (0, 0)
    pts = np.round(out[sel, :2]).astype(int); bands = info['T'][info['decider'], 4].astype(int)[sel]; H, W = F.shape[1:]
    Mb = [np.pad(F[a:b].max(0), smax, mode='constant', constant_values=0) for a, b in P['bands']]; E = np.zeros((2 * smax + 1, 2 * smax + 1))
    for (cy, cx), b in zip(pts, bands):
        cy = min(max(cy, 0), H - 1); cx = min(max(cx, 0), W - 1); E += Mb[b][cy:cy + 2 * smax + 1, cx:cx + 2 * smax + 1]
    S = np.arange(-smax, smax + 1); dy, dx = np.meshgrid(S, S, indexing='ij'); d = np.hypot(dy, dx); E = np.where(d <= smax, E, -np.inf)
    o = np.lexsort((d.ravel(), -E.ravel()))[0]; ia, ib = np.unravel_index(o, E.shape); return (int(S[ia]), int(S[ib]))

def candidates(rgb, lwir, P=PARAMS, meta=None):
    """the candidate table of a frame (steps 1-2) and the names of its statistics. With two_gate = 'morning' the
    two-illuminant colours are tried only in frames whose metadata say morning (low sun, long shadows)."""
    if P.get('eta_two') and P.get('two_gate') == 'morning': P = dict(P, _two_ok=(meta or {}).get('time_of_day') == 'morning')
    if P.get('c1_lo'): P = dict(P, _tod=(meta or {}).get('time_of_day'))
    fields = statistics(rgb, lwir, P)
    if P.get('register'):
        t = registration(fields, P)
        for nm in fields:
            if nm != 'V': fields[nm] = _translate(fields[nm], t, int(P['register']['smax']))
    return peak_table(fields, P), list(fields)

def radius_index(r): return np.rint(np.log(np.asarray(r, float) / 2.0) / np.log(1.25)).astype(int)

def scale_pass(T, names, U, Lc, band, sens, P, aux, own=None, ll=None):
    """second pass at the frame's own scale. k_hat = radius index of the upper quartile of the radii of the objects the
    sensors answer in the first pass (the AT bodies are the largest objects and share one size). Then (i) size law:
    the prior of candidate i is proportional to g(k_i - k_hat) / n(k_i) in place of the free band shares; (ii) dome:
    the concentricity read at k_hat is one more sensor for the candidates of AT size (|k_i - k_hat| <= 1), with its
    law from the frame's own maxima of that field at that radius. Returns U, sens, piw, act, k_hat (or None)."""
    sp = P['scale']
    if P['object_level'] == 'max': ob, dec, owner = objects(T[:, :3], Lc, P['link'], T[:, 3]); ans = ob[:, 2] >= 0
    else: O1 = object_level(T, own, Lc, dict(P, scale=None), None, None, 0, ll); dec = O1['decider']; ans = O1['L'] >= 0
    if ans.sum() < sp.get('min_answers', 1): return U, sens, None, None, None
    k = radius_index(T[:, 2]); kh = int(np.rint(np.quantile(k[dec[ans]].astype(float), 0.75))); piw = None; act = None
    if sp.get('g') is not None:
        g = np.asarray(sp['g']); J0 = (len(g) - 1) // 2; nk = np.bincount(k, minlength=14).astype(float)
        piw = g[np.clip(k - kh, -J0, J0) + J0] / nk[k]; piw = piw / piw.sum()
    if sp.get('dome') and aux is not None and aux.get('dome_lists') is not None:
        K = len(names); kd = int(np.clip(kh, 0, 12)); x = T[:, 5 + K + kd]; law = fit_law(np.asarray(aux['dome_lists'][kd], float), P)
        a_ = np.abs(k - kh) <= 1; u = np.where(a_, apply_law(law, x), 0.0); v = np.zeros(len(T))
        for b in range(len(P['bands'])):                       # level 2 among the candidates of AT size of the band
            m = a_ & (band == b); nin = int(m.sum())
            if nin < 5: continue
            sv = u[m]; oo = np.argsort(-sv); vv = np.zeros(nin); vv[oo] = -np.log(np.arange(1, nin + 1) / nin)
            hi = sv >= P['s_ref']; c = max(hi.sum(), 1e-9) / nin / np.exp(-P['s_ref']); vv[hi] = sv[hi] - np.log(max(c, 1e-6)); vv[sv <= 0] = 0.0; v[m] = np.maximum(vv, 0)
        U = np.column_stack([U, v]); sens = list(sens) + [max(sens) + 1]; act = np.ones(U.shape, bool); act[:, -1] = a_
    return U, sens, piw, act, kh

def infer(T, names, shape, P=PARAMS, return_all=False, aux=None):
    """steps 3-8 from the candidate table: rows y, x, score (posterior log-odds), one per object, best first"""
    if len(T) == 0: return (np.zeros((0, 3)), {}) if return_all else np.zeros((0, 3))
    K = len(names); T = T[np.lexsort((-T[:, 2], -_own_strength(T, names, P)))]
    band = T[:, 4].astype(int); sens = [si for si, _ in states_of(P, names)]
    U, own = evidences(T, names, P); cens = None; khat = None
    if P.get('scale'):
        G0 = U.shape[1]; P0 = dict(P, prior_a=P['prior_a'][:G0], prior_q=P['prior_q'][:G0])
        Lc, par = mixture(U, band, sens, P0); U, sens, piw, act, khat = scale_pass(T, names, U, Lc, band, sens, P, aux, own, par['ll'])
        if khat is not None and U.shape[1] > G0: Lc, par = mixture(U, band, sens, P, None, act)
    else: Lc, par = mixture(U, band, sens, P)
    if P['censor'] == 'fit':                  # censor in each list as many of the largest values as may be mines
        rho = 1 / (1 + np.exp(-np.clip(Lc, -50, 50))); cens = {}
        for k in range(K):
            for b in range(len(P['bands'])):
                nh = float(rho[(T[:, 3] == k) & (band == b)].sum()); cens[(k, b)] = int(np.ceil(nh + 2 * np.sqrt(nh) + 1))
        U, own = evidences(T, names, P, cens); Lc, par = mixture(U, band, sens, P)
    if P['object_level'] == 'max':
        ob, decider, owner = objects(T[:, :3], Lc, P['link'], T[:, 3]); Lo = ob[:, 2]; O = dict(R=ob[:, 3], band=band[decider])
    else:
        O = object_level(T, own, Lc, P, None, None, 0, par['ll'], khat)
        if P['censor'] == 'fit':
            rho_o = 1 / (1 + np.exp(-np.clip(O['L'], -50, 50)))
            co = {('obj', b): int(np.ceil(rho_o[O['band'] == b].sum() + 2 * np.sqrt(rho_o[O['band'] == b].sum()) + 1)) for b in range(len(P['bands']))}
            co[('obj', -1)] = int(np.ceil(rho_o.sum() + 2 * np.sqrt(rho_o.sum()) + 1))
            O = object_level(T, own, Lc, P, co, None, 0, par['ll'], khat)
        Lo = O['L']; decider = O['decider']; owner = O['owner']
    pos = decider.copy()
    if P['place'] in ('visible', 'vlink'):    # an object sits at its best member that is a peak of the visible statistic
        best = np.full(len(decider), -np.inf)   # ('vlink': only members that are themselves linked, log-odds >= link)
        for i in np.nonzero((T[:, 3] == 0) & ((Lc >= P['link']) if P['place'] == 'vlink' else True))[0]:
            if Lc[i] > best[owner[i]]: best[owner[i]] = Lc[i]; pos[owner[i]] = i
    y = T[pos, 0]; x = T[pos, 1]; r = T[decider, 2]
    if P['spacing_mode'] == 'r2': L, sp = spacing(y, x, Lo, shape, P['layout']); sp = dict(applied=sp is not None, d0=sp)
    elif P['spacing_mode'] == 'none': L, sp = Lo.copy(), dict(applied=False)
    else: L, sp = spacing3(y, x, Lo, r, shape, P['layout3'])
    o = np.argsort(-L); out = np.column_stack([y[o], x[o], L[o]])
    if not return_all: return out
    info = dict(T=T, U=U, own=own, Lc=Lc, par=par, khat=khat, owner=owner, decider=decider[o], pos=pos[o], L_sensor=Lo[o], r=r[o], spacing=sp, order=o,
                obj={k: (v[o] if isinstance(v, np.ndarray) and len(v) == len(o) else v) for k, v in O.items() if k != 'owner'})
    return out, info

def detect(rgb, lwir, P=PARAMS, return_all=False):
    T, names = candidates(rgb, lwir, P)
    return infer(T, names, rgb.shape[:2], P, return_all)
