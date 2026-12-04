"""Reviewer M round 2: the window in which a candidate reads the other sensor (r_band/3 = 1, 2, 3, 6 px for the four
bands) against the registration error of the two images (median 3.2-4.1 px by the lab's own measurement).
Variant: window = max(r_band/3, HMIN) px, nothing else changed (the level-2 calibration re-calibrates the readings on
the band's candidates by itself). Full operator on the 217 frames.  python3 reviews/m2_window.py HMIN ..."""
import sys, types, pickle, numpy as np, multiprocessing as mp
sys.path.insert(0, 'reviews'); import m2_lib as ml
SRC = open(ml.ROOT + '/operators/final/model.py').read()
OLD = "h = max(1, int(round(P['radii'][(a + b) // 2] / 3)))"; assert OLD in SRC
_M = {}
def job(args):
    hmin, f = args
    if hmin not in _M:
        m = types.ModuleType('m2_win_%d' % hmin); exec(compile(SRC.replace(OLD, "h = max(%d, int(round(P['radii'][(a + b) // 2] / 3)))" % hmin), 'win', 'exec'), m.__dict__); _M[hmin] = m
    rgb = np.load(ml.ROOT + '/data/%s/rgb.npy' % f); lw = np.load(ml.ROOT + '/data/%s/lwir.npy' % f)
    out, info = _M[hmin].detect(rgb, lw, _M[hmin].PARAMS, True)
    return f, out, np.column_stack([out[:, :2], info['L_sensor']])
def at_fa(P_, n):
    lo, hi = -8.0, 14.0
    for _ in range(30):
        mid = (lo + hi) / 2; t, _b = ml.score(P_, mid)
        if t[2] > n: lo = mid
        else: hi = mid
    t, _b = ml.score(P_, hi); return '%d/%d@%d' % (t[0], t[1], t[2])
if __name__ == '__main__':
    import os; fs = sorted(os.listdir(ml.ROOT + '/data'))
    for hmin in map(int, sys.argv[1:]):
        with mp.get_context('fork').Pool(3) as p: res = p.map(job, [(hmin, f) for f in fs], chunksize=2)
        preds = {f: o for f, o, _ in res}; sens = {f: s for f, _, s in res}; pickle.dump(preds, open('/tmp/revM2/win_%d.pkl' % hmin, 'wb'))
        line = 'window >= %d px: final %s | sensors only %s | curve (final) %s | curve (sensors) %s' % (hmin, ml.fmt(*ml.score(preds)), ml.fmt(*ml.score(sens)), ' '.join(at_fa(preds, n) for n in (45, 90, 138)), ' '.join(at_fa(sens, n) for n in (45, 101)))
        print(line, flush=True); open('/tmp/revM2/window.txt', 'a').write(line + '\n')
