"""The dev-estimated parameters of the model as functions of a set of frames (same estimators as hyper3.py and
hyper_layout.py, which print the tables): used for the leave-one-session-out check (loso.py) and by the final
constants script."""
import sys, numpy as np
sys.path.insert(0, 'work/r2/pipe'); import layout
def _ml(u, um, iters=200):
    a = 0.2; q = 0.8; e = np.maximum(u - um, 0)
    for _ in range(iters):
        sh = np.where(u > 0, q * a * np.exp((1 - a) * e + um), 0.0); tau = sh / (sh + 1 - q)
        a = min(max(tau.sum() / max((tau * e).sum(), 1e-9), 1e-3), 1.0); q = min(max(tau.mean(), 0.02), 0.999)
    return a, q
def prior_from(res, lab, fids):
    K = next(iter(res.values()))['U'].shape[1]; rows = []
    for f in fids:
        m = lab[f] == 2
        if m.sum() < 4: continue
        U = res[f]['U'][m]; um = res[f]['par'].get('um'); UM = um[res[f]['band'][m]] if um is not None else np.zeros_like(U)
        rows.append([m.sum()] + [v for k in range(K) for v in _ml(U[:, k], UM[:, k])])
    R = np.array(rows, float); w = R[:, 0]; prior = {'a': [], 'q': []}
    for k in range(K):
        for j, nm in [(1 + 2 * k, 'a'), (2 + 2 * k, 'q')]:
            mu = np.average(R[:, j], weights=w); sd = np.sqrt(np.average((R[:, j] - mu) ** 2, weights=w))
            if nm == 'a': prior['a'].append(((mu / sd) ** 2, mu / sd ** 2))
            else: kk = max(mu * (1 - mu) / max(sd ** 2, 1e-6) - 1, 1.0); prior['q'].append((1 + mu * kk, 1 + (1 - mu) * kk))
    return prior
def layout_from(res, fids):
    rows = []
    for f in fids:
        r = res[f]; A = np.nonzero(r['L'] >= 0)[0]
        if len(A) < layout.LP['min_anchors']: continue
        u = layout.unit(np.column_stack([r['y'][A], r['x'][A]]))
        if u is None: continue
        d0 = u[0]; B = np.load('data/%s/frame_target.npz' % f, allow_pickle=True)['boxes'].astype(float); ay = r['y'][A]; ax = r['x'][A]
        for b in B:
            cy = (b[0] + b[2]) / 2; cx = (b[1] + b[3]) / 2; inbox = (ay >= b[0] - 2) & (ay <= b[2] + 2) & (ax >= b[1] - 2) & (ax <= b[3] + 2)
            d = np.hypot(ay - cy, ax - cx); d[inbox] = np.inf; rows.append((bool(inbox.any()), d.min() / d0))
    R = np.array(rows, float); lr = np.log(R[:, 1]); out = {}
    for nm, sel in (('miss', R[:, 0] == 0), ('ans', R[:, 0] == 1)):
        m = float(np.median(lr[sel])); s = float(1.4826 * np.median(np.abs(lr[sel] - m))); out[nm] = dict(m=m, sigma=s, eta=float((np.abs(lr[sel] - m) > 3 * s).mean()))
    return out
