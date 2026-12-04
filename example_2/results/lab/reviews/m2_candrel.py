"""Reviewer M round 2: reliability of the posterior at the level the mixture is fitted on (candidates) against the
level that is answered (objects = maximum over overlapping candidates), for the delivered fit and for the fit with the
background margin corrected ('cal' of m2_minelaw.py). Sensors only. A candidate / object is a mine if it lies in a
box (+2 px) or on a layout site without a box (0.5 AT). Registered frames."""
import sys, pickle, numpy as np, multiprocessing as mp
sys.path.insert(0, 'reviews'); sys.path.insert(0, 'work/r2/layout')
import m2_lib as ml, layout_tools as lt, m2_minelaw as mm
_M = {}
def job(args):
    name, f = args
    if name not in _M: _M[name] = mm.make(name) if name != 'base' else ml.M
    m = _M[name]; out, info = ml.detect_from_T(ml.cache()[f]['pk'].copy(), m.PARAMS, m, full=True); T = info['T']
    # members per object: candidates whose disc overlaps the object's founder disc
    ob = info['ob']; nmem = np.array([((np.hypot(T[:, 0] - o[0], T[:, 1] - o[1]) < o[3] + T[:, 2]) & (info['Lc'] > o[2] - 3)).sum() for o in ob[:400]])
    return f, info['Lc'], mm.labels(f, T[:, 0], T[:, 1]), ob[:, 2], mm.labels(f, ob[:, 0], ob[:, 1]), nmem
if __name__ == '__main__':
    ml.cache(); fs = [f for f in sorted(ml.cache()) if lt.registered(f)]; out = []
    for name in ['base', 'cal']:
        with mp.get_context('fork').Pool(3) as p: res = p.map(job, [(name, f) for f in fs], chunksize=4)
        for lvl, iL, il in [('candidates', 1, 2), ('objects (max over candidates)', 3, 4)]:
            L = np.concatenate([r[iL] for r in res]); l = np.concatenate([r[il] for r in res]); p = 1 / (1 + np.exp(-np.clip(L, -50, 50))); row = []
            for lo, hi in [(0.05, 0.2), (0.2, 0.4), (0.4, 0.6), (0.6, 0.8), (0.8, 0.95), (0.95, 0.99), (0.99, 1.01)]:
                m = (l >= 0) & (p >= lo) & (p < hi); row.append('%d: %.2f->%.2f' % (m.sum(), p[m].mean() if m.any() else 0, (l[m] >= 1).mean() if m.any() else 0))
            out.append('%-5s %-30s n: mean posterior -> share on a mine:  ' % (name, lvl) + ' | '.join(row))
        # candidates within 3 nats of the founder, for objects near the threshold
        Lo = np.concatenate([r[3][:400] for r in res]); lo_ = np.concatenate([r[4][:400] for r in res]); nm = np.concatenate([r[5] for r in res]); m = (Lo > -1) & (Lo < 1.5)
        out.append('%-5s objects with sensor log-odds in (-1, 1.5): candidates within 3 nats of the founder that overlap it: no mine: mean %.1f (n=%d); mine: mean %.1f (n=%d)' % (name, nm[m & (lo_ == 0)].mean(), (m & (lo_ == 0)).sum(), nm[m & (lo_ >= 1)].mean(), (m & (lo_ >= 1)).sum()))
        print('\n'.join(out[-3:]), flush=True)
    open('/tmp/revM2/candrel.txt', 'w').write('\n'.join(out) + '\n')
