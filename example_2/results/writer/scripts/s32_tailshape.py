"""The eight tail shapes k by the lab's labelled estimator (lab/work/r3/tailshape.py, lines 44-63), on the candidate tables of
a run of s04: for each statistic and band, the peaks of the registered frames that lie on no mine of the lab's layout
(labels.point_labels of the lab == 0); tail = top 30 % (at least 40) of the list of the frame, positive excesses e over the
tail level; e^k exponential with one scale per frame; profile log-likelihood summed over frames, maximised on a grid of 0.01.
With a bootstrap over frames (200 resamples). The lab's modules labels.py and lab.py are used from the copies in
writer/work/repro/code (they read the lab's layout in place). The port of the estimator follows the reviewer's
writer_review/tailshape/ts_est.py. usage: s32_tailshape.py <run dir>"""
import sys, os, pickle, numpy as np
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')); sys.path.insert(0, os.path.join(ROOT, 'writer/work/repro/code'))
import lab, labels
grid = np.arange(0.5, 2.51, 0.01); run = sys.argv[1]
def prof(x):
    n = len(x)
    if n < 30: return None
    xs = np.sort(x)[::-1]; it = int(np.ceil(max(40, 0.30 * n))) - 1; it = min(max(it, 1), n - 1); e = xs[:it] - xs[it]; e0 = e[e > 0]; r0 = len(e0)
    if r0 < 10: return None
    return r0 * np.log(grid) - r0 * np.log((e0[None, :] ** grid[:, None]).sum(1) / r0) + (grid - 1) * np.log(e0).sum() - r0
Tg = lab.targets(); reg = [f for f in lab.FIDS if labels.layout('r3').registered(f)]; L = {(k, b): {} for k in range(2) for b in range(4)}
for f in reg:
    T = pickle.load(open(os.path.join(run, f + '.pkl'), 'rb'))['T']
    for k in range(2):
        for b in range(4):
            sel = (T[:, 3] == k) & (T[:, 4] == b); lb, _, _ = labels.point_labels(f, T[sel, 0], T[sel, 1], Tg[f][0], 'r3'); p = prof(T[sel, 5 + k][lb == 0])
            if p is not None: L[(k, b)][f] = p
rng = np.random.default_rng(20261129); bo = [rng.integers(0, len(reg), len(reg)) for _ in range(200)]; out = {}
print('run %s | registered frames %d' % (run, len(reg)))
for k in range(2):
    for b in range(4):
        A = L[(k, b)]; Z = np.array([A[f] if f in A else np.zeros_like(grid) for f in reg]); S = Z.sum(0); kb = np.array([grid[np.argmax(Z[i].sum(0))] for i in bo])
        out[(k, b)] = grid[np.argmax(S)]; print('%-2s band %d: k = %.2f  (lists %d, bootstrap sd %.3f, 2.5-97.5%% %.2f-%.2f)' % (('V', 'Th')[k], b, out[(k, b)], len(A), kb.std(ddof=1), *np.percentile(kb, [2.5, 97.5])))
print('tail_shape=dict(V=(%s), Th=(%s))' % (', '.join('%.2f' % out[(0, b)] for b in range(4)), ', '.join('%.2f' % out[(1, b)] for b in range(4))))
