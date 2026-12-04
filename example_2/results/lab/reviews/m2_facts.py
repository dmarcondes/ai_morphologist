"""Reviewer M round 2: facts of the delivered fit, from /tmp/revM2/base_full.pkl (made by m2_lib.py).
(1) which clips are active; lambda against boxes; (2) background law of the evidence by TYPE of candidate (own peak of
the sensor / reading at a peak of the other sensor); (3) how often the spacing law applies; (4) the mine-side law."""
import sys, pickle, numpy as np
sys.path.insert(0, 'reviews'); sys.path.insert(0, 'work/r2/layout')
import m2_lib as ml, layout_tools as lt
preds, infos = pickle.load(open('/tmp/revM2/base_full.pkl', 'rb'))
fs = sorted(preds); out = []
# (1) clips
qV = np.array([infos[f]['par']['q'][0, 0] for f in fs]); aV = np.array([infos[f]['par']['a'][0] for f in fs]); aT = np.array([infos[f]['par']['a'][1] for f in fs])
lam = np.array([infos[f]['par']['lam'] for f in fs]); nb = np.array([len(ml.targets(f)[0]) for f in fs])
qT = np.array([infos[f]['par']['q'][:, 1] for f in fs]); pi = np.array([infos[f]['par']['pi'] for f in fs])
out.append('(1) q_V at the clip 0.999 in %d of 217 frames; q_V < 0.99 in %d; min q_V %.3f' % ((qV >= 0.999 - 1e-9).sum(), (qV < 0.99).sum(), qV.min()))
out.append('    q_Th at 0.02 in %d frame-bands, at 0.999 in %d (of %d); a_V range %.3f-%.3f; a_Th range %.3f-%.3f; a_Th = 1 in %d; pi at 0.3: %d, at 1e-6: %d'
           % ((qT <= 0.02 + 1e-9).sum(), (qT >= 0.999 - 1e-9).sum(), qT.size, aV.min(), aV.max(), aT.min(), aT.max(), (aT >= 1 - 1e-9).sum(), (pi >= 0.3 - 1e-9).sum(), (pi <= 1e-6 + 1e-12).sum()))
nans = np.array([(preds[f][:, 2] >= 0).sum() for f in fs])
out.append('    lambda (mine candidates): quartiles %s ; boxes per frame quartiles %s ; lambda / boxes median %.2f ; corr(lambda, boxes) %.2f ; answers per frame quartiles %s'
           % (np.round(np.percentile(lam, [5, 25, 50, 75, 95]), 1).tolist(), np.percentile(nb, [5, 25, 50, 75, 95]).tolist(), np.median(lam / nb), np.corrcoef(lam, nb)[0, 1], np.percentile(nans, [5, 25, 50, 75, 95]).tolist()))
for lo, hi in [(1, 3), (4, 6), (7, 10), (11, 16)]:
    m = (nb >= lo) & (nb <= hi); out.append('    frames with %d-%d boxes (n=%d): median lambda %.1f, median sum of answers %.1f, median boxes %.1f' % (lo, hi, m.sum(), np.median(lam[m]), np.median(nans[m]), np.median(nb[m])))
# (2) background law by type
rows = []
for f in fs:
    if not lt.registered(f): continue
    I = infos[f]; T = I['T']; U = I['U']; B, _ = ml.targets(f); y, x = T[:, 0], T[:, 1]; inb = np.zeros(len(T), bool)
    for b in B: inb |= (y >= b[0] - 6) & (y <= b[2] + 6) & (x >= b[1] - 6) & (x <= b[3] + 6)
    cl = lt.classify_points(f, T[:, :2], tol_at=0.75); nm = (~inb) & (cl['site'] < 0)
    rows.append(np.column_stack([T[:, 3], T[:, 4], U, nm, inb]))
R = np.concatenate(rows); typ = R[:, 0].astype(int); bd = R[:, 1].astype(int); U = R[:, 2:4]; nm = R[:, 4] > 0; inb = R[:, 5] > 0
out.append('(2) non-mine candidates of the registered frames (n=%d): share with v=0 and observed/nominal P(v>t)/e^-t, by sensor and by TYPE of candidate' % nm.sum())
for g, gn in [(0, 'visible evidence'), (1, 'thermal evidence')]:
    for own in [True, False]:
        for b in [None, 0, 1, 2, 3]:
            m = nm & ((typ == g) if own else (typ != g)) & ((bd == b) if b is not None else True)
            out.append('    %s, %s, band %s (n=%d): v=0: %.2f ; ' % (gn, 'own peak ' if own else 'cross read', 'all' if b is None else b, m.sum(), (U[m, g] == 0).mean())
                       + '  '.join('t=%d: %.2f' % (t, (U[m, g] > t).mean() / np.exp(-t)) for t in [1, 2, 3, 4, 5, 6, 8]))
out.append('    joint: non-mine V-peaks: P(v_Th>t | v_V>s)/e^-t ; and non-mine Th-peaks: P(v_V>t | v_Th>s)/e^-t')
for g in [0, 1]:
    for s in [0, 2, 4, 6]:
        m = nm & (typ == g) & (U[:, g] > s)
        out.append('    type %d, own > %d (n=%d): ' % (g, s, m.sum()) + '  '.join('t=%d: %.2f' % (t, (U[m, 1 - g] > t).mean() / np.exp(-t)) for t in [2, 3, 4, 6]) + '  cross v=0: %.2f' % (U[m, 1 - g] == 0).mean())
# (3) spacing law applies
d0 = np.array([infos[f]['d0'] is not None for f in fs]); sess = np.array([ml.session(f) for f in fs])
out.append('(3) spacing law applied in %d of 217 frames (%s)' % (d0.sum(), ', '.join('%s %d/%d' % (s, d0[sess == s].sum(), (sess == s).sum()) for s in ['morning', 'noon', 'afternoon'])))
adm = rem = 0; admb = 0
for f in fs:
    p = preds[f]; Ls = infos[f]['L_sensor']; B, cl = ml.targets(f); a = (Ls < 0) & (p[:, 2] >= 0); adm += a.sum(); rem += ((Ls >= 0) & (p[:, 2] < 0)).sum()
    for i in np.nonzero(a)[0]:
        yy, xx = p[i, :2]; admb += bool(((yy >= B[:, 0] - 2) & (yy <= B[:, 2] + 2) & (xx >= B[:, 1] - 2) & (xx <= B[:, 3] + 2)).any())
out.append('    objects admitted by the spacing law %d (in a box +-2: %d), removed %d' % (adm, admb, rem))
# (4) mine-side law: candidates inside boxes that show; a*E should be Exp(1) under M6
for g, gn in [(0, 'visible'), (1, 'thermal')]:
    z = []; zb = []
    for f in fs:
        I = infos[f]; T = I['T']; Uf = I['U']; band = T[:, 4].astype(int); par = I['par']; B, _ = ml.targets(f)
        um = np.zeros(4)
        for b in range(4):
            if (band == b).any(): um[b] = -np.log(max((Uf[band == b, g] > 0).mean(), 1e-6))
        E = np.maximum(Uf[:, g] - um[band], 0) * par['a'][g]
        for bx in B:
            m = (T[:, 0] >= bx[0] - 2) & (T[:, 0] <= bx[2] + 2) & (T[:, 1] >= bx[1] - 2) & (T[:, 1] <= bx[3] + 2) & (Uf[:, g] > 0)
            if m.any(): z.extend(E[m].tolist()); zb.append(E[m][np.argmax(I['Lc'][m])])
    z = np.array(z); zb = np.array(zb)
    out.append('(4) %s: a_g * excess of candidates in boxes that show (n=%d): mean %.2f sd %.2f quantiles 10/25/50/75/90 %s  [Exp(1): 1, 1, 0.11 0.29 0.69 1.39 2.30]'
               % (gn, len(z), z.mean(), z.std(), np.round(np.percentile(z, [10, 25, 50, 75, 90]), 2).tolist()))
    out.append('    same, the best candidate of each box (n=%d): mean %.2f sd %.2f quantiles %s' % (len(zb), zb.mean(), zb.std(), np.round(np.percentile(zb, [10, 25, 50, 75, 90]), 2).tolist()))
open('/tmp/revM2/facts.txt', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
