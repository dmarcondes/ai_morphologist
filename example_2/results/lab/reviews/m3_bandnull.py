"""Reviewer M r3: the object law has one null for all objects; the null of M depends on the band of the object.
Test of the smallest repair that keeps one pooled tail: M is centred (and scaled) within the band of the founder by the
location (and spread) of that band's BULK in the frame (quantiles 50% and 70-90% of the band's objects: background),
then the delivered object law is applied to the pooled, standardised values.
 variants: 'loc' (shift only), 'locscale' (shift and scale).   -> /tmp/revM3/bandnull.txt"""
import sys, pickle, numpy as np
sys.path.insert(0, '/lab/reviews'); import m3_lib as L
sys.path.insert(0, L.ROOT + '/work/r3'); import labels
M = L.M; P = M.PARAMS
def infer(T, mode):
    T = M.order_table(T, ['V', 'Th'], P); band = T[:, 4].astype(int); U, _ = M.evidences(T, ['V', 'Th'], P); Lc, par = M.mixture(U, band, P)
    ob, dec, owner = M.objects(T[:, :3], Lc, P['link'], T[:, 3]); Mj = ob[:, 2].copy(); b = band[dec]
    if mode != 'delivered':
        q_all = np.percentile(Mj, [70, 90]); loc0, sc0 = q_all[0], max(q_all[1] - q_all[0], 1e-6); Mn = Mj.copy()
        for k in range(4):
            m = b == k
            if m.sum() < 30: continue
            q = np.percentile(Mj[m], [70, 90]); sc = max(q[1] - q[0], 1e-6)
            Mn[m] = loc0 + (Mj[m] - q[0]) * (sc0 / sc if mode == 'locscale' else 1.0)
        Mj = Mn
    Lo, _ = M.object_posterior(Mj, P); y = T[dec, 0]; x = T[dec, 1]; r = T[dec, 2]
    Lf, d0, P1 = M.spacing(y, x, Lo, r, (512, 640), P['spacing'])
    return y, x, Lo, Lf, b
def rel(rows, key):
    A = np.concatenate(rows); A = A[A[:, 1] >= 0]; p = 1 / (1 + np.exp(-np.clip(A[:, 0], -50, 50))); mine = A[:, 1] > 0; s = []
    for lo, hi in ((0.2, 0.4), (0.4, 0.6), (0.6, 0.8), (0.8, 0.95)):
        m = (p >= lo) & (p < hi); s.append('%.2f->%.2f (%d)' % (p[m].mean(), mine[m].mean(), m.sum()) if m.sum() else '-')
    return key + ': ' + ' | '.join(s)
out = []; C = L.cache() if __name__ == "__main__" else None; base = None
for mode in (('delivered', 'loc', 'locscale') if __name__ == '__main__' else ()):
    ps = {}; pf = {}; rows = {k: [] for k in ('all', 'b0', 'b1', 'b2', 'b3')}
    for f in L.FIDS:
        y, x, Lo, Lf, b = infer(C[f].copy(), mode); ps[f] = np.column_stack([y, x, Lo]); pf[f] = np.column_stack([y, x, Lf])
        lab = labels.point_labels(f, y, x, L.targets(f)[0], 'r3')[0]; rows['all'].append(np.column_stack([Lf, lab]))
        for k in range(4): rows['b%d' % k].append(np.column_stack([Lf[b == k], lab[b == k]]))
    if base is None: base = pf
    d, sd = L.boot(base, pf); out.append('%s: sensors only %s | final %s | final minus delivered %+d +- %.1f' % (mode, L.fmt(*L.score(ps)), L.fmt(*L.score(pf)), d, sd))
    for k in rows: out.append('   reliability final, ' + rel(rows[k], k))
if __name__ == '__main__': open(L.OUT + '/bandnull.txt', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
