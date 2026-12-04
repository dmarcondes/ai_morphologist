"""Reviewer M r3: the 'loc' variant of reviews/m3_bandnull.py along its threshold, at matched answers on no box, and what
its extra answers are.  -> /tmp/revM3/bandnull2.txt"""
import sys, pickle, numpy as np
sys.path.insert(0, '/lab/reviews'); import m3_lib as L, m3_bandnull as B
sys.path.insert(0, L.ROOT + '/work/r3'); import labels
C = L.cache(); out = []; res = {}
for mode in ('delivered', 'loc'):
    pf = {}; lab = {}
    for f in L.FIDS:
        y, x, Lo, Lf, b = B.infer(C[f].copy(), mode); pf[f] = np.column_stack([y, x, Lf]); lab[f] = labels.point_labels(f, y, x, L.targets(f)[0], 'r3')[0]
    res[mode] = (pf, lab)
    for thr in (0.0, 0.5, 1.0):
        t, by = L.score(pf, thr); n1 = n0 = 0
        for f in L.FIDS:
            m = pf[f][:, 2] >= thr; n1 += int(((lab[f] == 1) | (lab[f] == 3))[m].sum()); n0 += int((lab[f] == 0)[m].sum())
        out.append('%-9s thr %.2f: %s | answers on a mine without box (codes 1, 3) %d, on no mine %d' % (mode, thr, L.fmt(t, by), n1, n0))
pickle.dump(res, open(L.OUT + '/bandnull_preds.pkl', 'wb'))
def matched(pf, target):
    lo, hi = -1.0, 4.0
    for _ in range(12):
        mid = 0.5 * (lo + hi); t, _ = L.score(pf, mid)
        if t[2] > target: lo = mid
        else: hi = mid
    return hi, L.score(pf, hi)[0]
for mode in ('delivered', 'loc'):
    for tg in (142, 100):
        thr, t = matched(res[mode][0], tg); out.append('%-9s matched to %d answers on no box: thr %.2f -> %d / %d / %d (misses %d)' % (mode, tg, thr, t[0], t[1], t[2], t[0] + t[1]))
open(L.OUT + '/bandnull2.txt', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
