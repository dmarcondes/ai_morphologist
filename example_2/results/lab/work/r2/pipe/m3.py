"""Round-2 pipeline, object level (development version).

peaks of every statistic and band  ->  objects (merged by body overlap, before any fit)
each peak carries a reading of every statistic in its own band; each reading is expressed under the background law
of the peaks of that statistic and band; an object takes the readings of its best member; the object-level law of
each evidence is calibrated on the objects; a zero-inflated two-population mixture gives the posterior.
"""
import os, sys, importlib.util
import numpy as np
from scipy import ndimage as ndi

_HERE = os.path.dirname(os.path.abspath(__file__))
def _load(path, name):
    spec = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m; spec.loader.exec_module(m); return m
B = _load(os.path.join(_HERE, '..', '..', '..', 'operators', 'round1', 'model.py'), 'r1_model_m3')

P3 = dict(B.PARAMS)
P3.update(dict(
    link_s=3.0,            # a concentric member extends an object if its provisional strength is >= 3 nats (5%)
    tail_frac=0.30, tail_min=40, tail_keep=0.7,   # tail of a background law: top 30% (>= 40 values), scale by censored ML (largest 30% of the excesses censored)
    tail_k=None,           # pooled Weibull shape of the tails, per statistic (None: exponential)
    s_ref=2.0,             # level above which the object-level calibration is a constant shift
    q0=0.8, a0=0.3, prior_n=2.0,
    mines_shape=5.39, mines_rate=0.399, band_smooth=0.25,   # Gamma law of the number of mine sites in view
    bg_eps=None, bg_b=None,                                 # sparse second component of the background (per statistic)
    max_iter=300, tol=1e-4,
))

# ---------------------------------------------------------------- background law of a list of values
def fit_law(x, w, P, kshape=1.0):
    n = len(x)
    if n < 5: return None
    o = np.argsort(-x); xs = x[o]; ws = w[o]; W = ws.sum()
    if W <= 1e-9: return None
    cw = np.cumsum(ws); m_target = max(P['tail_min'], P['tail_frac'] * W)
    it = int(np.searchsorted(cw, m_target)); it = min(max(it, 1), n - 1); t = xs[it]; mw = cw[it - 1]
    exc = np.maximum(xs[:it] - t, 0) ** kshape
    # a list whose tail is tied (a flat or saturated image) certifies nothing: no evidence from it
    if len(np.unique(np.round(xs[:it], 6))) < max(5, 0.2 * it) or xs[0] - t < 1e-6: return None
    ea = exc[::-1]; wa = ws[:it][::-1]; ca = np.cumsum(wa)
    kk = int(np.searchsorted(ca, P['tail_keep'] * mw)); kk = min(max(kk, 0), it - 1)
    theta = float(((wa[:kk + 1] * ea[:kk + 1]).sum() + (mw - ca[kk]) * ea[kk]) / max(ca[kk], 1e-9))
    Sb = np.minimum(cw / W, 1.0)
    # predictive tail (1 + e/S)^(-r): r = number of uncensored excesses, S = r * theta (total time on test).
    # P['pred_r'] False reproduces the earlier runs, which used the whole tail count m in place of r.
    r_ = float(ca[kk]) if P.get('pred_r') else float(max(mw, 1.0))
    return dict(xa=xs[::-1].copy(), ub=(-np.log(np.maximum(Sb, 1.0 / (W + 1.0))))[::-1].copy(), t=float(t),
                m=float(max(mw, 1.0)), r=r_, se=float(max(theta * r_, 1e-9)), W=float(W), k=kshape)

def apply_law(law, x):
    if law is None: return np.zeros(len(x))
    ub = np.interp(x, law['xa'], law['ub'], left=0.0)
    e = np.maximum(x - law['t'], 0)
    ut = -np.log(law['m'] / law['W']) + law.get('r', law['m']) * np.log1p(e ** law['k'] / law['se'])
    u = np.where(x > law['t'], np.maximum(ut, ub), ub)
    return np.where(x < law['xa'][0], 0.0, u)

# ---------------------------------------------------------------- peaks and objects
def peak_table(fields, P):
    """rows: y, x, r, statistic, band, then one reading per statistic: the maximum of that statistic over the radii
    of the peak's band within r_band/3 of the peak (for the peak's own statistic: its own value)."""
    K = len(fields); names = list(fields); rows = []
    for bi, (a, b) in enumerate(P['bands']):
        h = max(1, int(round(P['radii'][(a + b) // 2] / 3)))
        M = [fields[n_][a:b].max(0) for n_ in names]; F = [ndi.maximum_filter(m_, 2 * h + 1) for m_ in M]
        for k in range(K):
            p = B.peaks(fields[names[k]][a:b], P['radii'][a:b], P['peak_max'])
            if len(p) == 0: continue
            yi = p[:, 0].astype(int); xi = p[:, 1].astype(int)
            R_ = np.column_stack([F[j][yi, xi] if j != k else M[k][yi, xi] for j in range(K)])
            rows.append(np.column_stack([p, np.full(len(p), k), np.full(len(p), bi), R_]))
    return np.concatenate(rows)

def build_objects(fields, P):
    T = peak_table(fields, P); K = len(fields); n = len(T); nb = len(P['bands'])
    # provisional strength of each peak in its own list
    s = np.zeros(n)
    for k in range(K):
        for b in range(nb):
            sel = (T[:, 3] == k) & (T[:, 4] == b)
            if sel.sum() >= 5: s[sel] = apply_law(fit_law(T[sel, 5 + k], np.ones(sel.sum()), P), T[sel, 5 + k])
    o = np.lexsort((-T[:, 2], -s)); T = T[o]; s = s[o]
    oy = np.zeros(n); ox = np.zeros(n); orr = np.zeros(n); oR = np.zeros(n); owner = np.zeros(n, int); m = 0
    for i in range(n):
        y, x, r = T[i, :3]
        if m:
            d = np.hypot(oy[:m] - y, ox[:m] - x); hit = np.nonzero(d < oR[:m] + r)[0]
            if len(hit):
                j = hit[np.argmin(d[hit])]; owner[i] = j
                if s[i] >= P['link_s'] and d[j] < orr[j]: oR[j] = max(oR[j], d[j] + r)
                continue
        oy[m] = y; ox[m] = x; orr[m] = r; oR[m] = r; owner[i] = m; m += 1
    return dict(pk=T, owner=owner, n=m, fy=oy[:m], fx=ox[:m], fr=orr[:m], R=oR[:m], K=K, names=list(fields))

def evidences(O, rho, P):
    """per peak: u_k = evidence of its reading of statistic k under the law of the peaks of statistic k in its band
    (weights 1 - rho of the owner); per object: the member with the largest sum of evidences; then, band by band of
    the objects, each evidence is calibrated on the objects: v = -ln P0(S >= s) (empirical below s_ref, s + constant
    above). returns U (objects x K), best (index of the chosen peak per object), band, info"""
    T = O['pk']; K = O['K']; n = len(T); nb = len(P['bands']); owner = O['owner']; m = O['n']
    tk = P['tail_k'] or (1.0,) * K; w = 1 - rho[owner]; u = np.zeros((n, K)); laws = {}
    for b in range(nb):
        inb = T[:, 4] == b
        for k in range(K):
            sel = inb & (T[:, 3] == k)
            law = fit_law(T[sel, 5 + k], w[sel], P, tk[k]) if sel.sum() >= 5 else None
            laws[(k, b)] = law; u[inb, k] = apply_law(law, T[inb, 5 + k])
    mode = P.get('obj_ev', 'bestsum')
    if mode == 'bestsum':      # readings of the member with the largest sum of evidences
        tot = u.sum(1); order = np.lexsort((-tot, owner)); first = np.concatenate([[True], owner[order][1:] != owner[order][:-1]])
        best = np.zeros(m, int); best[owner[order][first]] = order[first]
        S = u[best]
    else:                      # 'ownpeaks': for each statistic, the strongest member that is a peak OF THAT STATISTIC (0 if none)
        own = u[np.arange(n), T[:, 3].astype(int)]; S = np.zeros((m, K)); best = np.zeros(m, int); bs = np.full(m, -1.0)
        for k in range(K):
            sel = np.nonzero(T[:, 3] == k)[0]
            np.maximum.at(S[:, k], owner[sel], own[sel])
        # position and band: the strongest visible member if the object has one, else its strongest member
        pref = own + np.where(T[:, 3] == 0, 1e3, 0.0)
        order = np.lexsort((-pref, owner)); first = np.concatenate([[True], owner[order][1:] != owner[order][:-1]])
        best[owner[order][first]] = order[first]
    band = T[best, 4].astype(int); U = np.zeros((m, K)); wo = 1 - rho; info = {}
    for b in range(nb):
        mb = band == b
        if mb.sum() < 5: continue
        W = wo[mb].sum()
        for k in range(K):
            sv = S[mb, k]; ww = wo[mb]; oo = np.argsort(-sv); cw = np.cumsum(ww[oo]); v = np.zeros(mb.sum())
            v[oo] = -np.log(np.minimum(np.maximum(cw, 1e-9) / max(W, 1e-9), 1.0))
            c = max(ww[sv >= P['s_ref']].sum(), 1e-9) / max(W, 1e-9) / np.exp(-P['s_ref'])
            hi = sv >= P['s_ref']; v[hi] = sv[hi] - np.log(max(c, 1e-6)); v[sv <= 0] = 0.0
            U[mb, k] = np.maximum(v, 0); info[(k, b)] = dict(c=float(c), p0=float(ww[sv <= 0].sum() / max(W, 1e-9)))
    return U, best, band, info

# ---------------------------------------------------------------- mixture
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

def em(U, band, P, prior=None, start=None, band_q=None, piw=None):
    """background: u_k ~ Exp(1) with an atom at 0 (+ optional sparse heavy component); mine: with probability q_k it
    shows in sensor k (u_k > 0, Exp(a_k)), else it is silent there (background law). pi_b from the Gamma law of the
    number of mines in view. returns L, params"""
    n, K = U.shape; nb = len(P['bands']); band_q = band_q or (False,) * K
    a = np.full(K, P['a0']); q = np.full((nb, K), P['q0']); pi = np.full(nb, 0.01)
    if start is not None: a = np.array(start['a'], float); q = np.array(start['q'], float); pi = np.array(start['pi'], float)
    nband = np.array([(band == b).sum() for b in range(nb)])
    eps = np.array(P['bg_eps'] or (0.0,) * K); bb = np.array(P['bg_b'] or (1.0,) * K)
    g = (1 - eps) + eps * bb * np.exp(np.clip((1 - bb) * U, -60, 60))
    # the positive evidences of a band start at u_min = -ln(1 - p0) (p0: share of the band's candidates with u = 0);
    # a mine that shows has u - u_min ~ Exp(a): density ratio to the background a exp((1 - a) u + a u_min)
    um = np.zeros((nb, K))
    if P.get('norm_shown'):
        for b in range(nb):
            if nband[b]: um[b] = -np.log(np.maximum((U[band == b] > 0).mean(0), 1e-6))
    E = np.maximum(U - um[band], 0.0)
    def lr():
        qq = q[band]
        shown = np.where(U > 0, qq * a * np.exp(np.clip((1 - a) * E + um[band], -60, 60)) / g, 0.0)
        return shown, shown + (1 - qq)
    rho = np.zeros(n); lam = float((pi[band]).sum())
    # piw (size law): the share of the expected number of mines that falls on each candidate; then only lambda is free
    prior_of = (lambda: pi[band]) if piw is None else (lambda: np.clip(lam * piw, 1e-6, 0.3))
    for it in range(int(P['max_iter'])):
        shown, tot = lr(); ll = np.log(tot).sum(1); pr = prior_of()
        new = 1 / (1 + (1 - pr) / pr * np.exp(-np.clip(ll, -60, 60))); tau = shown / tot; w = new[:, None] * tau
        for k in range(K):
            if prior is not None: sh, rt = prior['a'][k]; a[k] = max(w[:, k].sum() + sh - 1, 1e-6) / max((w[:, k] * E[:, k]).sum() + rt, 1e-9)
            else: a[k] = (w[:, k].sum() + P['prior_n']) / ((w[:, k] * E[:, k]).sum() + P['prior_n'] / P['a0'])
            a[k] = min(max(a[k], 1e-3), 1.0)
            qa, qb = prior['q'][k] if prior is not None else (1 + P['prior_n'] * P['q0'], 1 + P['prior_n'] * (1 - P['q0']))
            if band_q[k]:
                num = np.array([w[band == b, k].sum() for b in range(nb)]); den = np.array([new[band == b].sum() for b in range(nb)])
                q[:, k] = np.clip(_pava_increasing((num + qa - 1) / (den + qa + qb - 2), den + qa + qb - 2), 0.02, 0.999)
            else: q[:, k] = np.clip((w[:, k].sum() + qa - 1) / (new.sum() + qa + qb - 2), 0.02, 0.999)
        Rb = np.array([new[band == b].sum() for b in range(nb)]); R = Rb.sum()
        lam = max(R + P['mines_shape'] - 1, 1e-3) / (1 + P['mines_rate'])
        pi = np.clip(lam * (Rb + P['band_smooth']) / (R + nb * P['band_smooth']) / np.maximum(nband, 1), 1e-6, 0.3)
        d = np.abs(new - rho).max(); rho = new
        if d < P['tol'] and it > 5: break
    shown, tot = lr(); ll = np.log(tot).sum(1); pr = prior_of()
    L = ll + np.log(pr / (1 - pr))
    gain = float(np.logaddexp(np.log(1 - pr), np.log(pr) + ll).sum() - np.log(1 - pr).sum())
    if P.get('map_obj') and prior is not None:
        # the objective the iteration climbs: log-likelihood of the candidates (relative to 'all background') + log priors
        J = float(np.logaddexp(np.log(1 - pr), np.log(pr) + ll).sum())
        for k in range(K):
            sh, rt = prior['a'][k]; qa, qb = prior['q'][k]; J += (sh - 1) * np.log(a[k]) - rt * a[k]
            qs = q[:, k] if band_q[k] else q[:1, k]; J += float(((qa - 1) * np.log(qs) + (qb - 1) * np.log(1 - qs)).sum())
        J += (P['mines_shape'] - 1) * np.log(max(lam, 1e-9)) - P['mines_rate'] * lam
        if piw is None: J += P['band_smooth'] * float(np.log(np.maximum(pi * np.maximum(nband, 1) / max(lam, 1e-9), 1e-12)).sum())
        gain = J
    return L, dict(a=a.copy(), q=q.copy(), pi=pi.copy(), iters=it + 1, gain=gain, um=um, lam=float(lam))

def em_modes(U, band, P, prior=None, band_q=None, piw=None):
    nb = len(P['bands']); K = U.shape[1]
    L1, p1 = em(U, band, P, prior, None, band_q, piw)
    L2, p2 = em(U, band, P, prior, dict(a=np.full(K, 0.9), q=np.full((nb, K), 0.5), pi=np.full(nb, 1e-3)), band_q, piw)
    if p2['gain'] > p1['gain'] + 1e-6: p2['mode'] = 2; p2['gain_other'] = p1['gain']; return L2, p2
    p1['mode'] = 1; p1['gain_other'] = p2['gain']; return L1, p1

def fit(O, P, prior=None, band_q=None, stages=2):
    """stage A: background laws from all peaks and objects (weights 1); stage B: laws re-estimated once with weights
    1 - rho_A. returns objects (y, x, r, band), U, L, params"""
    rho = np.zeros(O['n']); out = None
    for st in range(stages):
        U, best, band, info = evidences(O, rho, P)
        L, par = em_modes(U, band, P, prior, band_q)
        rho = 1 / (1 + np.exp(-np.clip(L, -50, 50)))
    T = O['pk']
    return dict(y=T[best, 0], x=T[best, 1], r=T[best, 2], band=band, U=U, L=L, best=best, par=par, R=O['R'], fy=O['fy'], fx=O['fx'])

def default_fields(rgb, lwir, P):
    V, Th = B.statistics(rgb, lwir, P); return {'V': V, 'Th': Th}

def sensor_objects(rgb, lwir, P=P3, stats_fn=None):
    return build_objects((stats_fn or default_fields)(rgb, lwir, P), P)

# ======================================================================= candidate-level fit (composite likelihood)
def objects_by_score(c, lo, link, tie=None):
    """founder rule of round 1 (decreasing score; a candidate whose disc overlaps the extent of an object joins it;
    extents grow through members centred inside the founder's disc with score >= link). returns objects (y,x,L,R),
    owner (object index of every candidate), founder (candidate index of every object)"""
    o = np.argsort(-lo) if tie is None else np.lexsort((np.arange(len(lo)), tie, -lo)); n = len(o)   # tie: equal log-odds -> smaller key first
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
    return np.column_stack([oy[:m], ox[:m], ol[:m], oR[:m]]), owner, fo[:m]

def cand_evidences(O, w, P, level2=True):
    """evidence of every candidate (peak) for every GROUP of statistics. Each statistic is read in the candidate's
    band and expressed under the law of the peaks of that statistic and band (weights w). The statistics of a group
    are alternatives (several signatures of one sensor): the group keeps the largest. level2: each group evidence is
    then calibrated on the candidates of the band (v = -ln P0(S >= s): empirical below s_ref, s + constant above;
    0 stays 0), which also absorbs the maximum over alternatives."""
    T = O['pk']; K = O['K']; n = len(T); nb = len(P['bands']); names = O.get('names') or ['V', 'Th'][:K]
    groups = P.get('groups') or [[nm] for nm in names]; gidx = [[names.index(nm) for nm in g if nm in names] for g in groups]
    tk = P['tail_k'] or (1.0,) * K; u = np.zeros((n, K)); G = np.zeros((n, len(groups))); info = {}
    for b in range(nb):
        inb = T[:, 4] == b
        if inb.sum() < 5: continue
        wb = w[inb]; W = wb.sum()
        for k in range(K):
            sel = inb & (T[:, 3] == k)
            law = fit_law(T[sel, 5 + k], w[sel], P, tk[k]) if sel.sum() >= 5 else None
            u[inb, k] = apply_law(law, T[inb, 5 + k])
        for gi, mem in enumerate(gidx):
            sv = u[inb][:, mem].max(1) if mem else np.zeros(inb.sum())
            if level2:
                oo = np.argsort(-sv); cw = np.cumsum(wb[oo]); v = np.zeros(inb.sum())
                v[oo] = -np.log(np.minimum(np.maximum(cw, 1e-9) / max(W, 1e-9), 1.0))
                c = max(wb[sv >= P['s_ref']].sum(), 1e-9) / max(W, 1e-9) / np.exp(-P['s_ref'])
                hi = sv >= P['s_ref']; v[hi] = sv[hi] - np.log(max(c, 1e-6)); v[sv <= 0] = 0.0; sv = np.maximum(v, 0)
                info[(gi, b)] = float(c)
            G[inb, gi] = sv
    return G, dict(c=info, u=u)

def fit_cand(O, P, prior=None, band_q=None, stages=2, level2=True, modes=True):
    """composite-likelihood fit on candidates; the background laws are estimated with weights 1 (stage A) and then
    once more with weights 1 - rho of the object each candidate belongs to (stage B)."""
    T = O['pk']; n = len(T); band = T[:, 4].astype(int); w = np.ones(n)
    if band_q is None: G_ = len(P.get('groups') or O.get('names') or [0, 0]); band_q = tuple([False] + [True] * (G_ - 1))
    for st in range(stages):
        U, info = cand_evidences(O, w, P, level2)
        L, par = em_modes(U, band, P, prior, band_q) if modes else em(U, band, P, prior, None, band_q)
        ob, owner, founder = objects_by_score(T[:, :3], L, P.get('link', -2.0), T[:, 3] if P.get('tie_v') else None)
        w = 1 - 1 / (1 + np.exp(-np.clip(ob[owner, 2], -50, 50)))
    return dict(y=ob[:, 0], x=ob[:, 1], L=ob[:, 2], R=ob[:, 3], r=T[founder, 2], band=band[founder], U=U[founder], par=par,
                cand=dict(U=U, L=L, owner=owner, founder=founder), info=info)

# ======================================================================= end to end (development operator)
def detect(rgb, lwir, cfg):
    """cfg: dict(P=overrides, prior=dict or None, stats_fn=callable or None, stages=1, level2=True, post=callable or None)
    returns rows y, x, score"""
    P = dict(P3); P.update(cfg.get('P') or {})
    O = sensor_objects(rgb, lwir, P, cfg.get('stats_fn'))
    K = len(P.get('groups') or O['names'])
    bq = cfg.get('band_q') or tuple([False] + [True] * (K - 1))
    res = fit_cand(O, P, cfg.get('prior'), bq, cfg.get('stages', 1), cfg.get('level2', True))
    if cfg.get('post'): res = cfg['post'](res, O, P, rgb.shape[:2])
    return np.column_stack([res['y'], res['x'], res['L']]), res
