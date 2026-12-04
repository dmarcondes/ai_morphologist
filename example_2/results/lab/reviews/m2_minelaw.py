"""Reviewer M round 2: are the two known misfits of the mixture compensating each other?
 (1) background margin: the lab's own table says the evidence of a non-mine candidate is understated beyond 2 nats
     (observed/nominal 0.59, 0.41, 0.29 at 4, 6, 8 nats). 'cal' makes the margin right on the dev frames by a fixed
     increasing map per sensor and band, v -> -ln(share of the non-mine candidates of the band with evidence >= v),
     estimated on the pooled non-mine candidates (a diagnostic that uses the labels; not an operator).
 (2) mine law: excess ~ Exp(a) (M6) against Gamma(k, a), k = 2, 3 (the best candidate of a box has a*excess with mean 1.27, sd 0.64).
python3 reviews/m2_minelaw.py VARIANT...   variants: cal k2 k3 cal_k2 cal_k3   -> /tmp/revM2/minelaw.txt"""
import sys, pickle, types, math, numpy as np, multiprocessing as mp
sys.path.insert(0, 'reviews'); sys.path.insert(0, 'work/r2/layout')
import m2_lib as ml, layout_tools as lt
SRC = open(ml.ROOT + '/operators/final/model.py').read()
def calmap():
    try: return pickle.load(open('/tmp/revM2/calmap.pkl', 'rb'))
    except Exception: pass
    preds, infos = pickle.load(open('/tmp/revM2/base_full.pkl', 'rb')); rows = []
    for f in sorted(preds):
        if not lt.registered(f): continue
        I = infos[f]; T = I['T']; B, _ = ml.targets(f); y, x = T[:, 0], T[:, 1]; inb = np.zeros(len(T), bool)
        for b in B: inb |= (y >= b[0] - 6) & (y <= b[2] + 6) & (x >= b[1] - 6) & (x <= b[3] + 6)
        nm = (~inb) & (lt.classify_points(f, T[:, :2], tol_at=0.75)['site'] < 0); rows.append(np.column_stack([T[nm, 4], I['U'][nm]]))
    R = np.concatenate(rows); G = {}
    for g in range(2):
        for b in range(4):
            v = np.sort(R[R[:, 0] == b, 1 + g]); n = len(v); pos = v[v > 0]; k = len(pos)
            surv = np.arange(k, 0, -1) / n                      # share of the band's non-mine candidates with evidence >= pos[i]
            xs = pos[:k - 9]; ys = -np.log(surv[:k - 9])       # up to the 10th largest
            sl = (ys[-1] - ys[-91]) / max(xs[-1] - xs[-91], 1e-6)   # slope over the last decade of counts (100th to 10th largest)
            G[(g, b)] = (xs, ys, max(sl, 0.2))
    pickle.dump(G, open('/tmp/revM2/calmap.pkl', 'wb')); return G
def make(name):
    s = SRC; cal = name.startswith('cal'); k = int(name[-1]) if name[-2] == 'k' else 1
    if cal:
        s = s.replace('def evidences(', 'def _evidences0(') + '''
def evidences(T, K, groups, names, P=PARAMS):
    U = _evidences0(T, K, groups, names, P); band = T[:, 4].astype(int); V = U.copy()
    for (g, b), (xs, ys, sl) in CALMAP.items():
        m = (band == b) & (U[:, g] > 0)
        if m.any():
            u = U[m, g]; V[m, g] = np.where(u > xs[-1], ys[-1] + sl * (u - xs[-1]), np.interp(u, xs, ys))
    return V
'''
    if k > 1:
        a0 = "shown = np.where(U > 0, qq * a * np.exp(np.clip((1 - a) * E + um[band], -60, 60)), 0.0)"; assert a0 in s
        s = s.replace(a0, "shown = np.where(U > 0, qq * a ** KK * np.maximum(E, 1e-9) ** (KK - 1) / GAMK * np.exp(np.clip((1 - a) * E + um[band], -60, 60)), 0.0)")
        a1 = "a[k] = min(max(max(w[:, k].sum() + sh - 1, 1e-6)"; assert a1 in s
        s = s.replace(a1, "a[k] = min(max(max(KK * w[:, k].sum() + sh - 1, 1e-6)")
    m = types.ModuleType('m2_ml_' + name); m.__dict__['KK'] = k; m.__dict__['GAMK'] = math.gamma(k); m.__dict__['CALMAP'] = calmap() if cal else None
    exec(compile(s, 'patched_' + name, 'exec'), m.__dict__)
    if k > 1: m.PARAMS['prior_a'] = tuple((sh, rt / k) for sh, rt in m.PARAMS['prior_a'])    # same shape, mean of a multiplied by k
    return m
_M = {}
def labels(f, y, x):
    B, _ = ml.targets(f); inb = np.zeros(len(y), bool)
    for b in B: inb |= (y >= b[0] - 2) & (y <= b[2] + 2) & (x >= b[1] - 2) & (x <= b[3] + 2)
    lab = np.zeros(len(y), int)
    if lt.registered(f): lab[lt.classify_points(f, np.column_stack([y, x]), tol_at=0.5)['site'] >= 0] = 1
    else: lab[:] = -1
    lab[inb] = 2; return lab
def job(args):
    name, f = args
    if name not in _M: _M[name] = make(name) if name != 'base' else ml.M
    m = _M[name]; out, info = ml.detect_from_T(ml.cache()[f]['pk'].copy(), m.PARAMS, m, full=True)
    return f, out, info['L_sensor'], labels(f, out[:, 0], out[:, 1]), info['par']['a']
def at_fa(P_, n):
    lo, hi = -8.0, 14.0
    for _ in range(30):
        mid = (lo + hi) / 2; t, _b = ml.score(P_, mid)
        if t[2] > n: lo = mid
        else: hi = mid
    t, _b = ml.score(P_, hi); return '%d/%d@%d' % (t[0], t[1], t[2])
if __name__ == '__main__':
    calmap(); ml.cache(); fs = sorted(ml.cache())
    for name in sys.argv[1:]:
        with mp.get_context('fork').Pool(3) as p: res = p.map(job, [(name, f) for f in fs], chunksize=4)
        preds = {f: o for f, o, _, _, _ in res}; sens = {f: np.column_stack([o[:, :2], s]) for f, o, s, _, _ in res}
        lines = ['%-7s final %s | sensors only %s | curve (final) %s | curve (sensors) %s | median a %s' % (name, ml.fmt(*ml.score(preds)), ml.fmt(*ml.score(sens)),
                 ' '.join(at_fa(preds, n) for n in (45, 90, 138)), ' '.join(at_fa(sens, n) for n in (45, 101)), np.round(np.median([r[4] for r in res], 0), 3).tolist())]
        for key, P_ in [('final', preds), ('sensors', sens)]:
            L = np.concatenate([P_[f][:, 2] for f in fs]); l = np.concatenate([r[3] for r in res]); p = 1 / (1 + np.exp(-np.clip(L, -50, 50))); row = []
            for lo, hi in [(0.05, 0.2), (0.2, 0.4), (0.4, 0.6), (0.6, 0.8), (0.8, 0.95), (0.95, 0.99), (0.99, 1.01)]:
                m = (l >= 0) & (p >= lo) & (p < hi); row.append('%d: %.2f->%.2f' % (m.sum(), p[m].mean() if m.any() else 0, (l[m] >= 1).mean() if m.any() else 0))
            lines.append('        reliability against physical mines (%s; n: mean posterior -> share mines): ' % key + ' | '.join(row))
        print('\n'.join(lines), flush=True); open('/tmp/revM2/minelaw.txt', 'a').write('\n'.join(lines) + '\n')
