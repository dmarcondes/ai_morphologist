"""Mine detector for paired visible / thermal drone frames: the lab's round-3 model and operator steps, as corrected
by the writer (writer/REPORT.tex describes every step; writer/CHANGES.md lists the changes).

Steps:
  1. statistics: visible rim statistic V and thermal statistic Th (two-sided disc contrast + rim) at every pixel and
     13 radii, each expressed as -ln(tail probability) under the law of its own field in the frame;
  2. candidates: peaks of V and Th in four bands of radii; the thermal statistic is first shifted by one offset
     vector estimated in the frame;
  3. evidences: each reading as -ln(tail probability) under the law of the frame's own peaks (censored
     power-exponential tail), then calibrated on the candidates of the band;
  4. candidate mixture of background and mines (EM, priors estimated on the January frames): candidate log-odds;
  5. objects: overlapping candidates are one object; its statistic (largest candidate log-odds) is expressed under
     the law of the frame's objects and a second mixture gives the object's posterior, with the number of mines
     integrated out;
  6. spacing law: with the probability that the answered objects form a regular pattern, the distance to the
     nearest of them, in units of their spacing, is one more evidence;
  7. answer: every object, score = posterior log-odds, threshold 0.

Writer's changes with respect to the lab's file (each has a switch in PARAMS that restores the lab's behaviour):
  mu_integrated=True    object posterior with the number of mines integrated out (lab: False, plug-in at the mode);
  unit_c=2.83           value of its definition on this operator (lab: 3.48);
  tail_shape['Th']      (1.11, 1.08, 1.02, 1.09), the lab's estimator on this operator's statistics (lab: 1.11, 1.07, 1.02, 1.08).
Built by the writer, measured and NOT used (switches off; kept so that the measurements of CHANGES.md can be re-run):
  ring_border='arc'     rings cut by the frame as a sum over the arc inside / sqrt(n n_in) (the operator uses 'reflect');
  border_law=True       with 'arc', the law of a cut ring read in border zones.

Kinds of constants (the report tabulates them): G geometry or resolution; C convention; E estimated from the
January frames as a parameter of the model.
"""
import numpy as np
import scipy.fft as sfft
from scipy import ndimage as ndi

PARAMS = dict(
    # ---- measurement (G, C)
    radii=np.round(2.0 * 1.25 ** np.arange(13), 2),  # ring radii 2..29 px
    bands=[(0, 3), (3, 6), (6, 9), (9, 13)],         # bands of radii: 2-3.1, 3.9-6.1, 7.6-11.9, 14.9-29 px
    sigma_v=1.0, sigma_t=2.0,   # px, derivative scales (visible resolution; native thermal sample spacing)
    w_cap=5.0,                  # nats, cap of the surprise of a pixel's energy (Winsorisation)
    ring_hw=0.75, ring_hw_t=(1.0, 0.15),   # ring half-widths: visible; thermal max(1, 0.15 r)
    annulus=(1.3, 2.0),         # surround of the thermal contrast, in units of r
    q_tail=(0.90, 0.99),        # quantiles of the per-radius transform that makes radii commensurable
    peak_max=400,               # peaks kept per band and statistic
    register=dict(smax=10, min_answers=3),   # search range of the thermal offset (px); objects needed to estimate it
    # ---- law of a list of values (C; shapes E)
    tail_frac=0.30, tail_min=40, tail_keep=0.70,
    tail_shape=dict(V=(1.01, 1.03, 1.04, 1.10), Th=(1.11, 1.08, 1.02, 1.09)),   # per band: power of the excess that is exponential
    s_ref=2.0,
    # ---- candidate mixture (E unless said)
    sensors=(('V',), ('Th',)),
    prior_a=((8.1777, 88.9865), (1.8438, 9.2413)),   # Gamma(shape, rate) of a across frames: visible, thermal
    prior_q=((3.896, 1.3011), (2.7186, 2.3053)),   # Beta of q across frames
    q_by_band=(False, True),                 # thermal q non-decreasing with the band; visible q common (C)
    unit_c=2.83,                             # candidates per mine: every prior weighs as c candidates
    mines=(1.0, 0.0867),                     # Gamma(shape, rate) of the expected number of mines in view: exponential, mean 11.5
    band_smooth=0.25, max_iter=300, tol=1e-4,   # (C)
    link=-2.0,                               # log-odds above which a concentric candidate extends an object (C)
    # ---- object mixture (E)
    obj_prior_a=(10.3199, 140.6603), obj_prior_q=(3.6241, 1.2105),
    # ---- spacing law (E: the law of the regularity statistic on a pattern, and the two laws of the distance; C: the rest)
    spacing=dict(min_anchors=4, link=3.0, grid=4, bin=0.1, max_iter=6,
                 pattern=dict(m=(-2.4629, -1.7067), s=(1.1638, 0.5992), split=6, prior=0.5, cap=400.0),   # ln cv on a pattern: fewer than 6 anchors / at least 6
                 ans=dict(m=0.0075, s=0.0722, m2=-0.0128, s2=0.3327, w=(0.5195, 0.5326, 0.4434)),     # objects the sensors answer
                 miss=dict(m=-0.1164, s=0.2769, m2=-1.5989, s2=0.2769, w=(0.0011, 0.0005, 0.0071))),  # objects they do not
    ring_border='reflect',      # rings cut by the frame: 'reflect' is the lab's form, used by the operator. 'arc' (sum over the arc inside / sqrt(n n_in)) was built by the writer, measured and not kept (CHANGES.md)
    border_law=False, border_cut=2.0 / 3.0, border_min=3000,   # only with 'arc': law of a cut ring read in border zones; built, measured, not kept
    mu_integrated=True, mu_grid=400,   # object posterior with the number of mines integrated out (writer; quadrature points: C)
    threshold=0.0,              # posterior log-odds 0: P(mine | evidence) >= 1/2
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
    def fft(self, im, mode='reflect'):
        return sfft.rfft2(np.pad(np.asarray(im, np.float32), self.pad, mode=mode), s=self.fs)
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

def rank01(a):
    h, e = np.histogram(a, bins=4096); cdf = np.concatenate([[0], np.cumsum(h)]) / a.size
    return np.interp(a, e, cdf).astype(np.float32)

def orientation_field(chans, sigma, w_cap):
    """(w cos 2theta, w sin 2theta): theta = orientation of the gradient (principal axis of the structure tensor
    summed over channels); w = min(-ln P(energy >= observed), w_cap) under the frame's own law of the energy"""
    Jxx = Jyy = Jxy = 0
    for c in chans:
        gy = ndi.gaussian_filter(c, sigma, order=(1, 0)); gx = ndi.gaussian_filter(c, sigma, order=(0, 1))
        Jxx = Jxx + gx * gx; Jyy = Jyy + gy * gy; Jxy = Jxy + gx * gy
    tr = Jxx + Jyy; nrm = np.sqrt((Jxx - Jyy) ** 2 + 4 * Jxy ** 2) + 1e-12
    w = np.minimum(-np.log(1 - rank01(tr) + 1e-6), w_cap)
    return ((Jxx - Jyy) / nrm * w).astype(np.float32), (2 * Jxy / nrm * w).astype(np.float32)

def line_field(chans, sigma, w_cap):
    """second-order companion for thin lines: theta = principal axis of the squared Hessian summed over channels
    (the direction across the line); w = capped surprise of its trace"""
    Sxx = Syy = Sxy = 0
    for c in chans:
        hxx = ndi.gaussian_filter(c, sigma, order=(0, 2)); hyy = ndi.gaussian_filter(c, sigma, order=(2, 0))
        hxy = ndi.gaussian_filter(c, sigma, order=(1, 1))
        Sxx = Sxx + hxx * hxx + hxy * hxy; Syy = Syy + hyy * hyy + hxy * hxy; Sxy = Sxy + hxy * (hxx + hyy)
    tr = Sxx + Syy; nrm = np.sqrt((Sxx - Syy) ** 2 + 4 * Sxy ** 2) + 1e-12
    w = np.minimum(-np.log(1 - rank01(tr) + 1e-6), w_cap)
    return ((Sxx - Syy) / nrm * w).astype(np.float32), (2 * Sxy / nrm * w).astype(np.float32)

def ring_alignment(cv, F1, F2, r, hw, arc=False):
    """A(x,r) = mean over the ring | |y-x| - r | <= hw of  w(y) cos 2(theta(y) - phi),  phi = polar angle of y-x"""
    def k1(y, x, rr): return np.where(np.abs(rr - r) <= hw, (x * x - y * y) / np.maximum(rr * rr, 1e-9), 0.0)
    def k2(y, x, rr): return np.where(np.abs(rr - r) <= hw, (2 * x * y) / np.maximum(rr * rr, 1e-9), 0.0)
    if ('n', r, hw) not in cv.kc: cv.kc[('n', r, hw)] = float((np.abs(cv.rr - r) <= hw).sum())
    n = cv.kc[('n', r, hw)]; S = cv.corr(F1, ('rc', r, hw), k1) + cv.corr(F2, ('rs', r, hw), k2)
    if not arc: return S / n, None              # the lab's form: F1, F2 are transforms of the reflected components
    # writer: F1, F2 are transforms of the field padded with zeros, so S is the sum over the part of the ring inside the
    # frame; n_in(x) = number of ring pixels inside the frame. S / sqrt(n n_in) has the variance of a full ring under
    # the background model at every x, and equals the lab's S / n wherever the ring is inside the frame.
    # Also returned: the share n_in / n of the ring inside the frame (1 in the interior).
    if ('one', cv.H, cv.W) not in cv.kc: cv.kc[('one', cv.H, cv.W)] = cv.fft(np.ones((cv.H, cv.W), np.float32), 'constant')
    n_in = np.maximum(cv.corr(cv.kc[('one', cv.H, cv.W)], ('ri', r, hw), lambda y, x, rr: np.abs(rr - r) <= hw), 1.0)
    return S / np.sqrt(n * n_in), n_in / n

def tail_logp(z, q0, q1, nb=4096, sel=None):
    """-ln P(Z >= z) under the law of the field itself: empirical up to the quantile q0, exponential beyond with the
    rate given by the quantiles q0, q1. A per-radius increasing transform that makes radii commensurable.
    sel (writer): the law is read on the pixels of sel only (all of them when fewer than 30000, else every third)."""
    a = z.ravel()[::3] if sel is None else (z[sel] if int(sel.sum()) < 30000 else z[sel][::3])
    lo, hi = np.percentile(a, [0.01, 99.99]); hi = max(hi, lo + 1e-6)
    h, e = np.histogram(a, bins=nb, range=(lo, hi)); cdf = np.concatenate([[0], np.cumsum(h)]) / len(a)
    z0 = np.interp(q0, cdf, e); z1 = np.interp(q1, cdf, e); beta = max((z1 - z0) / np.log((1 - q0) / (1 - q1)), 1e-9)
    F = np.interp(z, e, cdf)
    return np.where(z > z0, -np.log(1 - q0) + (z - z0) / beta, -np.log(np.maximum(1 - F, 1 - q0))).astype(np.float32)

def ring_logp(A, f, P):
    """the per-radius transform of a ring alignment. Where rings are cut by the frame the law of A is not that of the
    interior (fewer terms, and derivatives that see the extension of the image), so it is read by zone: the interior
    (the whole ring inside), and one or two border zones by the share f of the ring inside (split at border_cut; one
    zone when either would hold fewer than border_min pixels). f None: the lab's form, one law for the frame."""
    q0, q1 = P['q_tail']
    if f is None or not P.get('border_law', False): return tail_logp(A, q0, q1)
    inner = f >= 0.999; out = tail_logp(A, q0, q1, sel=inner); za = (~inner) & (f < P['border_cut']); zb = (~inner) & ~za
    zones = [za, zb] if min(int(za.sum()), int(zb.sum())) >= P['border_min'] else [~inner]
    for zn in zones:
        if int(zn.sum()) >= 200: out[zn] = tail_logp(A, q0, q1, sel=zn)[zn]
    return out

# ---------------------------------------------------------------- step 1: the statistics, at every position and radius
def statistics(rgb, lwir, P=PARAMS):
    """{'V': visible rim statistic, 'Th': thermal statistic (contrast + rim)}, stacks (radius, y, x)"""
    radii = P['radii']; H, W = rgb.shape[:2]; cv = Conv((H, W), int(2.5 * radii.max()) + 4)
    Y = whiten(rgb); ch = [Y[..., c] for c in range(3)]; T = thermal_scalar(lwir); q0, q1 = P['q_tail']
    e1, e2 = orientation_field(ch, P['sigma_v'], P['w_cap']); l1, l2 = line_field(ch, P['sigma_v'], P['w_cap'])
    arc = P.get('ring_border', 'reflect') == 'arc'; pm = 'constant' if arc else 'reflect'
    FV = (cv.fft(e1 + l1, pm), cv.fft(e2 + l2, pm))
    V = np.stack([ring_logp(*ring_alignment(cv, FV[0], FV[1], r, P['ring_hw'], arc), P) for r in radii])
    FT = cv.fft(T); a0, a1 = P['annulus']
    def contrast(r):
        return np.abs(cv.corr(FT, ('d', r), lambda y, x, rr: rr <= r, True) - cv.corr(FT, ('a', r), lambda y, x, rr: (rr > a0 * r) & (rr <= a1 * r), True))
    t1, t2 = orientation_field([T], P['sigma_t'], P['w_cap'])
    FA = (cv.fft(t1, pm), cv.fft(t2, pm)); hw0, hw1 = P['ring_hw_t']
    Th = np.stack([tail_logp(contrast(r), q0, q1) + ring_logp(*ring_alignment(cv, FA[0], FA[1], r, max(hw0, hw1 * r), arc), P) for r in radii])
    return {'V': V, 'Th': Th}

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
    statistic: the maximum of that statistic over the radii of the band within r_band/3 of the peak; for the peak's
    own statistic, its own value."""
    names = list(fields); K = len(names); rows = []
    for bi, (a, b) in enumerate(P['bands']):
        h = max(1, int(round(P['radii'][(a + b) // 2] / 3)))
        M = [fields[n_][a:b].max(0) for n_ in names]; F = [ndi.maximum_filter(m_, 2 * h + 1) for m_ in M]
        for k in range(K):
            if M[k].max() <= 0: continue
            p = peaks(fields[names[k]][a:b], P['radii'][a:b], P['peak_max'])
            if len(p) == 0: continue
            yi = p[:, 0].astype(int); xi = p[:, 1].astype(int)
            R_ = np.column_stack([F[j][yi, xi] if j != k else M[k][yi, xi] for j in range(K)])
            rows.append(np.column_stack([p, np.full(len(p), k), np.full(len(p), bi), R_]))
    return np.concatenate(rows) if rows else np.zeros((0, 5 + K))

def _translate(F, t, ms):
    """out(x) = F(x + t) with edge padding"""
    if tuple(t) == (0, 0): return F
    H, W = F.shape[1:]; src = np.pad(F, ((0, 0), (ms, ms), (ms, ms)), mode='edge')
    return src[:, ms + t[0]:ms + t[0] + H, ms + t[1]:ms + t[1] + W].copy()

def registration(fields, P=PARAMS):
    """the offset of the thermal image, one vector per frame. Pass 1: the objects that the visible image alone answers
    (steps 3-5 on the visible statistic only; candidate log-odds >= 0). The shift t (integer, |t| <= smax) is the one
    that maximises the sum over those objects of the thermal statistic (maximum over the radii of the object's band)
    read at object + t; ties go to the smallest |t|; fewer than min_answers objects: no shift."""
    rg = P['register']; smax = int(rg['smax']); V = fields['V']; F = fields['Th']
    Tv = peak_table({'V': V}, P)
    if len(Tv) < 5: return (0, 0)                      # a visible image without structure says nothing of the offset
    Tv = order_table(Tv, ['V'], P); Pv = dict(P, sensors=(('V',),), prior_a=P['prior_a'][:1], prior_q=P['prior_q'][:1], q_by_band=(False,))
    Lc, _ = mixture(evidences(Tv, ['V'], Pv)[0], Tv[:, 4].astype(int), Pv); ob, dec, _ = objects(Tv[:, :3], Lc, P['link'], Tv[:, 3]); sel = ob[:, 2] >= 0
    if sel.sum() < rg['min_answers']: return (0, 0)
    pts = np.round(ob[sel, :2]).astype(int); bands = Tv[dec, 4].astype(int)[sel]; H, W = F.shape[1:]
    Mb = [np.pad(F[a:b].max(0), smax, mode='constant', constant_values=0) for a, b in P['bands']]; E = np.zeros((2 * smax + 1, 2 * smax + 1))
    for (cy, cx), b in zip(pts, bands):
        cy = min(max(cy, 0), H - 1); cx = min(max(cx, 0), W - 1); E += Mb[b][cy:cy + 2 * smax + 1, cx:cx + 2 * smax + 1]
    S = np.arange(-smax, smax + 1); dy, dx = np.meshgrid(S, S, indexing='ij'); d = np.hypot(dy, dx); E = np.where(d <= smax, E, -np.inf)
    o = np.lexsort((d.ravel(), -E.ravel()))[0]; ia, ib = np.unravel_index(o, E.shape); return (int(S[ia]), int(S[ib]))

def candidates(rgb, lwir, P=PARAMS):
    """steps 1-2: the candidate table of a frame (thermal statistic shifted by the frame's offset) and its statistics"""
    fields = statistics(rgb, lwir, P); t = registration(fields, P)
    fields['Th'] = _translate(fields['Th'], t, int(P['register']['smax']))
    return peak_table(fields, P), list(fields)

# ---------------------------------------------------------------- step 3: what a list of values certifies
def fit_law(x, P=PARAMS, k=1.0):
    """law of a list of n background values. Below the tail level t (top tail_frac of the list): the empirical
    survival function. Above: the excesses raised to the power k are exponential with a scale known only through
    the r smallest of the m tail values (the largest are censored: mines are there); with the scale integrated out,
    P(X > t + e) = (m/n) (1 + e^k/S)^(-r), S = total time on test. A list that is too short or whose tail is tied
    (a flat or saturated image) certifies nothing: None."""
    n = len(x)
    if n < 5: return None
    xs = np.sort(x)[::-1]; it = int(np.ceil(max(P['tail_min'], P['tail_frac'] * n))) - 1; it = min(max(it, 1), n - 1); t = xs[it]
    exc = np.maximum(xs[:it] - t, 0)
    if len(np.unique(np.round(xs[:it], 6))) < max(5, 0.2 * it) or xs[0] - t < 1e-6: return None
    ea = exc[::-1] ** k; r = min(max(int(np.ceil(P['tail_keep'] * it)), min(it, 10)), it)
    S = float(ea[:r].sum() + (it - r) * ea[r - 1]); Sb = np.minimum(np.arange(1, n + 1) / n, 1.0)
    return dict(xa=xs[::-1].copy(), ub=(-np.log(np.maximum(Sb, 1.0 / (n + 1.0))))[::-1].copy(), t=float(t),
                m=float(it), r=float(r), S=max(S, 1e-9), n=float(n), k=float(k))

def fit_law_w(x, w, P=PARAMS):
    """the same for values with weights w in [0, 1] (the probability that each value is background): weighted
    empirical survival below the tail level; above, exponential excesses whose scale is known through the weighted
    tail values (weight r, total weighted excess S), integrated out. No censoring: the weights do that."""
    n = len(x); o = np.argsort(-x); xs = x[o]; ws = w[o]; cw = np.cumsum(ws); W = cw[-1]
    if n < 5 or W < 5: return None
    it = int(np.searchsorted(cw, max(min(P['tail_min'], 0.5 * W), P['tail_frac'] * W))); it = min(max(it, 1), n - 1); t = xs[it]
    exc = np.maximum(xs[:it] - t, 0); r = float(ws[:it].sum()); S = float((ws[:it] * exc).sum())
    if r < 3 or S <= 1e-9: return None
    Sb = np.minimum(np.maximum(cw, 1e-9) / W, 1.0)
    return dict(xa=xs[::-1].copy(), ub=(-np.log(np.maximum(Sb, 1.0 / (W + 1.0))))[::-1].copy(), t=float(t), m=float(cw[it - 1]), r=r, S=S, n=float(W), k=1.0)

def apply_law(law, x):
    """u = -ln P0(X >= x): the larger of the empirical and the predictive value above the tail level; 0 below every
    value of the list and when there is no law"""
    if law is None: return np.zeros(len(x))
    ub = np.interp(x, law['xa'], law['ub'], left=0.0)
    ut = -np.log(law['m'] / law['n']) + law['r'] * np.log1p(np.maximum(x - law['t'], 0) ** law['k'] / law['S'])
    u = np.where(x > law['t'], np.maximum(ut, ub), ub)
    return np.where(x < law['xa'][0], 0.0, u)

def _level1(T, names, P):
    """per band: the level-1 evidence of every candidate of the band for every statistic (list of (mask, matrix))"""
    out = []; ks = P['tail_shape']
    for b in range(len(P['bands'])):
        inb = T[:, 4] == b; u = np.zeros((int(inb.sum()), len(names)))
        for k, nm in enumerate(names):
            sel = inb & (T[:, 3] == k)
            if sel.sum() >= 5: u[:, k] = apply_law(fit_law(T[sel, 5 + k], P, ks.get(nm, (1.0,) * 4)[b]), T[inb, 5 + k])
        out.append((inb, u))
    return out

def order_table(T, names, P=PARAMS):
    """a fixed order of the candidates: strongest in its own list first (larger radius first among equals)"""
    s = np.zeros(len(T))
    for inb, u in _level1(T, names, P): s[inb] = u[np.arange(len(u)), T[inb, 3].astype(int)]
    return T[np.lexsort((-T[:, 2], -s))]

def evidences(T, names, P=PARAMS):
    """evidence of every candidate for every sensor. Level 1: each statistic, read in the candidate's band, under the
    law of the peaks of that statistic and band; a sensor keeps the largest of its statistics. Level 2: calibrated
    on the candidates of the band: v = -ln(share of the band's candidates with at least that evidence), empirical
    below s_ref and a constant shift above; 0 stays 0. Returns U (candidates x sensors)."""
    U = np.zeros((len(T), len(P['sensors'])))
    for inb, u in _level1(T, names, P):
        nin = len(u)
        if nin < 5: continue
        for gi, sens in enumerate(P['sensors']):
            sv = u[:, [names.index(nm) for nm in sens]].max(1)
            oo = np.argsort(-sv); v = np.zeros(nin); v[oo] = -np.log(np.arange(1, nin + 1) / nin)
            hi = sv >= P['s_ref']; c = max(hi.sum(), 1e-9) / nin / np.exp(-P['s_ref'])
            v[hi] = sv[hi] - np.log(max(c, 1e-6)); v[sv <= 0] = 0.0
            U[inb, gi] = np.maximum(v, 0)
    return U, None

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

def em(U, band, P=PARAMS, start=(0.3, 0.8, 0.01)):
    """Background: per sensor, v = 0 with probability p0(band), else v - u_min ~ Exp(1), u_min = -ln(1 - p0).
    Mine: independently in each sensor it shows with probability q(band) and then v - u_min ~ Exp(a), or is silent
    (background law). Likelihood ratio of a sensor: (1 - q) + q a exp((1 - a)(v - u_min) + u_min) 1{v > 0}.
    Mines in view ~ Poisson(mu), mu ~ Gamma; a mine gives c candidates, so R candidate-posteriors carry the
    information of R/c mines against every prior (composite likelihood). Maximum a posteriori by EM."""
    n, G = U.shape; nb = len(P['bands']); c = float(P['unit_c']); ms, mr = P['mines']
    a = np.full(G, start[0]); q = np.full((nb, G), start[1]); pi = np.full(nb, start[2])
    nband = np.array([(band == b).sum() for b in range(nb)]); um = np.zeros((nb, G))
    for b in range(nb):
        if nband[b]: um[b] = -np.log(np.maximum((U[band == b] > 0).mean(0), 1e-6))
    E = np.maximum(U - um[band], 0.0)
    def lr():
        qq = q[band]; shown = np.where(U > 0, qq * a * np.exp(np.clip((1 - a) * E + um[band], -60, 60)), 0.0)
        return shown, shown + np.maximum(1 - qq, 1e-9)
    rho = np.zeros(n)
    for it in range(int(P['max_iter'])):
        shown, tot = lr(); ll = np.log(tot).sum(1); pr = pi[band]
        new = 1 / (1 + (1 - pr) / pr * np.exp(-np.clip(ll, -60, 60))); w = new[:, None] * shown / tot
        Rb = np.array([new[band == b].sum() for b in range(nb)]); R = Rb.sum()
        for g in range(G):
            sh, rt = P['prior_a'][g]; qa, qb = P['prior_q'][g]
            a[g] = min(max(max(w[:, g].sum() + c * (sh - 1), 1e-6) / max((w[:, g] * E[:, g]).sum() + c * rt, 1e-9), 1e-3), 1.0)
            if P['q_by_band'][g]:
                num = np.array([w[band == b, g].sum() for b in range(nb)])
                q[:, g] = np.clip(_pava_increasing((num + c * (qa - 1)) / (Rb + c * (qa + qb - 2)), Rb + c * (qa + qb - 2)), 0.02, 0.999)
            else: q[:, g] = np.clip((w[:, g].sum() + c * (qa - 1)) / (R + c * (qa + qb - 2)), 0.02, 0.999)
        lam = max(R + c * (ms - 1), 1e-3) / (1 + mr); sm = P['band_smooth'] * c
        pi = np.clip(lam * (Rb + sm) / (R + nb * sm) / np.maximum(nband, 1), 1e-6, 0.3)
        d = np.abs(new - rho).max(); rho = new
        if d < P['tol'] and it > 5: break
    shown, tot = lr(); ll = np.log(tot).sum(1); pr = pi[band]
    J = float(np.logaddexp(np.log(1 - pr), np.log(pr) + ll).sum()) / c       # the objective: composite log-likelihood / c + log priors
    for g in range(G):
        sh, rt = P['prior_a'][g]; qa, qb = P['prior_q'][g]; qs = q[:, g] if P['q_by_band'][g] else q[:1, g]
        J += (sh - 1) * np.log(a[g]) - rt * a[g] + float(((qa - 1) * np.log(qs) + (qb - 1) * np.log(np.maximum(1 - qs, 1e-9))).sum())
    mu = lam / c; J += (ms - 1) * np.log(max(mu, 1e-9)) - mr * mu
    J += P['band_smooth'] * float(np.log(np.maximum(pi * np.maximum(nband, 1) / max(lam, 1e-9), 1e-12)).sum())
    return ll + np.log(pr / (1 - pr)), dict(a=a.copy(), q=q.copy(), pi=pi.copy(), lam=float(lam), iters=it + 1, J=J)

def mixture(U, band, P=PARAMS):
    """EM from two starts; the fit with the larger objective is kept. Returns the log-odds of every candidate."""
    L1, p1 = em(U, band, P); L2, p2 = em(U, band, P, (0.9, 0.5, 1e-3))
    return (L2, p2) if p2['J'] > p1['J'] + 1e-6 else (L1, p1)

# ---------------------------------------------------------------- step 5: objects
def objects(c, lo, link, tie):
    """candidates in decreasing order of log-odds (equal: the peak of the visible statistic first); a candidate whose
    disc overlaps the extent of an object belongs to it (two mines do not overlap); the extent grows through members
    centred inside the founder's disc whose log-odds reach `link`. Returns rows y, x, log-odds, extent of the
    objects; the founder (candidate index) of each; the object of every candidate."""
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

def _integrate_mu(lnlr, m, ms, mr, K=400):
    """Posterior log-odds of every object with the expected number of mines mu integrated out (a and q fixed).
    Given mu the objects are independent, a mine with probability pi = mu/m; mu ~ Gamma(ms, mr) restricted to
    pi <= 1/2. p(mu | z) is proportional to mu^(ms-1) exp(-mr mu) prod_j (1 - pi + pi LR_j), and
    P(mine_j | z) = integral of pi LR_j / (1 - pi + pi LR_j) p(mu | z) dmu, by quadrature on K points equally spaced
    in ln mu between 1e-3 and m/2."""
    lm = np.linspace(np.log(1e-3), np.log(0.5 * m), int(K)); mu = np.exp(lm); pi = mu / m
    A = np.logaddexp(np.log1p(-pi)[:, None], np.log(pi)[:, None] + lnlr[None, :])         # K x m: ln(1 - pi + pi LR_j)
    lp = (ms - 1) * lm - mr * mu + A.sum(1) + lm                                          # + lm: d mu = mu d ln mu
    w = np.exp(lp - lp.max()); w /= w.sum()
    post = (w[:, None] * np.exp(np.log(pi)[:, None] + lnlr[None, :] - A)).sum(0)
    post = np.clip(post, 1e-12, 1 - 1e-12); return np.log(post / (1 - post))

def object_posterior(M, P=PARAMS):
    """M: the statistic of every object of the frame (the largest candidate log-odds among its members). It is
    expressed under the law of the frame's objects, z = -ln P0(M >= m) (list law of step 3). The objects are a
    mixture: background z ~ Exp(1); a mine shows with probability q (z ~ Exp(a), a < 1) or is silent; mines in view
    ~ Poisson(mu), mu ~ Gamma; the unit is the object. The list law is first that of all objects; one more pass
    with every object weighted by the probability that it is background gives the law of the background objects.
    Returns the posterior log-odds of every object and the parameters."""
    m = len(M); sh, rt = P['obj_prior_a']; qa, qb = P['obj_prior_q']; ms, mr = P['mines']
    def fit(z):
        a = 0.3; q = 0.8; pi = 10.0 / max(m, 1); rho = np.zeros(m)
        for it in range(200):
            shown = q * a * np.exp(np.clip((1 - a) * z, -60, 60)); tot = shown + (1 - q)
            new = 1 / (1 + (1 - pi) / pi / np.maximum(tot, 1e-300)); w = new * shown / tot
            a = min(max((w.sum() + sh - 1) / max((w * z).sum() + rt, 1e-9), 1e-3), 1.0)
            q = min(max((w.sum() + qa - 1) / (new.sum() + qa + qb - 2), 0.02), 0.999)
            mu = max(new.sum() + ms - 1, 1e-3) / (1 + mr); pi = float(np.clip(mu / max(m, 1), 1e-6, 0.5))
            d = np.abs(new - rho).max(); rho = new
            if d < P['tol'] and it > 5: break
        shown = q * a * np.exp(np.clip((1 - a) * z, -60, 60)); lnlr = np.log(shown + (1 - q))
        if not P.get('mu_integrated', True):               # the lab's form: the number of mines at its posterior mode
            return lnlr + np.log(pi / (1 - pi)), dict(a=a, q=q, mu=float(mu), iters=it + 1)
        return _integrate_mu(lnlr, m, ms, mr, P.get('mu_grid', 400)), dict(a=a, q=q, mu=float(mu), iters=it + 1)
    if m < 5: return np.full(m, -20.0), {}
    L, par = fit(apply_law(fit_law(M, P), M))
    L, par = fit(apply_law(fit_law_w(M, 1 - 1 / (1 + np.exp(-np.clip(L, -50, 50))), P), M))
    return L, par

# ---------------------------------------------------------------- step 6: the spacing law
_NULL = {}
def null_lncv(n, h, shape, draws=400):
    """mean and standard deviation of ln(coefficient of variation of nearest-neighbour distances) for n points thrown
    uniformly in the frame, no two closer than h (simulation with a fixed seed)"""
    H, W = shape; h = float(int(round(min(h, 0.5 * np.sqrt(H * W / max(n, 1)))))); key = (int(n), int(h), H, W)     # h in whole pixels: the result depends on the key only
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
    nn = d.min(2); lc = np.log(np.maximum(nn.std(1) / nn.mean(1), 1e-3)); _NULL[key] = (float(lc.mean()), float(lc.std())); return _NULL[key]

def pattern_probability(n, cv, h, shape, pat):
    """P(the anchors were laid in a regular pattern | the coefficient of variation cv of the nearest-neighbour distances
    of the n anchors of the main group). Pattern: ln cv ~ Normal(m1, s1), estimated on the dev frames by size of the
    group. No pattern: n random non-overlapping points, ln cv ~ Normal(m0, s0) by simulation for this n. The likelihood
    ratio is kept within [1/cap, cap]: a simulation of 400 draws certifies no more."""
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

def _spacing_evidence(y, x, A, d0, shape, lp, sensor):
    """ln [density of rho under 'mine' / under 'background'] given the border class of the object.
    rho = distance to the nearest anchor other than itself / d0; border class by (distance to the frame border)/d0
    in [0, 0.5), [0.5, 1), [1, inf). Mine: (1 - w) LogNormal(m, s) + w LogNormal(m2, s2), w by border class (a mine
    near the border may have its nearest neighbour out of view), parameters by what the sensors said of the object.
    Background: rho of a point uniform over the frame within the same border class (grid of the frame, for this set
    of anchors)."""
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
    for i, j in amap.items():            # an anchor: nearest OTHER anchor, and the background law without itself
        dd = do[i].copy(); dd[j] = np.inf; c = int(ob[i])
        out[i] = ln_lr(np.array([dd.min() / d0]), bg_density(np.where(first == j, d2, d1), c), lp['ans'] if sensor[i] else lp['miss'], c)[0]
    return out

def spacing(y, x, L, r, shape, lp):
    """Anchors: the objects the sensors answer (L >= 0) that hang together (main group). P1 = the posterior probability
    that they were laid in a pattern. With probability P1 the position of a mine follows the spacing law, otherwise it
    is as that of a background object: the evidence of an object is ln(P1 exp(e) + 1 - P1), e = the spacing evidence.
    Objects admitted become anchors (positions only; the unit d0, P1 and the status of each object stay) until nothing
    changes. Returns the log-odds, d0 and P1 (None, None when there is no main group)."""
    A0 = np.nonzero(L >= 0)[0]
    if len(A0) < lp['min_anchors']: return L.copy(), None, None
    pts = np.column_stack([y[A0], x[A0]]); mg = _main_group(pts, lp)
    if mg is None: return L.copy(), None, None
    A = A0[mg]; nn = _nn(pts[mg]); d0 = float(np.median(nn)); cv = float(nn.std() / max(nn.mean(), 1e-9))
    P1 = pattern_probability(int(mg.sum()), cv, 2.0 * float(np.median(r[A])), shape, lp['pattern'])
    sensor = L >= 0; Ln = L.copy()
    for it in range(lp['max_iter']):
        ev = _spacing_evidence(y, x, A, d0, shape, lp, sensor); Ln = L + np.log(P1 * np.exp(np.clip(ev, -50, 50)) + 1 - P1); A2 = np.nonzero(Ln >= 0)[0]
        if len(A2) >= 2:                              # only objects that hang with the group can be anchors
            lab = _groups(np.column_stack([y[A2], x[A2]]), lp['link'] * d0); A2 = A2[lab == int(np.argmax(np.bincount(lab)))]
        if len(A2) < 2 or set(A2) == set(A): break
        A = A2
    return Ln, d0, P1

# ---------------------------------------------------------------- the operator
def infer(T, names, shape, P=PARAMS, return_all=False):
    """steps 3-6 from the candidate table: rows y, x, score (posterior log-odds), one per object, best first"""
    if len(T) == 0: return (np.zeros((0, 3)), {}) if return_all else np.zeros((0, 3))
    T = order_table(T, names, P); band = T[:, 4].astype(int)
    U, _ = evidences(T, names, P); Lc, par = mixture(U, band, P)
    ob, decider, owner = objects(T[:, :3], Lc, P['link'], T[:, 3])
    Lo, opar = object_posterior(ob[:, 2], P)
    pos = decider                                  # an object sits at its founder
    y = T[pos, 0]; x = T[pos, 1]; r = T[decider, 2]
    L, d0, P1 = spacing(y, x, Lo, r, shape, P['spacing'])
    o = np.argsort(-L); out = np.column_stack([y[o], x[o], L[o]])
    if not return_all: return out
    return out, dict(T=T, U=U, Lc=Lc, par=par, obj=opar, owner=owner, decider=decider[o], pos=pos[o], L_sensor=Lo[o], r=r[o], d0=d0, p_pattern=P1, order=o)

def detect(rgb, lwir, P=PARAMS, return_all=False):
    T, names = candidates(rgb, lwir, P)
    return infer(T, names, rgb.shape[:2], P, return_all)
