"""Round-2 pipeline (development version; the adopted parts are copied into operators/round1 at the end).

Unit of the model = OBJECT: the peaks of all statistics and bands are merged into objects by body overlap BEFORE
any fit. An object carries one evidence value per statistic. The background law of each statistic and object band
is estimated inside the fit (weights 1 - rho), the mine law is a zero-inflated Lehmann alternative.
"""
import os, sys, importlib.util
import numpy as np
from scipy import ndimage as ndi

_HERE = os.path.dirname(os.path.abspath(__file__))
def _load(path, name):
    spec = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m; spec.loader.exec_module(m); return m
B = _load(os.path.join(_HERE, '..', '..', '..', 'operators', 'round1', 'model.py'), 'r1_model')

P2 = dict(B.PARAMS)
P2.update(dict(
    link_s=3.0,        # a concentric member extends an object if it is among the 5% strongest peaks of its list (-ln 0.05)
    tail_frac=0.10,    # fraction of the background objects of a band used for the tail of the background law
    tail_min=30,       # and at least this many
    q0=0.8, a0=0.3,    # EM start
    prior_n=2.0,       # pseudo-observations for a and q (replaced by the hierarchical prior when given)
    mines_shape=5.39, mines_rate=0.399,   # Gamma law of the number of mine sites in view (work/r2/tables/mines_in_view.txt)
    band_smooth=0.25,  # Dirichlet smoothing of the share of each band
    tail_k=(1.11, 1.17),   # pooled Weibull shape of the background tail of V and Th (non-mine objects of the dev frames)
    max_iter=400, tol=1e-4,
))

# ---------------------------------------------------------------- objects
def peak_table(fields, P):
    """all peaks of all statistics and bands. rows: y, x, r, stat index, value, s (provisional strength in its own list)"""
    rows = []; laws = {}
    for k, Z in enumerate(fields.values()):
        for (a, b) in P['bands']:
            p = B.peaks(Z[a:b], P['radii'][a:b], P['peak_max'])
            if len(p) == 0: continue
            v = Z[a:b].max(0)[p[:, 0].astype(int), p[:, 1].astype(int)]
            o = np.argsort(-v); p = p[o]; v = v[o]; n = len(v)
            if P.get('prov', 'pot') == 'rank': s = np.log(n) - np.log(np.arange(1, n + 1))
            else: s, _ = null_evidence(v, np.ones(n), P)      # provisional strength: evidence within its own list
            rows.append(np.column_stack([p, np.full(n, k), v, s]))
            laws[(k, (a, b))] = (v[::-1].copy(), s[::-1].copy())      # ascending values and their strengths
    return np.concatenate(rows), laws

def build_objects(fields, P):
    """merge peaks into objects (founder rule: a peak whose disc overlaps the extent of an existing object joins it;
    the extent grows only through strong members centred inside the founder's disc). Evidence value of an object for
    statistic k: the largest value among its member peaks of that statistic; if it has none, the maximum of the
    statistic (all radii) within r/3 of the founder."""
    T, laws = peak_table(fields, P); K = len(fields)
    o = np.lexsort((-T[:, 4], -T[:, 5])); T = T[o]; n = len(T)
    oy = np.zeros(n); ox = np.zeros(n); orr = np.zeros(n); oR = np.zeros(n); m = 0
    X = np.full((n, K), -np.inf); Xin = np.full((n, K), -np.inf); nmem = np.zeros(n, int); fk = np.zeros(n, int); owner = np.zeros(n, int)
    for i in range(n):
        y, x, r, k, v, s = T[i]; k = int(k)
        if m:
            d = np.hypot(oy[:m] - y, ox[:m] - x); hit = np.nonzero(d < oR[:m] + r)[0]
            if len(hit):
                j = hit[np.argmin(d[hit])]
                X[j, k] = max(X[j, k], v); nmem[j] += 1; owner[i] = j
                if d[j] < orr[j] * P.get('inbody', 1.0): Xin[j, k] = max(Xin[j, k], v)
                if s >= P['link_s'] and d[j] < orr[j]: oR[j] = max(oR[j], d[j] + r)
                continue
        oy[m] = y; ox[m] = x; orr[m] = r; oR[m] = r; X[m, k] = v; Xin[m, k] = v; nmem[m] = 1; fk[m] = k; owner[i] = m; m += 1
    oy, ox, orr, oR, X, Xin, nmem, fk = oy[:m], ox[:m], orr[:m], oR[:m], X[:m], Xin[:m], nmem[:m], fk[:m]
    has = np.isfinite(X)
    band = np.digitize(orr, [P['radii'][a] for a, _ in P['bands']]) - 1
    # evidence value of each statistic at the object: maximum of the statistic within r/3 of the founder
    #   read='member': largest member peak, window (all radii) only if the object has no member peak of the statistic
    #   read='all'   : window maximum over all radii;   read='band': window maximum over the radii of the object's band
    mode = P.get('read', 'band')
    hs = np.maximum(1, np.round(orr * P.get('read_h', 1 / 3.0))).astype(int)
    for k, Z in enumerate(fields.values()):
        maps = {None: Z.max(0)} if mode in ('all', 'member') else {bb: Z[a_:b_].max(0) for bb, (a_, b_) in enumerate(P['bands'])}
        for key, M in maps.items():
            for h in np.unique(hs):
                sel = (hs == h) & ((band == key) if key is not None else True)
                if mode == 'member': sel = sel & ~has[:, k]
                if np.any(sel):
                    F = ndi.maximum_filter(M, 2 * int(h) + 1)
                    X[sel, k] = F[oy[sel].astype(int), ox[sel].astype(int)]
    if mode == 'bandmax':
        # every band is read (window of the band, r_band/3), each reading is expressed as its strength in that band's
        # own list of peaks, and the object keeps the largest: the two sensors need not agree on the radius
        X = np.zeros((m, K))
        for k, Z in enumerate(fields.values()):
            for (a_, b_) in P['bands']:
                if (k, (a_, b_)) not in laws: continue
                h = max(1, int(round(P['radii'][(a_ + b_) // 2] / 3)))
                F = ndi.maximum_filter(Z[a_:b_].max(0), 2 * h + 1)[oy.astype(int), ox.astype(int)]
                va, sa = laws[(k, (a_, b_))]
                X[:, k] = np.maximum(X[:, k], np.interp(F, va, sa, left=0.0))
    if mode == 'inbody': X = np.maximum(X, Xin)       # window in the own band, or a member peak centred inside the founder's disc
    pband = np.digitize(T[:, 2], [P['radii'][a] for a, _ in P['bands']]) - 1
    pk = np.column_stack([T[:, 3], pband, T[:, 4], owner])          # peaks: statistic, band, value, object
    return dict(y=oy, x=ox, r=orr, R=oR, band=band, X=X, has=has, nmem=nmem, founder_stat=fk, pk=pk)

# ---------------------------------------------------------------- background law inside the fit
def fit_law(x, w, P, kshape=1.0):
    """background law of a list of values x with weights w (= 1 - rho): weighted empirical survival in the bulk; above
    the threshold t (weighted tail fraction tail_frac, at least tail_min values) a Weibull tail of pooled shape kshape
    whose scale is estimated from the tail excesses by censored maximum likelihood (the largest 30% enter only through
    their number), used through its Bayesian predictive law P(E > e) = (1 + e^k / sum)^(-m): what m values certify."""
    n = len(x); o = np.argsort(-x); xs = x[o]; ws = w[o]; W = ws.sum()
    if W <= 1e-9 or n < 5: return None
    cw = np.cumsum(ws); m_target = max(P['tail_min'], P['tail_frac'] * W)
    it = int(np.searchsorted(cw, m_target)); it = min(max(it, 1), n - 1); t = xs[it]; mw = cw[it - 1]
    exc = np.maximum(xs[:it] - t, 0) ** kshape
    ea = exc[::-1]; wa = ws[:it][::-1]; ca = np.cumsum(wa); kk = int(np.searchsorted(ca, P.get('tail_keep', 0.7) * mw)); kk = min(max(kk, 0), it - 1)
    theta = float(((wa[:kk + 1] * ea[:kk + 1]).sum() + (mw - ca[kk]) * ea[kk]) / max(ca[kk], 1e-9))
    Sb = np.minimum(cw / W, 1.0)
    return dict(xa=xs[::-1].copy(), ub=(-np.log(np.maximum(Sb, 1.0 / (W + 1.0))))[::-1].copy(), t=float(t), m=float(max(mw, 1.0)),
                se=float(max(theta * mw, 1e-9)), W=float(W), k=kshape, n=n)

def apply_law(law, x):
    """u = -ln P0(X >= x); 0 for values below every value of the list"""
    if law is None: return np.zeros(len(x))
    ub = np.interp(x, law['xa'], law['ub'], left=0.0)
    e = np.maximum(x - law['t'], 0)
    ut = -np.log(law['m'] / law['W']) + law['m'] * np.log1p(e ** law['k'] / law['se'])
    u = np.where(x > law['t'], np.maximum(ut, ub), ub)
    return np.where(x < law['xa'][0], 0.0, u)

def null_evidence(x, w, P, kshape=1.0):
    law = fit_law(x, w, P, kshape)
    return apply_law(law, x), (law or {})

def evidences(X, band, rho, P, pk=None):
    """evidence of each object for each statistic.
    reference='objects': u = -ln P0 under the law of the objects' own readings (band by band).
    reference='peaks' (needs pk): the reading is first expressed under the law of the PEAKS of that statistic and
    band (weights 1 - rho of the object each peak belongs to): s = 0 unless the reading reaches the level of a peak;
    then s is calibrated on the objects of the band: v = -ln P0(S >= s) with the empirical law of the objects for
    s < s_ref and v = s + constant above (the tail of s is already exponential by construction)."""
    n, K = X.shape; U = np.zeros((n, K)); info = {}
    tk = P.get('tail_k', (1.0,) * K)
    for b in range(len(P['bands'])):
        mb = band == b
        if mb.sum() < 5: continue
        for k in range(K):
            if pk is None or P.get('reference', 'peaks') == 'objects':
                law = fit_law(X[mb, k], 1 - rho[mb], P, tk[k]); U[mb, k] = apply_law(law, X[mb, k]); info[(k, b)] = law
                continue
            sel = (pk[:, 0] == k) & (pk[:, 1] == b)
            law = fit_law(pk[sel, 2], 1 - rho[pk[sel, 3].astype(int)], P, tk[k]) if sel.sum() >= 5 else None
            sv = apply_law(law, X[mb, k]); w = 1 - rho[mb]; W = w.sum()
            # second level: law of s on the objects of the band
            sref = P.get('s_ref', 2.0); pos = sv > 0
            S_emp = lambda t: max((w[sv >= t]).sum(), 1e-9) / max(W, 1e-9)
            c = S_emp(sref) / np.exp(-sref)                       # objects reach s >= s_ref this many times the nominal rate
            o = np.argsort(-sv); cw = np.cumsum(w[o]); v = np.zeros(mb.sum())
            v[o] = -np.log(np.minimum(np.maximum(cw, 1e-9) / max(W, 1e-9), 1.0))       # empirical: P0(S >= s)
            hi = sv >= sref; v[hi] = sv[hi] - np.log(max(c, 1e-6))
            v[~pos] = 0.0
            U[mb, k] = np.maximum(v, 0); info[(k, b)] = dict(law=law, c=float(c), p0=float(w[~pos].sum() / max(W, 1e-9)))
    return U, info

# ---------------------------------------------------------------- mixture
def _pava_increasing(v, w):
    v = list(map(float, v)); w = list(map(float, w)); idx = [[i] for i in range(len(v))]
    i = 0
    while i < len(v) - 1:
        if v[i] > v[i + 1] + 1e-12:
            tot = w[i] + w[i + 1]; v[i] = (v[i] * w[i] + v[i + 1] * w[i + 1]) / max(tot, 1e-12); w[i] = tot
            idx[i] += idx[i + 1]; del v[i + 1], w[i + 1], idx[i + 1]; i = max(i - 1, 0)
        else: i += 1
    out = np.zeros(sum(len(g) for g in idx))
    for val, g in zip(v, idx): out[g] = val
    return out

def fit(O, P, prior=None, start=None, band_q=(False, True), fixed_null=False, U0=None):
    """EM for the object mixture.
    background: every evidence u_k ~ Exp(1) (by construction of the background law, re-estimated each iteration with
    weights 1 - rho); mine: u_k ~ q_k a_k exp(-a_k u) + (1 - q_k) exp(-u) independently over k; proportion pi_b per band.
    band_q[k]: q_k is one number per band, non-decreasing with the band (resolution), else one per frame.
    prior: dict with Beta parameters for a_k, q_k ('a': [(alpha,beta),..], 'q': [...]) else weak pseudo-observations.
    returns L (posterior log-odds), params dict."""
    X = O['X']; band = O['band']; n, K = X.shape; nb = len(P['bands'])
    a = np.full(K, P['a0']); q = np.full((nb, K), P['q0']); pi = np.full(nb, 0.01)
    if start is not None: a = np.array(start['a'], float); q = np.array(start['q'], float); pi = np.array(start['pi'], float)
    nband = np.array([(band == b).sum() for b in range(nb)])
    rho = np.zeros(n); U, info = evidences(X, band, rho, P, O.get('pk'))
    if U0 is not None: U = U0
    eps = np.array(P.get('bg_eps', (0.0,) * K)); bb = np.array(P.get('bg_b', (1.0,) * K))
    def lr():
        # background density relative to Exp(1): g(u) = (1 - eps) + eps b exp((1 - b) u)  (texture + sparse compact
        # objects, eps and b pooled over the dev frames); mine: q a exp(-a u) + (1 - q) background
        qq = q[band]                                       # (n,K)
        g = (1 - eps) + eps * bb * np.exp(np.clip((1 - bb) * U, -60, 60))
        shown = np.where(U > 0, qq * a * np.exp(np.clip((1 - a) * U, -60, 60)) / g, 0.0)    # a mine that shows has u > 0
        return shown, shown + (1 - qq)
    for it in range(int(P['max_iter'])):
        shown, tot = lr(); ll = np.log(tot).sum(1); pr = pi[band]
        new = 1 / (1 + (1 - pr) / pr * np.exp(-np.clip(ll, -60, 60)))
        tau = shown / tot; w = new[:, None] * tau
        # M-step
        for k in range(K):
            if prior is not None:
                al, be = prior['a'][k]; a[k] = min(max(w[:, k].sum() + al - 1, 1e-6) / max((w[:, k] * U[:, k]).sum() + be, 1e-9), 1.0)   # Gamma(shape, rate) prior
            else:
                a[k] = min((w[:, k].sum() + P['prior_n']) / ((w[:, k] * U[:, k]).sum() + P['prior_n'] / P['a0']), 1.0)
            a[k] = max(a[k], 1e-3)
            if prior is not None: qa, qb = prior['q'][k]
            else: qa, qb = 1 + P['prior_n'] * P['q0'], 1 + P['prior_n'] * (1 - P['q0'])
            if band_q[k]:
                num = np.array([w[band == b, k].sum() for b in range(nb)]); den = np.array([new[band == b].sum() for b in range(nb)])
                qv = (num + qa - 1) / (den + qa + qb - 2); q[:, k] = np.clip(_pava_increasing(qv, den + qa + qb - 2), 0.02, 0.999)
            else:
                q[:, k] = np.clip((w[:, k].sum() + qa - 1) / (new.sum() + qa + qb - 2), 0.02, 0.999)
        # number of mines in view ~ Gamma(shape, rate) (law of the number of mine sites in view, estimated on the dev
        # frames); MAP of the Poisson intensities: total = (R + shape - 1) / (1 + rate), shared among bands as R_b
        Rb = np.array([new[band == b].sum() for b in range(nb)]); R = Rb.sum()
        lam = max(R + P['mines_shape'] - 1, 1e-3) / (1 + P['mines_rate'])
        pi = np.clip(lam * (Rb + P['band_smooth']) / (R + nb * P['band_smooth']) / np.maximum(nband, 1), 1e-6, 0.3)
        d = np.abs(new - rho).max(); rho = new
        if not fixed_null: U, info = evidences(X, band, rho, P, O.get('pk'))
        if d < P['tol'] and it > 5: break
    shown, tot = lr(); ll = np.log(tot).sum(1); pr = pi[band]
    L = ll + np.log(pr / (1 - pr))
    G = float(np.logaddexp(np.log(1 - pr), np.log(pr) + ll).sum() - np.log(1 - pr).sum())   # gain over 'no mines'
    return L, dict(a=a.copy(), q=q.copy(), pi=pi.copy(), U=U, iters=it + 1, gain=G, info=info)

def fit_two_stage(O, P, prior=None, band_q=(False, True), modes=True):
    """stage A: background law from all objects (weights 1), mixture fitted on these evidences; stage B: background
    law re-estimated ONCE with weights 1 - rho_A, mixture fitted again. No further iteration: the background law is
    not allowed to follow the mixture."""
    f = fit_modes if modes else fit
    LA, pA = f(O, P, prior, band_q=band_q, fixed_null=True)
    rhoA = 1 / (1 + np.exp(-np.clip(LA, -50, 50)))
    UB, info = evidences(O['X'], O['band'], rhoA, P, O.get('pk'))
    LB, pB = f(O, P, prior, band_q=band_q, fixed_null=True, U0=UB)
    pB['LA'] = LA; pB['stageA'] = dict(a=pA['a'], q=pA['q'], pi=pA['pi'], gain=pA['gain'])
    return LB, pB

def fit_modes(O, P, prior=None, **kw):
    """two starts (the default one, and one from 'almost no mines'); the mode with the larger gain is taken."""
    nb = len(P['bands']); K = O['X'].shape[1]
    L1, p1 = fit(O, P, prior, **kw)
    s2 = dict(a=np.full(K, 0.9), q=np.full((nb, K), 0.5), pi=np.full(nb, 1e-3))
    L2, p2 = fit(O, P, prior, start=s2, **kw)
    if p2['gain'] > p1['gain'] + 1e-6: p2['mode'] = 2; p2['gain_other'] = p1['gain']; return L2, p2
    p1['mode'] = 1; p1['gain_other'] = p2['gain']; return L1, p1

def sensor_objects(rgb, lwir, P=P2, stats_fn=None):
    V, Th = (stats_fn or B.statistics)(rgb, lwir, P)
    return build_objects({'V': V, 'Th': Th}, P)
