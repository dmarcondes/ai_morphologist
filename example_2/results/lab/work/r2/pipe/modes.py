"""C1 (d): the two starts of the mixture fit, frame by frame: do they reach the same fixed point; iterations; the
parameters; the frames referee M and E named.  python3 work/r2/pipe/modes.py CACHE PRIOR [k=v ...] -> tables/modes_CACHE.txt"""
import sys, json, pickle, numpy as np
sys.path.insert(0, 'work/r2/pipe'); import m3
cache = sys.argv[1]; prior = pickle.load(open(sys.argv[2], 'rb')); over = {}
for a in sys.argv[3:]:
    k, v = a.split('=', 1); over[k] = json.loads(v)
C = pickle.load(open('work/r2/cache/%s.pkl' % cache, 'rb')); P = dict(C['P']); P.update(over); out = []
def pr(s): print(s); out.append(s)
rows = []; named = ['f0164', 'f0191', 'f0192', 'f0193', 'f0194', 'f0195', 'f0196', 'f0197']
for f in sorted(C['objs']):
    O = C['objs'][f]; T = O['pk']; band = T[:, 4].astype(int); U, _ = m3.cand_evidences(O, np.ones(len(T)), P, True); K = U.shape[1]; nb = len(P['bands'])
    L1, p1 = m3.em(U, band, P, prior, None, (False, True))
    L2, p2 = m3.em(U, band, P, prior, dict(a=np.full(K, 0.9), q=np.full((nb, K), 0.5), pi=np.full(nb, 1e-3)), (False, True))
    rows.append((f, np.abs(L1 - L2).max(), p1['gain'] - p2['gain'], p1['iters'], p2['iters'], p1['a'][0], p1['a'][1], p2['a'][0], p2['a'][1], p1['lam'], p2['lam'],
                 int((L1 >= 0).sum()), int((L2 >= 0).sum()), int(((L1 >= 0) != (L2 >= 0)).sum())))
R = np.array([r[1:] for r in rows], float); same = R[:, 0] < 0.01
pr('frames: %d; the two starts end at the same fixed point (max |difference of log-odds| < 0.01) in %d' % (len(R), same.sum()))
pr('iterations: start 1 median %d, 95%% %d, max %d; start 2 median %d, 95%% %d, max %d; runs stopped by the cap of %d: %d' % (np.median(R[:, 2]), np.percentile(R[:, 2], 95), R[:, 2].max(), np.median(R[:, 3]), np.percentile(R[:, 3], 95), R[:, 3].max(), P['max_iter'], (R[:, 2:4] >= P['max_iter']).sum()))
best = np.where((R[:, 1] >= 0)[:, None], R[:, [4, 5, 8]], R[:, [6, 7, 9]])
pr('kept fit: a_V quantiles 5/50/95/max %s ; a_Th %s ; lambda %s' % (np.round(np.percentile(best[:, 0], [5, 50, 95, 100]), 3).tolist(), np.round(np.percentile(best[:, 1], [5, 50, 95, 100]), 3).tolist(), np.round(np.percentile(best[:, 2], [5, 50, 95, 100]), 1).tolist()))
pr('frames where the starts differ: frame | max dL | J1 - J2 | iters | a_V a_Th (1) | a_V a_Th (2) | lambda 1, 2 | candidates >= 0: 1, 2, differing')
for r in rows:
    if r[1] >= 0.01: pr('  %s | %.2f | %+.2f | %d %d | %.3f %.3f | %.3f %.3f | %.1f %.1f | %d %d %d' % r)
pr('named frames (kept fit): frame | a_V a_Th | lambda | candidates with log-odds >= 0')
for r in rows:
    if r[0] in named:
        k = 0 if r[2] >= 0 else 1; pr('  %s | %.3f %.3f | %.1f | %d' % (r[0], r[5 + 2 * k], r[6 + 2 * k], r[9 + k], r[11 + k]))
open('work/r2/tables/modes_%s.txt' % cache, 'w').write('\n'.join(out) + '\n')
