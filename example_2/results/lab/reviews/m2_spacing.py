"""Reviewer M round 2: what the spacing law (step 8) does, from /tmp/revM2/base_full.pkl.
S1 admitted / removed by label; S2 edge effect; S3 mirrored-positions null; S4 the regularity gate on random points;
S5 mean likelihood ratio under 'background'; S6 random anchors supporting each other."""
import sys, pickle, numpy as np
sys.path.insert(0, 'reviews'); sys.path.insert(0, 'work/r2/layout')
import m2_lib as ml, layout_tools as lt
M = ml.M; LP = M.PARAMS['layout']; H, W = 512, 640
preds, infos = pickle.load(open('/tmp/revM2/base_full.pkl', 'rb')); fs = sorted(preds); out = []
def labels(f, y, x):
    B, _ = ml.targets(f); inb = np.zeros(len(y), bool)
    for b in B: inb |= (y >= b[0] - 2) & (y <= b[2] + 2) & (x >= b[1] - 2) & (x <= b[3] + 2)
    lab = np.zeros(len(y), int)            # 0 non-mine, 1 unboxed site, 2 in a box, -1 unregistered and not in a box
    if lt.registered(f): lab[lt.classify_points(f, np.column_stack([y, x]), tol_at=0.5)['site'] >= 0] = 1
    else: lab[:] = -1
    lab[inb] = 2; return lab
rows = []
for f in fs:
    p = preds[f]; I = infos[f]; Ls = I['L_sensor']; y, x, L = p[:, 0], p[:, 1], p[:, 2]; lab = labels(f, y, x); d0 = I['d0']
    A = np.nonzero(Ls >= 0)[0]
    ev1 = np.zeros(len(y)); evm = np.zeros(len(y))
    if d0 is not None:
        sensor = Ls >= 0
        ev1 = M._spacing_evidence(y, x, A, d0, (H, W), LP, sensor)                 # first pass, real positions
        ym = np.where(sensor, y, H - 1 - y); xm = np.where(sensor, x, W - 1 - x)       # non-anchors mirrored through the centre
        evm = M._spacing_evidence(ym, xm, A, d0, (H, W), LP, sensor)
    db = np.minimum.reduce([y, x, H - 1 - y, W - 1 - x])
    for i in range(len(y)):
        if Ls[i] > -6: rows.append((fs.index(f), lab[i], Ls[i], L[i], ev1[i], evm[i], db[i], d0 if d0 else np.nan, len(A)))
R = np.array(rows, float); lab = R[:, 1].astype(int); Ls = R[:, 2]; L = R[:, 3]; ev1 = R[:, 4]; evm = R[:, 5]; db = R[:, 6]; d0 = R[:, 7]; ap = ~np.isnan(d0)
names = {2: 'in a box', 1: 'unboxed site', 0: 'no mine', -1: 'unregistered'}
out.append('S1 final operator (with growth). objects admitted (Ls<0, L>=0): ' + ', '.join('%s %d' % (names[k], ((Ls < 0) & (L >= 0) & (lab == k)).sum()) for k in names)
           + ' | removed (Ls>=0, L<0): ' + ', '.join('%s %d' % (names[k], ((Ls >= 0) & (L < 0) & (lab == k)).sum()) for k in names))
out.append('   sensor answers (Ls>=0) in frames where the law applies: ' + ', '.join('%s %d' % (names[k], (ap & (Ls >= 0) & (lab == k)).sum()) for k in names)
           + ' ; where it does not apply: ' + ', '.join('%s %d' % (names[k], (~ap & (Ls >= 0) & (lab == k)).sum()) for k in names))
out.append('S2 edge effect: sensor-answered objects IN A BOX, by distance to the frame border in units of d0: n | median first-pass evidence | share with evidence < -1 | share removed in the end')
for lo, hi in [(0, 0.25), (0.25, 0.5), (0.5, 1.0), (1.0, 9)]:
    m = ap & (Ls >= 0) & (lab == 2) & (db / d0 >= lo) & (db / d0 < hi)
    out.append('   %.2f-%.2f d0: %4d | %+.2f | %.2f | %.3f' % (lo, hi, m.sum(), np.median(ev1[m]), (ev1[m] < -1).mean(), (L[m] < 0).mean()))
out.append('   same for objects in a box the sensors did NOT answer (-4 <= Ls < 0): n | median evidence | share admitted at first pass')
for lo, hi in [(0, 0.25), (0.25, 0.5), (0.5, 1.0), (1.0, 9)]:
    m = ap & (Ls < 0) & (Ls >= -4) & (lab == 2) & (db / d0 >= lo) & (db / d0 < hi)
    out.append('   %.2f-%.2f d0: %4d | %+.2f | %.2f' % (lo, hi, m.sum(), np.median(ev1[m]), (Ls[m] + ev1[m] >= 0).mean()))
out.append('S3 one pass, objects with Ls<0 admitted (Ls + evidence >= 0): real positions / positions mirrored through the frame centre')
for k in [2, 1, 0, -1]:
    m = ap & (Ls < 0) & (lab == k); out.append('   %-12s real %3d   mirrored %3d   (candidates with -4 <= Ls < 0: %d)' % (names[k], (Ls[m] + ev1[m] >= 0).sum(), (Ls[m] + evm[m] >= 0).sum(), (m & (Ls >= -4)).sum()))
out.append('S5 mean likelihood ratio exp(evidence) at first pass (1 if Proposition 9 holds for that class), and mean evidence')
for nm, m in [('no mine, -4<=Ls<0', ap & (lab == 0) & (Ls < 0) & (Ls >= -4)), ('no mine, Ls>=0', ap & (lab == 0) & (Ls >= 0)), ('no mine, -4<=Ls<0, MIRRORED', None),
              ('unboxed site, -4<=Ls<0', ap & (lab == 1) & (Ls < 0) & (Ls >= -4)), ('in a box, -4<=Ls<0', ap & (lab == 2) & (Ls < 0) & (Ls >= -4)), ('in a box, Ls>=0', ap & (lab == 2) & (Ls >= 0)), ('unboxed site, Ls>=0', ap & (lab == 1) & (Ls >= 0))]:
    if m is None: mm = ap & (lab == 0) & (Ls < 0) & (Ls >= -4); e = evm[mm]
    else: e = ev1[m]
    out.append('   %-30s n=%5d  mean LR %.2f  mean ev %+.2f  share ev>+1: %.2f  share ev<-1: %.2f' % (nm, len(e), np.exp(e).mean(), e.mean(), (e > 1).mean(), (e < -1).mean()))
# S4 / S6 random points
rng = np.random.default_rng(0)
out.append('S4 the regularity gate (cv of nearest-neighbour distances < 0.5) on n points thrown uniformly in the frame (2000 draws): share that PASS; S6 when they pass, the evidence the points give each other as "answered" objects')
for n in [4, 5, 6, 8, 10, 12, 16, 24]:
    ps = 0; evs = []
    for t in range(2000):
        y = rng.uniform(0, H, n); x = rng.uniform(0, W, n); d = M._spacing_unit(np.column_stack([y, x]), LP)
        if d is None: continue
        ps += 1
        if t < 300: evs.append(M._spacing_evidence(y, x, np.arange(n), d, (H, W), LP, np.ones(n, bool)))
    e = np.concatenate(evs) if evs else np.zeros(1)
    out.append('   n=%2d: pass %.2f | mean evidence %+.2f, share > +1: %.2f, share < -1: %.2f, mean LR %.2f' % (n, ps / 2000, e.mean(), (e > 1).mean(), (e < -1).mean(), np.exp(e).mean()))
# the dev frames: cv of the anchors
cvs = []
for f in fs:
    I = infos[f]; A = np.nonzero(I['L_sensor'] >= 0)[0]
    if len(A) < 4: continue
    y, x = preds[f][A, 0], preds[f][A, 1]; d = np.hypot(y[:, None] - y[None], x[:, None] - x[None]); np.fill_diagonal(d, np.inf); nn = d.min(1); cvs.append(nn.std() / nn.mean())
cvs = np.array(cvs); out.append('   dev frames with >= 4 anchors: %d ; cv quantiles 5/25/50/75/95: %s ; share below 0.5: %.2f' % (len(cvs), np.round(np.percentile(cvs, [5, 25, 50, 75, 95]), 2).tolist(), (cvs < 0.5).mean()))
open('/tmp/revM2/spacing.txt', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
