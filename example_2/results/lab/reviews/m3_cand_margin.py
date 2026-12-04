"""Reviewer M, round 3: the tail shapes where they act. On candidates on no mine (labels r3 code 0; registered frames),
share with evidence > t divided by exp(-t), t = 2, 4, 6, 8, per sensor and band, for k as delivered and k = 1:
 (a) level-1 evidence of own peaks (a V peak's own V evidence; a Th peak's own Th evidence);
 (b) level-2 evidence U of all candidates (the lab's margins table, work/r3/tables/calib_final5.txt).
Log-score: among values > 2, excess binned [0,1),...,[7,8),[8,inf); mean log of the probability Exp(1) gives the bin,
and the same under the observed bin shares (difference = KL in nats per value).
  python3 reviews/m3_cand_margin.py -> /tmp/revM3/cand/margins.txt"""
import os, sys
for k in ['OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS']: os.environ[k] = '1'
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, m3_lib as ML
sys.path.insert(0, ML.ROOT + '/work/r3'); import lab, labels
M = ML.M; NAMES = ['V', 'Th']; OUT = '/tmp/revM3/cand'
EDGES = np.array([0, 1, 2, 3, 4, 5, 6, 7, 8, np.inf])
def logscore(v):
    e = v[v > 2] - 2
    if len(e) == 0: return np.nan, np.nan, 0
    h = np.histogram(e, EDGES)[0] / len(e); pc = np.exp(-EDGES[:-1]) - np.exp(-EDGES[1:]); m = h > 0
    return float((h[m] * np.log(pc[m])).sum()), float((h[m] * np.log(h[m])).sum()), len(e)
def collect(P):
    C = ML.cache(); T0 = lab.targets(); A = []; B = []
    for f in lab.FIDS:
        T = M.order_table(C[f].copy(), NAMES, P); lc, _, _ = labels.point_labels(f, T[:, 0], T[:, 1], T0[f][0], 'r3')
        own = np.zeros(len(T))
        for inb, u in M._level1(T, NAMES, P): own[inb] = u[np.arange(len(u)), T[inb, 3].astype(int)]
        U, _ = M.evidences(T, NAMES, P)
        A.append(np.column_stack([own, T[:, 3], T[:, 4], lc])); B.append(np.column_stack([U, T[:, 3], T[:, 4], lc]))
    return np.concatenate(A), np.concatenate(B)
if __name__ == '__main__':
    s = []
    for nm, P in (('k delivered', ML.params()), ('k = 1', ML.params(tail_shape=dict(V=(1.0,) * 4, Th=(1.0,) * 4)))):
        A, B = collect(P)
        s.append('### %s' % nm)
        s.append('(a) level-1 own evidence, candidates on no mine: sensor band (n): t=2 4 6 8 | log-score Exp(1) / observed (n>2)')
        non = A[:, 3] == 0
        for g in range(2):
            for b in list(range(4)) + [-1]:
                m = non & (A[:, 1] == g) & ((A[:, 2] == b) if b >= 0 else True); v = A[m, 0]; ls = logscore(v)
                s.append('   %-2s band %-3s (n=%6d): ' % (NAMES[g], b if b >= 0 else 'all', m.sum()) + '  '.join('%.2f' % ((v > t).mean() / np.exp(-t)) for t in (2, 4, 6, 8)) + ' | %.3f / %.3f (%d)' % ls)
        s.append('(b) level-2 evidence U, all candidates on no mine: sensor band (n): t=2 4 6 8 | share v=0 | log-score Exp(1) / observed (n>2)')
        non = B[:, 4] == 0
        for g in range(2):
            for b in list(range(4)) + [-1]:
                m = non & ((B[:, 3] == b) if b >= 0 else True); v = B[m, g]; ls = logscore(v)
                s.append('   %-2s band %-3s (n=%6d): ' % (NAMES[g], b if b >= 0 else 'all', m.sum()) + '  '.join('%.2f' % ((v > t).mean() / np.exp(-t)) for t in (2, 4, 6, 8)) + ' | %.2f' % (v == 0).mean() + ' | %.3f / %.3f (%d)' % ls)
        print('\n'.join(s), flush=True)
    open(OUT + '/margins.txt', 'w').write('\n'.join(s) + '\n')
