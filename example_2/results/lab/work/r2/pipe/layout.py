"""C5: the layout as a spacing law (post-processing of the objects of one frame).

anchors      = objects the sensors answer (L >= 0);  d0 = median nearest-neighbour distance among the anchors (the
               frame's own unit of length);  the law is used only with >= 4 anchors whose nearest-neighbour distances
               are regular (coefficient of variation < cv_max; random points give about 0.5).
mine         : rho = (distance to the nearest anchor other than itself) / d0  ~  (1 - eta) LogNormal(m, sigma) + eta * background
background   : rho of a point uniform over the frame (the area law of the frame for this set of anchors)
evidence     = ln [ density under mine / density under background ] of rho, added to the sensor log-odds.
growth       : objects that reach L >= 0 become anchors (positions only; d0, m, sigma, eta stay), until nothing changes.
m, sigma, eta are dimensionless parameters of the layout, estimated on the dev frames (hyper_layout below)."""
import numpy as np
LP = dict(miss=dict(m=-0.16, sigma=0.30, eta=0.1), ans=dict(m=0.0, sigma=0.15, eta=0.07), demote=True,
          cv_max=0.5, min_anchors=4, grid=4, bin=0.1, max_iter=6)

def _nn(pts):
    d = np.hypot(pts[:, 0][:, None] - pts[:, 0][None], pts[:, 1][:, None] - pts[:, 1][None]); np.fill_diagonal(d, np.inf)
    return d.min(1)

def unit(pts, lp=LP):
    """d0 and regularity of a set of anchors; None if the law does not apply"""
    if len(pts) < lp['min_anchors']: return None
    nn = _nn(pts); d0 = float(np.median(nn)); cv = float(nn.std() / max(nn.mean(), 1e-9))
    if cv >= lp['cv_max'] or d0 <= 0: return None
    return d0, cv

def evidence(y, x, anchors_idx, d0, shape, lp=LP, sensor=None):
    """ln LR of every object given the anchors (leave-one-out for the anchors themselves)"""
    H, W = shape; A = np.column_stack([y[anchors_idx], x[anchors_idx]]); n = len(y)
    if sensor is None: sensor = np.zeros(n, bool); sensor[anchors_idx] = True
    g = lp['grid']; gy, gx = np.mgrid[g // 2:H:g, g // 2:W:g]; gy = gy.ravel(); gx = gx.ravel()
    dg = np.hypot(gy[:, None] - A[:, 0][None], gx[:, None] - A[:, 1][None])
    o = np.argsort(dg, 1)[:, :2]; d1 = np.take_along_axis(dg, o[:, :1], 1)[:, 0]; d2 = np.take_along_axis(dg, o[:, 1:2], 1)[:, 0]; first = o[:, 0]
    do = np.hypot(y[:, None] - A[:, 0][None], x[:, None] - A[:, 1][None])
    edges = np.arange(0, max(dg.max() / d0, 4.0) + 2 * lp['bin'], lp['bin'])
    def bg_density(dist):
        h, _ = np.histogram(dist / d0, bins=edges); h = np.convolve(h.astype(float), [0.25, 0.5, 0.25], mode='same')
        return (h + 0.5) / (h.sum() + 0.5 * len(h)) / lp['bin']
    f_all = bg_density(d1); out = np.zeros(n); amap = {a: j for j, a in enumerate(anchors_idx)}
    def ln_lr(rho, fb, law):
        j = np.clip((rho / lp['bin']).astype(int), 0, len(fb) - 1); b = fb[j]
        ln_ = np.exp(-0.5 * ((np.log(np.maximum(rho, 1e-6)) - law['m']) / law['sigma']) ** 2) / (np.maximum(rho, 1e-6) * law['sigma'] * np.sqrt(2 * np.pi))
        return np.log(((1 - law['eta']) * ln_ + law['eta'] * b) / b)
    non = np.array([i not in amap for i in range(n)])
    for law, sel in ((lp['miss'], non & ~sensor), (lp['ans'], non & sensor)):   # the law follows what the SENSORS said of the object
        if sel.any(): out[sel] = ln_lr(do[sel].min(1) / d0, f_all, law)
    for i, j in amap.items():                                   # a member of the anchor set: nearest OTHER anchor; background law without it
        dd = do[i].copy(); dd[j] = np.inf
        fb = bg_density(np.where(first == j, d2, d1))
        law = lp['ans'] if sensor[i] else lp['miss']            # the law follows what the SENSORS said of the object
        if sensor[i] and not lp.get('demote', True): continue
        out[i] = ln_lr(np.array([dd.min() / d0]), fb, law)[0]
    return out

def apply(y, x, L, shape, lp=LP, grow=True):
    """returns the updated log-odds and a dict of diagnostics"""
    A = np.nonzero(L >= 0)[0]; u = unit(np.column_stack([y[A], x[A]]), lp)
    if u is None: return L.copy(), dict(applied=False, n_anchors=len(A))
    d0, cv = u; Ln = L.copy(); sensor = L >= 0
    for it in range(lp['max_iter'] if grow else 1):
        ev = evidence(y, x, A, d0, shape, lp, sensor); Ln = L + ev
        A2 = np.nonzero(Ln >= 0)[0]
        if len(A2) < 2 or set(A2) == set(A): A = A2 if len(A2) >= 2 else A; break
        A = A2
    return Ln, dict(applied=True, n_anchors=len(np.nonzero(L >= 0)[0]), n_final=int((Ln >= 0).sum()), d0=d0, cv=cv, iters=it + 1)

def post(res, O, P, shape):
    """post-processing hook of m3.detect"""
    lp = dict(LP); lp.update(P.get('layout') or {})
    Ln, info = apply(res['y'], res['x'], res['L'], shape, lp, P.get('layout_grow', True))
    res = dict(res); res['L_sensor'] = res['L']; res['L'] = Ln; res['layout'] = info
    return res
