"""Reviewer M round 2: the cross-sensor reading window, emulated on the cached candidate tables (the full operator
takes a minute per frame on the shared machine today). A candidate's reading of the OTHER statistic becomes
max(its reading in the operator's window of r_band/3 px, the own values of the peaks of the other statistic of the same
band within HMIN px (Chebyshev)). This is a lower bound of the reading in a window of HMIN px (it sees the peaks, not
the slopes). Everything downstream unchanged: the level-2 calibration re-ranks the readings on the band's candidates.
python3 reviews/m2_window2.py HMIN ...  -> /tmp/revM2/window.txt"""
import sys, pickle, numpy as np, multiprocessing as mp
sys.path.insert(0, 'reviews'); import m2_lib as ml
def widen(T, h):
    T = T.copy()
    for b in range(4):
        hb = max(1, int(round(ml.M.PARAMS['radii'][sum(ml.M.PARAMS['bands'][b]) // 2] / 3)))
        if hb >= h: continue
        for k in (0, 1):
            me = np.nonzero((T[:, 4] == b) & (T[:, 3] == k))[0]; ot = np.nonzero((T[:, 4] == b) & (T[:, 3] == 1 - k))[0]
            if len(me) == 0 or len(ot) == 0: continue
            near = (np.abs(T[me, 0][:, None] - T[ot, 0][None]) <= h) & (np.abs(T[me, 1][:, None] - T[ot, 1][None]) <= h)
            val = np.where(near, T[ot, 5 + (1 - k)][None], -np.inf).max(1)
            T[me, 5 + (1 - k)] = np.maximum(T[me, 5 + (1 - k)], val)
    return T
def job(args):
    h, f = args; out, info = ml.detect_from_T(widen(ml.cache()[f]['pk'], h), full=True)
    return f, out, np.column_stack([out[:, :2], info['L_sensor']])
def at_fa(P_, n):
    lo, hi = -8.0, 14.0
    for _ in range(30):
        mid = (lo + hi) / 2; t, _b = ml.score(P_, mid)
        if t[2] > n: lo = mid
        else: hi = mid
    t, _b = ml.score(P_, hi); return '%d/%d@%d' % (t[0], t[1], t[2])
if __name__ == '__main__':
    ml.cache(); fs = sorted(ml.cache())
    for h in map(int, sys.argv[1:]):
        with mp.get_context('fork').Pool(3) as p: res = p.map(job, [(h, f) for f in fs], chunksize=4)
        preds = {f: o for f, o, _ in res}; sens = {f: s for f, _, s in res}; pickle.dump(preds, open('/tmp/revM2/win2_%d.pkl' % h, 'wb'))
        line = 'peaks of the other sensor within %d px: final %s | sensors only %s | curve (final) %s | curve (sensors) %s' % (h, ml.fmt(*ml.score(preds)), ml.fmt(*ml.score(sens)), ' '.join(at_fa(preds, n) for n in (45, 90, 138)), ' '.join(at_fa(sens, n) for n in (45, 101)))
        print(line, flush=True); open('/tmp/revM2/window.txt', 'a').write(line + '\n')
