"""Reviewer M, reply to RESPONSE_2 (point 2.5). The price of a candidate with no visible reading is ln(1 - q_V).
Delivered: q_V at the mode of its posterior under a January prior Beta(8.95, 1.02) -> median -6.4 nats.
Flat prior, mode: q_V runs to its clip 0.999 -> -6.9 nats (m2r_checks.py qflat).
Here the PREDICTIVE value under a flat prior (rule of succession), the device of Proposition 6 applied to q:
 qpred : q_V = (W + 1) / (R + 2), W, R counted in candidates;   qpredm: the same counted in mines (c = 3.4).
Answers made with visible evidence below 2 nats, by label and session.  -> /tmp/revM2/qpred.txt"""
import sys, types, numpy as np, multiprocessing as mp
sys.path.insert(0, 'reviews'); sys.path.insert(0, 'work/r2/layout')
import m2_lib as ml, m2_minelaw as mm, m2r_checks as rc
PR = {'base': None, 'qpred': (2.0, 2.0), 'qpredm': (4.4, 4.4)}
_M = {}
def job(args):
    name, f = args
    if name not in _M:
        if PR[name] is None: _M[name] = ml.M
        else:
            m = types.ModuleType('m2r_' + name); exec(compile(mm.SRC, 'm2r_' + name, 'exec'), m.__dict__); m.PARAMS['prior_q'] = (PR[name], m.PARAMS['prior_q'][1]); _M[name] = m
    m = _M[name]; out, info = ml.detect_from_T(ml.cache()[f]['pk'].copy(), m.PARAMS, m, full=True); U = info['U'][info['founder']]
    return f, out, info['L_sensor'], rc.labels(f, out[:, 0], out[:, 1]), U, info['par']['q'][0, 0]
if __name__ == '__main__':
    ml.cache(); fs = sorted(ml.cache()); out = []
    for name in PR:
        with mp.get_context('fork').Pool(6) as p: res = p.map(job, [(name, f) for f in fs], chunksize=4)
        preds = {r[0]: r[1] for r in res}; sens = {r[0]: np.column_stack([r[1][:, :2], r[2]]) for r in res}; q = np.array([r[5] for r in res])
        out.append('%-7s final %s | sensors only %s | curve %s | ln(1-q_V) median %.1f (5%%-95%%: %.1f .. %.1f)' % (name, ml.fmt(*ml.score(preds)), ml.fmt(*ml.score(sens)), ' '.join(mm.at_fa(preds, n) for n in (45, 90, 138)), np.median(np.log(1 - q)), *np.percentile(np.log(1 - q), [95, 5])))
        for s in ['morning', 'noon', 'afternoon']:
            c = np.zeros(4, int)
            for r in res:
                if ml.session(r[0]) != s: continue
                m = (r[1][:, 2] >= 0) & (r[4][:, 0] < 2); l = r[3][m]; c += np.array([(l == 2).sum(), (l == 1).sum(), (l == 0).sum(), (l < 0).sum()])
            out.append('        answers with visible evidence < 2 nats, %-9s: in a box %d / unboxed site %d / no mine %d / unregistered %d' % (s, *c))
        print('\n'.join(out[-4:]), flush=True)
    open('/tmp/revM2/qpred.txt', 'w').write('\n'.join(out) + '\n')
