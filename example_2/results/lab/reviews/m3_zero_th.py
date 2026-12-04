"""Reviewer M r3: share of boxes whose deciding object has a thermal (visible) evidence of exactly 0, found against missed,
by half-size of the box. Uses /tmp/revM3/base_full.pkl (reviews/m3_collapse.py). -> /tmp/revM3/zero_th.txt"""
import sys, pickle, numpy as np
sys.path.insert(0, '/lab/reviews'); import m3_lib as L
preds, infos = pickle.load(open(L.OUT + '/base_full.pkl', 'rb')); rows = []
for f in L.FIDS:
    B, cl = L.targets(f); p = preds[f]; i = infos[f]; U = i['U'][i['decider']]; y, x, Lf = p[:, 0], p[:, 1], p[:, 2]
    for b, c in zip(B, cl):
        m = (y >= b[0] - 2) & (y <= b[2] + 2) & (x >= b[1] - 2) & (x <= b[3] + 2)
        if not m.any(): rows.append((0.25 * (b[2] - b[0] + b[3] - b[1]), 0, np.nan, np.nan, L.SE.index(L.session(f)), c.startswith('ap'))); continue
        j = np.nonzero(m)[0][np.argmax(Lf[m])]
        rows.append((0.25 * (b[2] - b[0] + b[3] - b[1]), int(Lf[j] >= 0), U[j, 0], U[j, 1], L.SE.index(L.session(f)), c.startswith('ap')))
R = np.array(rows, float); out = []
out.append('boxes %d ; found (an answered object in the box) %d' % (len(R), R[:, 1].sum()))
for lo, hi in ((0, 4), (4, 6), (6, 9), (9, 14), (14, 99)):
    m = (R[:, 0] >= lo) & (R[:, 0] < hi); fo = m & (R[:, 1] == 1); mi = m & (R[:, 1] == 0)
    out.append('half-size %2d-%2d: n %4d | found %4d: thermal evidence exactly 0 in %.2f, >= 4 nats in %.2f, visible exactly 0 in %.2f | missed %3d: thermal 0 in %.2f, >= 4 in %.2f, visible 0 in %.2f'
               % (lo, hi, m.sum(), fo.sum(), np.mean(R[fo, 3] == 0), np.mean(R[fo, 3] >= 4), np.mean(R[fo, 2] == 0), mi.sum(), np.nanmean(R[mi, 3] == 0), np.nanmean(R[mi, 3] >= 4), np.nanmean(R[mi, 2] == 0)))
for s in range(3):
    m = R[:, 4] == s; out.append('%s: thermal evidence exactly 0 at the deciding object: found %.2f, missed %.2f ; AP boxes %.2f, AT boxes %.2f' % (L.SE[s], np.mean(R[m & (R[:, 1] == 1), 3] == 0), np.nanmean(R[m & (R[:, 1] == 0), 3] == 0), np.nanmean(R[m & (R[:, 5] == 1), 3] == 0), np.nanmean(R[m & (R[:, 5] == 0), 3] == 0)))
open(L.OUT + '/zero_th.txt', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
