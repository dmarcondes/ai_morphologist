"""E3 spacing, task 2b: the lab's own randomisation (work/r3/final/gate_tests.py rand_anchors: one generator
default_rng(seed) consumed over the frames in order, all anchors L >= 0 moved, 500 tries each) re-implemented on the
delivered model and cache fin3, objects in the order lab.run returns them with spacing_mode='none' (by decreasing sensor log-odds); seed 1 must give the
lab's 122 / 99 / 123; seeds 2..20 show its spread. Errors by my evaluator.
  python3 reviews/E3_spacing_labseq.py -> prints"""
import os, sys, pickle, importlib.util
import numpy as np
L_ = importlib.util.spec_from_file_location('e3lib', '/lab/reviews/E3_spacing_lib.py'); E3 = importlib.util.module_from_spec(L_); L_.loader.exec_module(E3)
M = E3.model(); P = M.PARAMS; lp = P['spacing']; SH = (512, 640)
C = E3.cache('fin3')
def job(f):
    y, x, Lo, r, _ = E3.sensor_stage(C['T'][f], C['names'], P); o = np.argsort(-Lo)     # lab.run with spacing_mode='none' sorts by the sensor log-odds
    return f, (y[o], x[o], Lo[o], r[o])
def lab_move(y, x, L, r, rng):
    A = np.nonzero(L >= 0)[0]; h = 2 * np.median(r[A]) if len(A) else 0; pts = []
    for i in A:
        for _ in range(500):
            c = rng.random(2) * [512, 640]
            if all(np.hypot(c[0] - p[0], c[1] - p[1]) >= h for p in pts): break
        pts.append(c); y[i], x[i] = c
    return y, x
def run_seed(seed):
    rng = np.random.default_rng(seed); outs = {}; p1 = []
    for f in E3.FIDS:
        y, x, L, r = D[f]; y2, x2 = lab_move(y.copy(), x.copy(), L, r, rng); Ln, d0, P1 = M.spacing(y2, x2, L, r, SH, lp)
        outs[f] = np.column_stack([y, x, Ln]); p1.append(0.0 if P1 is None else P1)
    E = E3.errors(outs); t = E3.triple(E); p1 = np.array(p1)
    return seed, t, p1.mean(), (p1 > .5).sum()
if __name__ == '__main__':
    with E3.pool(3) as p: D = dict(p.map(job, E3.FIDS, chunksize=8))
    E0 = E3.triple(E3.errors({f: np.column_stack([D[f][0], D[f][1], D[f][3] * 0 + D[f][2]]) for f in E3.FIDS})); print('no law: %d / %d / %d (sum %d)' % (*E0, E0.sum()))
    with E3.pool(3) as p: R = p.map(run_seed, range(1, 21))
    S = []
    for seed, t, m, k in R:
        print('seed %2d: %d / %d / %d (sum %d, vs no law %+d); P1 mean over 217 %.3f, >0.5 in %d' % (seed, *t, t.sum(), t.sum() - E0.sum(), m, k)); S.append(list(t) + [t.sum() - E0.sum(), m, k])
    S = np.array(S, float)
    for lab_, sl in (('seeds 1-5', slice(0, 5)), ('seeds 1-20', slice(0, 20))):
        a = S[sl]; print('%s: AP %.1f +- %.1f, AT %.1f +- %.1f, no box %.1f +- %.1f, sum vs no law %+.1f +- %.1f (min %+d, max %+d); P1 mean %.3f +- %.3f; P1>0.5 %.1f +- %.1f' % (
            lab_, a[:, 0].mean(), a[:, 0].std(ddof=1), a[:, 1].mean(), a[:, 1].std(ddof=1), a[:, 2].mean(), a[:, 2].std(ddof=1), a[:, 3].mean(), a[:, 3].std(ddof=1), a[:, 3].min(), a[:, 3].max(), a[:, 4].mean(), a[:, 4].std(ddof=1), a[:, 5].mean(), a[:, 5].std(ddof=1)))
