"""Reviewer M, reply to RESPONSE_2. Two checks on the cached candidates (m2_lib).
 (1) the two-level reliability table of my review (m2_candrel.py) with the eight sites that referee S shows to have no
     object under them removed from the labels (morning:13, 14, 15, 17, 19, 20, 23; noon:19);
 (2) the prior of q_V. Delivered: Beta(8.95, 1.02), mode 0.9975, estimated on boxes, which the annotators drew on the
     visible image. 'qflat': Beta(1, 1); 'qhalf': Beta(1, 1) with the upper clip at 0.999 kept. Triple, curve, the
     fitted q_V and the price of a candidate with no visible reading, ln(1 - q_V).
python3 reviews/m2r_checks.py -> /tmp/revM2/reply_checks.txt"""
import sys, types, pickle, numpy as np, multiprocessing as mp
sys.path.insert(0, 'reviews'); sys.path.insert(0, 'work/r2/layout')
import m2_lib as ml, layout_tools as lt, m2_minelaw as mm
GHOST = {113, 114, 115, 117, 119, 120, 123, 219}
def labels(f, y, x, tol=0.5):
    B, _ = ml.targets(f); inb = np.zeros(len(y), bool)
    for b in B: inb |= (y >= b[0] - 2) & (y <= b[2] + 2) & (x >= b[1] - 2) & (x <= b[3] + 2)
    lab = np.zeros(len(y), int)
    if lt.registered(f):
        s = lt.classify_points(f, np.column_stack([y, x]), tol_at=tol)['site']; lab[(s >= 0) & ~np.isin(s, list(GHOST))] = 1
    else: lab[:] = -1
    lab[inb] = 2; return lab
_M = {}
def make(name):
    if name == 'base': return ml.M
    if name == 'cal': return mm.make('cal')
    m = types.ModuleType('m2r_' + name); exec(compile(mm.SRC, 'm2r_' + name, 'exec'), m.__dict__)
    m.PARAMS['prior_q'] = ((1.0, 1.0), m.PARAMS['prior_q'][1]); return m
def job(args):
    name, f = args
    if name not in _M: _M[name] = make(name)
    m = _M[name]; out, info = ml.detect_from_T(ml.cache()[f]['pk'].copy(), m.PARAMS, m, full=True); T = info['T']
    return f, out, info['L_sensor'], info['Lc'], labels(f, T[:, 0], T[:, 1]), labels(f, out[:, 0], out[:, 1]), info['par']['q'][0, 0]
if __name__ == '__main__':
    mm.calmap(); ml.cache(); fs = sorted(ml.cache()); out = []; bins = [(0.05, 0.2), (0.2, 0.4), (0.4, 0.6), (0.6, 0.8), (0.8, 0.95), (0.95, 0.99), (0.99, 1.01)]
    for name in ['base', 'cal', 'qflat']:
        with mp.get_context('fork').Pool(6) as p: res = p.map(job, [(name, f) for f in fs], chunksize=4)
        preds = {r[0]: r[1] for r in res}; sens = {r[0]: np.column_stack([r[1][:, :2], r[2]]) for r in res}
        out.append('%-6s final %s | sensors only %s | curve (final) %s' % (name, ml.fmt(*ml.score(preds)), ml.fmt(*ml.score(sens)), ' '.join(mm.at_fa(preds, n) for n in (45, 90, 138))))
        for lvl, L, l in [('candidates', np.concatenate([r[3] for r in res]), np.concatenate([r[4] for r in res])), ('objects, sensors only', np.concatenate([r[2] for r in res]), np.concatenate([r[5] for r in res])), ('objects, final', np.concatenate([r[1][:, 2] for r in res]), np.concatenate([r[5] for r in res]))]:
            p_ = 1 / (1 + np.exp(-np.clip(L, -50, 50))); row = []
            for lo, hi in bins:
                m = (l >= 0) & (p_ >= lo) & (p_ < hi); row.append('%d: %.2f->%.2f' % (m.sum(), p_[m].mean() if m.any() else 0, (l[m] >= 1).mean() if m.any() else 0))
            out.append('       %-22s (ghost sites removed) n: mean posterior -> share on a mine: ' % lvl + ' | '.join(row))
        q = np.array([r[6] for r in res]); out.append('       q_V: quantiles 5/25/50/75/95 %s ; min %.3f ; price of no visible reading ln(1-q_V): median %.1f, 5%%-95%% %.1f .. %.1f' % (np.round(np.percentile(q, [5, 25, 50, 75, 95]), 4).tolist(), q.min(), np.median(np.log(1 - q)), *np.percentile(np.log(1 - q), [95, 5])))
        print('\n'.join(out[-5:]), flush=True)
    open('/tmp/revM2/reply_checks.txt', 'w').write('\n'.join(out) + '\n')
