"""Reviewer M round 2: the 2 x 2 of the two misfits of the posterior of an OBJECT.
 margin : background evidence as delivered (understated beyond 2 nats) / corrected on the dev frames ('cal', m2_minelaw.py)
 maximum: the object's log-odds is the maximum over its k overlapping candidates (delivered) / that maximum minus ln k
          (if the k candidates of a background object were independent draws, P(max > t) = k P(one > t))
Reliability of the object posterior against physical mines, and the triple. python3 reviews/m2_objmax.py"""
import sys, types, pickle, numpy as np, multiprocessing as mp
sys.path.insert(0, 'reviews'); sys.path.insert(0, 'work/r2/layout')
import m2_lib as ml, layout_tools as lt, m2_minelaw as mm
A0 = "oy[m] = y; ox[m] = x; oR[m] = r; orf[m] = r; ol[m] = lo[i]; fo[m] = i; m += 1"
A1 = "if lo[i] >= link and d[k] < orf[k]: oR[k] = max(oR[k], d[k] + r)\n                continue"
A2 = "return np.column_stack([oy[:m], ox[:m], ol[:m], oR[:m]]), fo[:m]"
def make(name):
    cal = name.startswith('cal'); s = mm.SRC
    assert A0 in s and A1 in s and A2 in s
    s = s.replace(A0, "oy[m] = y; ox[m] = x; oR[m] = r; orf[m] = r; ol[m] = lo[i]; fo[m] = i; CN[m] = 1; m += 1")
    s = s.replace(A1, "if lo[i] >= link and d[k] < orf[k]: oR[k] = max(oR[k], d[k] + r)\n                CN[k] += 1; continue")
    s = s.replace("oy = np.zeros(n); ox = np.zeros(n)", "CN = np.zeros(n); oy = np.zeros(n); ox = np.zeros(n)")
    s = s.replace(A2, "return np.column_stack([oy[:m], ox[:m], ol[:m] - (np.log(CN[:m]) if NK else 0.0), oR[:m], CN[:m]]), fo[:m]")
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
    m = types.ModuleType('m2_om_' + name); m.__dict__['NK'] = name.endswith('nk'); m.__dict__['CALMAP'] = mm.calmap() if cal else None
    exec(compile(s, 'om_' + name, 'exec'), m.__dict__); return m
_M = {}
def job(args):
    name, f = args
    if name not in _M: _M[name] = make(name)
    m = _M[name]; out, info = ml.detect_from_T(ml.cache()[f]['pk'].copy(), m.PARAMS, m, full=True)
    return f, out, info['L_sensor'], mm.labels(f, out[:, 0], out[:, 1]), info['ob'][:, 4]
if __name__ == '__main__':
    mm.calmap(); ml.cache(); fs = sorted(ml.cache())
    for name in sys.argv[1:]:
        with mp.get_context('fork').Pool(3) as p: res = p.map(job, [(name, f) for f in fs], chunksize=4)
        preds = {f: o for f, o, _, _, _ in res}; sens = {f: np.column_stack([o[:, :2], s]) for f, o, s, _, _ in res}
        lines = ['%-8s final %s | sensors only %s | curve (final) %s | curve (sensors) %s' % (name, ml.fmt(*ml.score(preds)), ml.fmt(*ml.score(sens)), ' '.join(mm.at_fa(preds, n) for n in (45, 90, 138)), ' '.join(mm.at_fa(sens, n) for n in (45, 101)))]
        for key, P_ in [('final', preds), ('sensors', sens)]:
            L = np.concatenate([P_[f][:, 2] for f in fs]); l = np.concatenate([r[3] for r in res]); cn = np.concatenate([r[4] for r in res]); p = 1 / (1 + np.exp(-np.clip(L, -50, 50))); row = []
            for lo, hi in [(0.05, 0.2), (0.2, 0.4), (0.4, 0.6), (0.6, 0.8), (0.8, 0.95), (0.95, 0.99), (0.99, 1.01)]:
                m = (l >= 0) & (p >= lo) & (p < hi); row.append('%d: %.2f->%.2f' % (m.sum(), p[m].mean() if m.any() else 0, (l[m] >= 1).mean() if m.any() else 0))
            lines.append('         reliability against physical mines (%s): ' % key + ' | '.join(row))
        m = (L > -2) & (L < 2) & (l >= 0); lines.append('         candidates per object, objects within 2 nats of the threshold: no mine median %.0f mean %.1f ; mine median %.0f mean %.1f' % (np.median(cn[m & (l == 0)]), cn[m & (l == 0)].mean(), np.median(cn[m & (l >= 1)]), cn[m & (l >= 1)].mean()))
        print('\n'.join(lines), flush=True); open('/tmp/revM2/objmax.txt', 'a').write('\n'.join(lines) + '\n')
