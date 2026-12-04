"""Reviewer M round 2: what the pair (v_V, v_Th) of a mine is. For every box: the strongest v_V and v_Th of any
candidate in the box (+2 px), against the pair carried by the single candidate that decides the object (highest
log-odds in the box). And the share of candidates in boxes whose reading of the OTHER sensor is zero, by band."""
import sys, pickle, numpy as np
sys.path.insert(0, 'reviews'); import m2_lib as ml
preds, infos = pickle.load(open('/tmp/revM2/base_full.pkl', 'rb')); rows = []; cz = []
for f in sorted(preds):
    I = infos[f]; T = I['T']; U = I['U']; Lc = I['Lc']; B, cl = ml.targets(f); p = preds[f]; ans = p[p[:, 2] >= 0]
    c = ml.ev.count(p, 0.0, B, cl)
    for j, b in enumerate(B):
        m = (T[:, 0] >= b[0] - 2) & (T[:, 0] <= b[2] + 2) & (T[:, 1] >= b[1] - 2) & (T[:, 1] <= b[3] + 2)
        if not m.any(): rows.append((ml.session(f) [0], cl[j], (b[2] - b[0] + b[3] - b[1]) / 4, 0, 0, 0, 0, c['taken'][j])); continue
        k = np.nonzero(m)[0][np.argmax(Lc[m])]
        rows.append((ml.session(f)[0], cl[j], (b[2] - b[0] + b[3] - b[1]) / 4, U[m, 0].max(), U[m, 1].max(), U[k, 0], U[k, 1], c['taken'][j]))
        for i in np.nonzero(m)[0]: cz.append((T[i, 4], T[i, 3], U[i, 1 - int(T[i, 3])] == 0))
S = np.array([r[0] for r in rows]); C = np.array([r[1] for r in rows]); X = np.array([r[2:] for r in rows], float); hs, mV, mT, bV, bT, fnd = X.T; out = []
out.append('boxes: %d. strongest thermal evidence in the box >= 4 nats: %d; of these the deciding candidate reads thermal < 2: %d (found %d of them)' % (len(X), (mT >= 4).sum(), ((mT >= 4) & (bT < 2)).sum(), (((mT >= 4) & (bT < 2)) & (fnd > 0)).sum()))
out.append('strongest visible >= 6 and strongest thermal >= 4 in the box: %d; the deciding candidate carries both (>= 4 and >= 2): %d' % (((mV >= 6) & (mT >= 4)).sum(), ((mV >= 6) & (mT >= 4) & (bV >= 4) & (bT >= 2)).sum()))
out.append('"thermal mines": strongest visible < 3 and strongest thermal >= 4: %d boxes, found %d ; by thermal level 4-6: %d found %d ; 6-8: %d found %d ; 8-10: %d found %d ; >= 10: %d found %d'
           % (((mV < 3) & (mT >= 4)).sum(), ((mV < 3) & (mT >= 4) & (fnd > 0)).sum(), *[v for lo, hi in [(4, 6), (6, 8), (8, 10), (10, 99)] for v in (((mV < 3) & (mT >= lo) & (mT < hi)).sum(), ((mV < 3) & (mT >= lo) & (mT < hi) & (fnd > 0)).sum())]))
out.append('"visible mines": strongest thermal < 2 and visible 4-6: %d found %d ; 6-8: %d found %d ; 8-10: %d found %d ; >= 10: %d found %d'
           % tuple(v for lo, hi in [(4, 6), (6, 8), (8, 10), (10, 99)] for v in (((mT < 2) & (mV >= lo) & (mV < hi)).sum(), ((mT < 2) & (mV >= lo) & (mV < hi) & (fnd > 0)).sum())))
cz = np.array(cz, float)
for b in range(4):
    out.append('candidates in boxes, band %d: V-peaks n=%d, thermal reading zero %.2f ; Th-peaks n=%d, visible reading zero %.2f' % (b, ((cz[:, 0] == b) & (cz[:, 1] == 0)).sum(), cz[(cz[:, 0] == b) & (cz[:, 1] == 0), 2].mean(), ((cz[:, 0] == b) & (cz[:, 1] == 1)).sum(), cz[(cz[:, 0] == b) & (cz[:, 1] == 1), 2].mean()))
for lo, hi in [(0, 4), (4, 6), (6, 9), (9, 14), (14, 99)]:
    m = (hs >= lo) & (hs < hi); out.append('boxes of half-size %d-%d (n=%d): strongest thermal in the box > 0: %.2f, >= 4: %.2f ; deciding candidate reads thermal > 0: %.2f, >= 4: %.2f' % (lo, hi, m.sum(), (mT[m] > 0).mean(), (mT[m] >= 4).mean(), (bT[m] > 0).mean(), (bT[m] >= 4).mean()))
open('/tmp/revM2/fusion.txt', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
