"""Mine detector for paired visible / thermal drone frames -- model and operator steps.

Model (reports/FINAL_REPORT.md, sections 2-4):
  * a mine is a compact man-made object bounded by a closed, regular (circular) rim: in the visible image the rim is
    an edge or a thin line (depending on its width in pixels) that is strong for the frame and whose normal points
    along the radius [statistic V]; in the thermal image the mine differs from its surround in level (either sign)
    and shows a rim / crescent [statistic Th];
  * the background (grass, soil) is a texture whose own statistics are estimated in every frame: every evidence is a
    tail probability under the frame's own background law, so that it has the same meaning on every frame;
  * the candidates of a frame are a mixture of background and mines; the two sensors are independent on background;
    a third, weaker evidence is the position relative to the objects already found (mines were laid as a group);
    the answer is the set of objects whose posterior probability of being a mine is at least 1/2.

Every constant is listed in PARAMS with its origin.
"""
import numpy as np
import scipy.fft as sfft
from scipy import ndimage as ndi

PARAMS = dict(
    radii=np.round(2.0 * 1.25 ** np.arange(13), 2),  # ring radii, 2..29 px: mine radii seen from 5-20 m (sec. 3.1)
    bands=[(0, 3), (3, 6), (6, 9), (9, 13)],         # scale bands (indices into radii): 2-3.1, 3.9-6.1, 7.6-11.9, 14.9-29 px
    sigma_v=1.0,       # px, derivative scale in the visible image (its resolution is about one frame pixel)
    line_v=True,       # the visible orientation field sums first-order (edge) and second-order (line) votes
    sigma_t=2.0,       # px, derivative scale in the thermal image (native 336x256 shown at 640x512: 1.9 px per sample)
    w_cap=5.0,         # cap of the gradient surprise -ln(1-rank): the rank is resolved to ~1/4096
    ring_hw=0.75,      # px, half-width of the visible ring
    ring_hw_t=(1.0, 0.15),  # thermal ring half-width max(1, 0.15 r): blur of the thermal camera
    annulus=(1.3, 2.0),     # surround of the thermal contrast, in units of r
    q_tail=(0.90, 0.99),    # quantiles defining the per-scale exponential tail used to make scales commensurable
    peak_max=400,      # peaks kept per band and statistic
    k0=25,             # rank from which the background tail is fitted: more than the 21 mines of the field
    k1_max=150, tail_frac=0.3,  # the tail is fitted on ranks k0..min(k1_max, tail_frac*n)
    a0=0.3, pi0=0.03, prior_n=2.0,  # weak priors of the mixture (two pseudo-mines of evidence 1/a0)
    link=-2.0,         # log-odds above which a candidate can link an object (posterior 12%)
    conf=0.0,          # log-odds of the objects that define the spatial context (posterior 1/2)
    context_mode='plugin',  # spatial evidence updates the two-sensor posterior once ('em': refit everything; unstable)
    max_shift=0, square_orient=0,  # measured and not adopted (report, section 7): thermal re-registration, square rims
    threshold=0.0,     # posterior log-odds 0: P(mine | evidence) >= 1/2, the Bayes rule for misses + false alarms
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

def square_alignment(cv, F1, F2, s, phi, hw):
    """as ring_alignment, on the contour of the square of half-side s rotated by phi: mean of w cos 2(theta - nu),
    nu = direction of the normal of the nearest side"""
    c2, s2 = np.cos(2 * phi), np.sin(2 * phi); cp, sp = np.cos(phi), np.sin(phi)
    def geom(y, x):
        u = cp * x + sp * y; v = -sp * x + cp * y
        return (np.abs(np.maximum(np.abs(u), np.abs(v)) - s) <= hw), np.where(np.abs(u) >= np.abs(v), 1.0, -1.0)
    def k1(y, x, rr):
        m, sg = geom(y, x); return np.where(m, sg * c2, 0.0)
    def k2(y, x, rr):
        m, sg = geom(y, x); return np.where(m, sg * s2, 0.0)
    key = ('nsq', s, phi, hw)
    if key not in cv.kc: cv.kc[key] = float(geom(cv.yy, cv.xx)[0].sum())
    return (cv.corr(F1, ('qc', s, phi, hw), k1) + cv.corr(F2, ('qs', s, phi, hw), k2)) / cv.kc[key]

def tail_logp(z, q0, q1, nb=4096):
    """-ln P(Z >= z) under the law of the field itself: empirical up to the quantile q0, exponential beyond with the
    rate given by the quantiles q0, q1. A per-scale increasing transform that puts all scales on one footing."""
    a = z.ravel()[::3]; lo, hi = np.percentile(a, [0.01, 99.99]); hi = max(hi, lo + 1e-6)
    h, e = np.histogram(a, bins=nb, range=(lo, hi)); cdf = np.concatenate([[0], np.cumsum(h)]) / len(a)
    z0 = np.interp(q0, cdf, e); z1 = np.interp(q1, cdf, e); beta = max((z1 - z0) / np.log((1 - q0) / (1 - q1)), 1e-9)
    F = np.interp(z, e, cdf)
    return np.where(z > z0, -np.log(1 - q0) + (z - z0) / beta, -np.log(np.maximum(1 - F, 1 - q0))).astype(np.float32)

# ---------------------------------------------------------------- step 1: the two statistics, at every position and radius
def statistics(rgb, lwir, P=PARAMS):
    """V(x,r): visible rim statistic; Th(x,r): thermal statistic (contrast + rim). Each as -ln of its per-scale tail."""
    radii = P['radii']; H, W = rgb.shape[:2]; cv = Conv((H, W), int(2.5 * radii.max()) + 4)
    Y = whiten(rgb); T = thermal_scalar(lwir); q0, q1 = P['q_tail']
    reps = [Y]
    if P.get('log_vote', False):       # second representation: relative contrast (logarithm of the image)
        reps.append(whiten(np.log1p(rgb.astype(np.float64) / P.get('log_c', 16.0)) * 100.0))
    if P.get('log_only', False): reps = reps[1:]
    t1 = 0; t2 = 0
    for Yr in reps:
        ch = [Yr[..., c] for c in range(3)]
        for sg in P.get('sigmas_v', [P['sigma_v']]):
            e1, e2 = orientation_field(ch, sg, P['w_cap']); t1 = t1 + e1; t2 = t2 + e2
            if P.get('line_v', False):
                l1, l2 = line_field(ch, sg, P['w_cap']); t1 = t1 + l1; t2 = t2 + l2
    FV = (cv.fft(t1), cv.fft(t2))
    V = np.stack([tail_logp(ring_alignment(cv, FV[0], FV[1], r, P['ring_hw']), q0, q1) for r in radii])
    nphi = int(P.get('square_orient', 0))
    if nphi:                                   # rims that are squares: half-side on the same grid, nphi orientations
        for i, r in enumerate(radii):
            if r < P.get('square_min', 4.5): continue
            for k in range(nphi):
                V[i] = np.maximum(V[i], tail_logp(square_alignment(cv, FV[0], FV[1], r, k * np.pi / (2 * nphi), P['ring_hw']), q0, q1))
    FT = cv.fft(T); a0, a1 = P['annulus']
    def contrast(r):
        return np.abs(cv.corr(FT, ('d', r), lambda y, x, rr: rr <= r, True) - cv.corr(FT, ('a', r), lambda y, x, rr: (rr > a0 * r) & (rr <= a1 * r), True))
    t1, t2 = orientation_field([T], P['sigma_t'], P['w_cap'])
    if P.get('line_t', False):
        l1, l2 = line_field([T], P['sigma_t'], P['w_cap']); t1 = t1 + l1; t2 = t2 + l2
    FA = (cv.fft(t1), cv.fft(t2)); hw0, hw1 = P['ring_hw_t']
    Th = np.stack([tail_logp(contrast(r), q0, q1) + tail_logp(ring_alignment(cv, FA[0], FA[1], r, max(hw0, hw1 * r)), q0, q1) for r in radii])
    return V, Th

# ---------------------------------------------------------------- step 2: candidates and the background law of each band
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

class BandLaw:
    """background law of a statistic in each scale band, from the frame's own distinct peaks of that band:
    N(z) = expected number of background peaks >= z = rank below rank k0; above it, the exponential tail fitted to
    the ranks k0..k1 (peaks over threshold). k0 = 25 > 21 mines in the field, so these ranks are background."""
    def __init__(self, Z, P=PARAMS):
        self.P = P; self.M = []; self.pk = []; self.law = []
        for (a, b) in P['bands']:
            M = Z[a:b].max(0); self.M.append(M)
            p = peaks(Z[a:b], P['radii'][a:b], P['peak_max']); self.pk.append(p)
            v = np.sort(M[p[:, 0].astype(int), p[:, 1].astype(int)])[::-1]; n = len(v); k0 = P['k0']
            k1 = int(min(P['k1_max'], max(k0 + 15, round(P['tail_frac'] * n))))
            fit = (v[k0], max((v[k0] - v[k1]) / np.log(k1 / k0), 1e-6)) if n > k1 + 5 else None
            self.law.append((v, fit))
    def evidence(self, pts, band):
        """u = -ln p,  p = N(z)/n: z = maximum of the band's field within r/3 of the point. Exp(1) on background."""
        y = pts[:, 0].astype(int); x = pts[:, 1].astype(int); u = np.zeros(len(pts)); P = self.P
        for j, (a, b) in enumerate(P['bands']):
            m = band == j
            if not m.any(): continue
            h = max(1, int(round(P['radii'][(a + b) // 2] / 3))); z = ndi.maximum_filter(self.M[j], 2 * h + 1)[y[m], x[m]]
            v, fit = self.law[j]; n = len(v); rank = n - np.searchsorted(v[::-1], z, side='left'); lnN = np.log(np.clip(rank, 1, n))
            if fit is not None:
                top = z > fit[0]; lnN[top] = np.log(P['k0']) - (z[top] - fit[0]) / fit[1]
            u[m] = np.maximum(np.log(n) - lnN, 0)
        return u

# ---------------------------------------------------------------- step 3: mixture of background and mines
def mixture(U, band, P=PARAMS, iters=60):
    """candidates ~ (1-pi_b) prod_k Exp(1) + pi_b prod_k f_k,  f_k(u) = q_k a_k exp(-a_k u) + (1-q_k) exp(-u):
    a mine shows in sensor k with probability q_k (then u ~ Exp(a_k), a_k <= 1) and otherwise looks like background
    there. q_k = 1 gives the plain Lehmann mixture. EM on the frame; returns posterior log-odds, a, pi (and q)."""
    n, K = U.shape; a = np.full(K, P['a0']); nb = len(P['bands']); pi = np.full(nb, P['pi0']); pn = P['prior_n']
    zi = P.get('zero_inflated', False); q = np.full(K, P.get('q0', 0.8) if zi else 1.0)
    def lr_terms():
        shown = q * a * np.exp(np.clip((1 - a) * U, -50, 50)); return shown, shown + (1 - q)
    for _ in range(iters):
        shown, tot = lr_terms(); ll = np.log(tot).sum(1); pr = pi[band]
        r = 1 / (1 + (1 - pr) / pr * np.exp(-np.clip(ll, -50, 50)))
        tau = shown / tot; w = r[:, None] * tau
        a = np.minimum((w.sum(0) + pn) / ((w * U).sum(0) + pn / P['a0']), 1.0)
        if zi: q = np.clip((w.sum(0) + pn * P.get('q0', 0.8)) / (r.sum() + pn), 0.05, 1.0)
        for b in range(nb):
            m_ = band == b
            if m_.any(): pi[b] = np.clip((r[m_].sum() + 0.5) / (m_.sum() + 10), 1e-4, 0.3)
    shown, tot = lr_terms(); pr = pi[band]
    return np.log(tot).sum(1) + np.log(pr / (1 - pr)), a, pi

# ---------------------------------------------------------------- step 4: objects and spatial context
def objects(c, lo, P=PARAMS):
    """one answer per object. Candidates are taken in decreasing posterior. A candidate whose disc overlaps the extent
    of an existing object belongs to it (two mines do not overlap); otherwise it founds a new object. The extent of
    an object starts as its founder's disc and grows only through members that are centred inside the founder's
    disc (the same object described at a larger radius) and have log-odds >= link.  rows: y, x, log-odds, extent"""
    o = np.argsort(-lo); n = len(o)
    oy = np.zeros(n); ox = np.zeros(n); oR = np.zeros(n); orf = np.zeros(n); ol = np.zeros(n); m = 0
    for i in o:
        y, x, r = c[i, :3]
        if m:
            d = np.hypot(oy[:m] - y, ox[:m] - x); hit = np.nonzero(d < oR[:m] + r)[0]
            if len(hit):
                k = hit[np.argmin(d[hit])]
                if lo[i] >= P['link'] and d[k] < orf[k]: oR[k] = max(oR[k], d[k] + r)
                continue
        oy[m] = y; ox[m] = x; oR[m] = r; orf[m] = r; ol[m] = lo[i]; m += 1
    return np.column_stack([oy[:m], ox[:m], ol[:m], oR[:m]])

def context_evidence(c, ob, shape, P=PARAMS, step=4):
    """D = objects of log-odds >= conf. For a candidate, s = distance to the nearest member of D other than its own
    object, p = fraction of the frame area at most that far from the same set: the law of s for background spread
    uniformly over the frame. u = -ln p is Exp(1) on such background. Needs at least two objects in D."""
    D = ob[ob[:, 2] >= P['conf']]; n = len(c); u = np.zeros(n)
    if len(D) < 2: return u, False
    H, W = shape; gy, gx = np.mgrid[step // 2:H:step, step // 2:W:step]; gy = gy.ravel(); gx = gx.ravel()
    dg = np.hypot(gy[:, None] - D[:, 0][None], gx[:, None] - D[:, 1][None])
    dc = np.hypot(c[:, 0][:, None] - D[:, 0][None], c[:, 1][:, None] - D[:, 1][None])
    own = dc < np.maximum(D[:, 3][None], c[:, 2][:, None])
    g_all = np.sort(dg.min(1)); o = np.argsort(dg, 1)[:, :2]
    d1 = np.take_along_axis(dg, o[:, :1], 1)[:, 0]; d2 = np.take_along_axis(dg, o[:, 1:2], 1)[:, 0]; first = o[:, 0]
    for i in range(n):
        ex = np.nonzero(own[i])[0]
        if len(ex) == 0:
            p = np.searchsorted(g_all, dc[i].min(), side='right') / len(g_all)
        else:
            dd = dc[i].copy(); dd[ex] = np.inf; s = dd.min()
            if not np.isfinite(s): continue
            p = (np.where(first == ex[0], d2, d1) <= s).mean()
        u[i] = -np.log(max(p, 1.0 / len(g_all)))
    return u, True

# ---------------------------------------------------------------- step 1b: residual registration of the thermal image
def register(V, Th, P=PARAMS):
    """translation t (|t| <= max_shift px) that maximises the cross-correlation between the strong parts of the
    visible and thermal statistics (excess over their 99th percentile): mines seen by both sensors line up. The
    shift is applied only if its correlation stands out from the other shifts (z >= shift_z), else t = 0.
    returns Th translated, t"""
    ms = int(P.get('max_shift', 0))
    if ms <= 0: return Th, (0, 0)
    Mv = V.max(0); Mt = Th.max(0)
    Ev = np.maximum(Mv - np.percentile(Mv[::3, ::3], 99), 0); Et = np.maximum(Mt - np.percentile(Mt[::3, ::3], 99), 0)
    H, W = Ev.shape; fs = (sfft.next_fast_len(H + 2 * ms, real=True), sfft.next_fast_len(W + 2 * ms, real=True))
    cc = sfft.irfft2(np.conj(sfft.rfft2(Ev, s=fs)) * sfft.rfft2(Et, s=fs), s=fs)      # cc[t] = sum_x Ev(x) Et(x+t)
    win = np.array([[cc[dy % fs[0], dx % fs[1]] for dx in range(-ms, ms + 1)] for dy in range(-ms, ms + 1)])
    j = np.unravel_index(win.argmax(), win.shape); med = np.median(win); sc = 1.4826 * np.median(np.abs(win - med)) + 1e-9
    if (win[j] - med) / sc < P.get('shift_z', 6.0): return Th, (0, 0)
    t = (j[0] - ms, j[1] - ms)
    if t == (0, 0): return Th, t
    out = np.empty_like(Th); src = np.pad(Th, ((0, 0), (ms, ms), (ms, ms)), mode='edge')
    out[:] = src[:, ms + t[0]:ms + t[0] + H, ms + t[1]:ms + t[1] + W]                  # out(x) = Th(x + t)
    return out, t

# ---------------------------------------------------------------- the operator
def detect(rgb, lwir, P=PARAMS, use_thermal=True, use_context=True, return_all=False):
    V, Th = statistics(rgb, lwir, P)
    Th, shift = register(V, Th, P)
    laws = {'V': BandLaw(V, P)}
    if use_thermal: laws['Th'] = BandLaw(Th, P)
    c = np.concatenate([p for L in laws.values() for p in L.pk])
    c = c[np.lexsort((c[:, 1], c[:, 0]))]
    band = np.digitize(c[:, 2], [P['radii'][a] for a, _ in P['bands']]) - 1
    U = np.column_stack([L.evidence(c, band) for L in laws.values()])
    lo, a, pi = mixture(U, band, P); ob = objects(c, lo, P)
    if use_context:
        uS, ok = context_evidence(c, ob, rgb.shape[:2], P)
        if ok:
            if P.get('context_mode', 'plugin') == 'em':        # earlier form: refit the whole mixture with (V, Th, S)
                U = np.column_stack([U, uS]); lo, a, pi = mixture(U, band, P)
            else:
                # plug-in: the mines are those the two sensors found; their spatial law is measured once (one
                # M-step with the first posterior) and the posterior is updated by this independent evidence
                rho = 1 / (1 + np.exp(-np.clip(lo, -50, 50))); pn = P['prior_n']
                aS = min((rho.sum() + pn) / ((rho * uS).sum() + pn / P['a0']), 1.0)
                lo = lo + np.log(aS) + (1 - aS) * uS; U = np.column_stack([U, uS]); a = np.append(a, aS)
            ob = objects(c, lo, P)
    if return_all: return ob, dict(cand=c, band=band, U=U, lo=lo, a=a, pi=pi, shift=shift)
    return ob
