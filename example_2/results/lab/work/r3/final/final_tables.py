"""Tables of the round-3 report from a run in the format of work/r3/lab.py:  python3 work/r3/final/final_tables.py RUN [r2:REF]
-> work/r3/tables/final_RUN.txt.  Labels of physical mines come from the repaired layouts (work/r3/layout; analysis instrument)."""
import sys, os, pickle, numpy as np
ROOT = '/lab'; sys.path.insert(0, ROOT + '/work/r3'); import lab, labels
sys.path.insert(0, ROOT + '/work/lib'); import evalmines
name = sys.argv[1]; R = lab.load(name); T = lab.targets(); fids = lab.FIDS; SE = lab.SE; S = {f: lab.session(f) for f in fids}; out = []
ref = sys.argv[2] if len(sys.argv) > 2 else 'r2:final_r2'; R2 = lab.load(ref[3:], True) if ref.startswith('r2:') else lab.load(ref)
def pr(s=''): print(s); out.append(s)
LB = {f: labels.point_labels(f, R[f]['y'], R[f]['x'], T[f][0], 'r3') for f in fids}
def counts(res, key, thr, lb=None):
    tot = {s: np.zeros(3, int) for s in SE}; cat = dict(dup=0, unboxed=0, beside=0, non=0, unreg=0)
    for f in fids:
        r = res[f]; pred = np.column_stack([r['y'], r['x'], r[key]]); c = evalmines.count(pred, thr, *T[f]); tot[S[f]] += [c['ap_miss'], c['at_miss'], c['fa']]
        if lb is None: continue
        for (y, x, sc) in c['kept'][c['assign'] < 0]:
            j = np.argmin((r['y'] - y) ** 2 + (r['x'] - x) ** 2); v = lb[f][0][j]; cat[{2: 'dup', 3: 'beside', 1: 'unboxed', 0: 'non', -1: 'unreg'}[int(v)]] += 1
    return tot, cat
pr('== 1. result at the model threshold (log-odds 0)')
for key, nm in (('L_sensor', 'sensors only (before the spacing law)'), ('L', 'final')):
    tot, cat = counts(R, key, 0.0, LB); a = sum(tot.values())
    pr('%s: %d AP / %d AT missed, %d answers on no box [on a physical mine without a box %d, beside a boxed mine outside its box %d, on no mine %d, frame not registered %d, second answer in a box %d]' % (nm, a[0], a[1], a[2], cat['unboxed'], cat['beside'], cat['non'], cat['unreg'], cat['dup']))
    pr('   ' + '  '.join('%s %d/%d/%d' % (s, *tot[s]) for s in SE))
pr('== 2. the triple along the threshold (final score)')
pr('threshold (log-odds) | posterior | AP missed | AT missed | answers on no box | of which: unboxed physical mine / beside a boxed mine / no mine / unregistered / second in box | sum')
for thr in [4, 3, 2, 1.5, 1, 0.5, 0, -0.5, -1, -1.5, -2, -3]:
    tot, cat = counts(R, 'L', thr, LB); a = sum(tot.values())
    pr('  %+.1f | %.2f | %d | %d | %d | %d / %d / %d / %d / %d | %d' % (thr, 1 / (1 + np.exp(-thr)), a[0], a[1], a[2], cat['unboxed'], cat['beside'], cat['non'], cat['unreg'], cat['dup'], int(a.sum())))
m_, t_ = lab.matched(R); pr('at 138 answers on no box (threshold %.2f): %s, misses %d ; round 2 at its threshold: %s' % (t_, lab.triple(m_), m_[:, :2].sum(), lab.triple(lab.errors(R2))))
pr('== 3. recall by class and session, and by box half-size (final, threshold 0); round 2 in brackets')
def rows_of(res):
    rows = []
    for f in fids:
        r = res[f]; c = evalmines.count(np.column_stack([r['y'], r['x'], r['L']]), 0.0, *T[f]); b, cl = T[f]
        for i in range(len(b)): rows.append((S[f], cl[i], np.sqrt((b[i, 2] - b[i, 0]) * (b[i, 3] - b[i, 1])) / 2, bool(c['taken'][i]), min(b[i, 0], b[i, 1], 511 - b[i, 2], 639 - b[i, 3]) <= 1))
    return rows
rows = rows_of(R); ok2 = np.array([r[3] for r in rows_of(R2)])
ses = np.array([r[0] for r in rows]); cls = np.array([r[1] for r in rows]); hs = np.array([r[2] for r in rows]); ok = np.array([r[3] for r in rows]); brd = np.array([r[4] for r in rows])
for c_ in sorted(set(cls)):
    pr('  %-10s ' % c_ + '  '.join('%s %d/%d (%.2f)' % (s, ok[(cls == c_) & (ses == s)].sum(), ((cls == c_) & (ses == s)).sum(), ok[(cls == c_) & (ses == s)].mean() if ((cls == c_) & (ses == s)).any() else 0) for s in SE) + '   all %.2f [%.2f]' % (ok[cls == c_].mean(), ok2[cls == c_].mean()))
for lo, hi in [(0, 4), (4, 6), (6, 8), (8, 11), (11, 14), (14, 20), (20, 99)]:
    m = (hs >= lo) & (hs < hi); pr('  half-size [%d, %d) px: %d boxes, recall %.2f [%.2f]' % (lo, hi, m.sum(), ok[m].mean() if m.any() else 0, ok2[m].mean() if m.any() else 0))
pr('  boxes touching the frame border: %d, recall %.2f [%.2f]; others: recall %.2f [%.2f]' % (brd.sum(), ok[brd].mean(), ok2[brd].mean(), ok[~brd].mean(), ok2[~brd].mean()))
pr('  boxes found now and not in round 2: %d ; found in round 2 and not now: %d' % ((ok & ~ok2).sum(), (ok2 & ~ok).sum()))
pr('== 4. answers (final log-odds >= 0) by the sensor that made them, per session: boxed target / unboxed physical mine / no mine / beside or unknown')
for nm, cond in (('visible alone (v_V >= 6, v_Th < 2)', lambda U: (U[:, 0] >= 6) & (U[:, 1] < 2)), ('thermal alone (v_V < 2, v_Th >= 6)', lambda U: (U[:, 0] < 2) & (U[:, 1] >= 6)),
                 ('both (>= 4 each)', lambda U: (U[:, 0] >= 4) & (U[:, 1] >= 4)), ('neither above 4 (admitted by the pattern or weak pair)', lambda U: (U[:, 0] < 4) & (U[:, 1] < 4))):
    for s in SE:
        c = np.zeros(4, int)
        for f in fids:
            if S[f] != s: continue
            m = (R[f]['L'] >= 0) & cond(R[f]['U']); l = LB[f][0][m]; c += [(l == 2).sum(), (l == 1).sum(), (l == 0).sum(), ((l == -1) | (l == 3)).sum()]
        pr('  %-55s %-9s %4d / %3d / %3d / %3d' % (nm, s, *c))
pr('== 5. fitted parameters per session (median, quartiles)')
for s in SE:
    F = [f for f in fids if S[f] == s]; A = np.array([R[f]['par']['a'] for f in F]); Q = np.array([R[f]['par']['q'] for f in F]); lam = np.array([R[f]['par']['lam'] for f in F])
    oa = np.array([R[f]['obj'].get('a', np.nan) for f in F]); oq = np.array([R[f]['obj'].get('q', np.nan) for f in F]); mu = np.array([R[f]['obj'].get('mu', np.nan) for f in F]); nb = np.array([len(T[f][0]) for f in F])
    na = np.array([(R[f]['L'] >= 0).sum() for f in F]); ns = np.array([(R[f]['L_sensor'] >= 0).sum() for f in F])
    pr('  %-9s candidates: a_V %.3f (%.3f-%.3f)  a_Th %.3f (%.3f-%.3f)  q_V %.2f  q_Th by band %s  lambda/c %.1f | objects: a %.3f (%.3f-%.3f)  q %.2f  mu %.1f (%.1f-%.1f); boxes per frame %.1f; answers per frame: sensors %.1f, final %.1f; spacing law applied in %d of %d frames'
       % (s, np.median(A[:, 0]), *np.percentile(A[:, 0], [25, 75]), np.median(A[:, 1]), *np.percentile(A[:, 1], [25, 75]), np.median(Q[:, 0, 0]), np.round(np.median(Q[:, :, 1], 0), 2).tolist(), np.median(lam) / 3.48,
          np.nanmedian(oa), *np.nanpercentile(oa, [25, 75]), np.nanmedian(oq), np.nanmedian(mu), *np.nanpercentile(mu, [25, 75]), nb.mean(), ns.mean(), na.mean(), sum(bool(R[f]['spacing'].get('applied')) for f in F), len(F)))
it = np.array([R[f]['par']['iters'] for f in fids]); pr('  iterations of the kept candidate fit: median %d, max %d; frames with no answer: %d' % (np.median(it), it.max(), sum((R[f]['L'] >= 0).sum() == 0 for f in fids)))
pr('== 6. named frames: boxes / answered targets / other answers  [round 2]')
for f in ['f0043', 'f0164', 'f0191', 'f0192', 'f0193', 'f0194', 'f0195', 'f0196', 'f0197']:
    v = []
    for res in (R, R2):
        r = res[f]; c = evalmines.count(np.column_stack([r['y'], r['x'], r['L']]), 0.0, *T[f]); v += [len(T[f][0]), int(c['taken'].sum()), c['fa']]
    pr('  %s: %d / %d / %d  [%d / %d / %d]' % ((f,) + tuple(v)))
r = R['f0043']; j = np.argmin((r['y'] - 30) ** 2 + (r['x'] - 482) ** 2)
pr('   the person of f0043 (referee E: F008): object at (%d, %d): sensor log-odds %.2f, final %.2f, v_V %.1f, v_Th %.1f; spacing law applied in the frame: %s' % (r['y'][j], r['x'][j], r['L_sensor'][j], r['L'][j], r['U'][j, 0], r['U'][j, 1], bool(r['spacing'].get('applied'))))
pr('== 7. named views (referees E and M): best object of the box (+-2 px): v_V, v_Th, sensor log-odds, final log-odds, found?  [round 2: sensor, final]')
def best_in_box(res, f, bi):
    r = res[f]; b = T[f][0][bi]; m = (r['y'] >= b[0] - 2) & (r['y'] <= b[2] + 2) & (r['x'] >= b[1] - 2) & (r['x'] <= b[3] + 2)
    if not m.any(): return None
    j = np.nonzero(m)[0][np.argmax(r['L'][m])]; return j
for vid, f, bi in [('M117', 'f0160', 4), ('M120', 'f0166', 1), ('M121', 'f0167', 2), ('M122', 'f0167', 3), ('M125', 'f0179', 4), ('M126', 'f0180', 3), ('M137', 'f0195', 2), ('M152', 'f0215', 1),
                   ('M030 (F032)', 'f0041', 4), ('M129 (F099)', 'f0187', 5), ('M148 (F128; target slip)', 'f0210', 0)]:
    j = best_in_box(R, f, bi); j2 = best_in_box(R2, f, bi); c = evalmines.count(np.column_stack([R[f]['y'], R[f]['x'], R[f]['L']]), 0.0, *T[f]); b = T[f][0][bi]
    a = 'no object in the box' if j is None else 'v_V %.1f v_Th %.1f sensors %+.2f final %+.2f' % (R[f]['U'][j, 0], R[f]['U'][j, 1], R[f]['L_sensor'][j], R[f]['L'][j])
    a2 = 'no object' if j2 is None else '%+.2f, %+.2f' % (R2[f]['L_sensor'][j2], R2[f]['L'][j2])
    pr('  %-26s %s box %d (%s, half-size %.1f, spacing law applied %s): %s, %s  [%s]' % (vid, f, bi, T[f][1][bi], np.sqrt((b[2] - b[0] + 1) * (b[3] - b[1] + 1)) / 2, bool(R[f]['spacing'].get('applied')), a, 'found' if c['taken'][bi] else 'MISSED', a2))
pr('== 8. boxed mines the sensors answer and the spacing law removes (sensor log-odds >= 0, final < 0, box then missed), and the reverse')
for nm, res in (('round 3', R), ('round 2', R2)):
    rem = []; adm = 0
    for f in fids:
        r = res[f]; cs = evalmines.count(np.column_stack([r['y'], r['x'], r['L_sensor']]), 0.0, *T[f]); cf = evalmines.count(np.column_stack([r['y'], r['x'], r['L']]), 0.0, *T[f])
        for bi in np.nonzero(cs['taken'] & ~cf['taken'])[0]: rem.append('%s:%d(%s)' % (f, bi, T[f][1][bi][:2]))
        adm += int((~cs['taken'] & cf['taken']).sum())
    pr('  %s: removed %d: %s ; admitted (missed by the sensors, found after the law) %d' % (nm, len(rem), ' '.join(rem), adm))
pr('== 9. answers on no box within 12 px of the frame border (seam answers), by label: unboxed physical mine / beside a boxed mine / no mine / unregistered')
for nm, res in (('round 3', R), ('round 2', R2)):
    c4 = np.zeros(4, int); tot = 0
    for f in fids:
        r = res[f]; c = evalmines.count(np.column_stack([r['y'], r['x'], r['L']]), 0.0, *T[f]); k = c['kept'][c['assign'] < 0]
        if len(k) == 0: continue
        nb = np.minimum(np.minimum(k[:, 0], 511 - k[:, 0]), np.minimum(k[:, 1], 639 - k[:, 1])) <= 12; tot += len(k)
        if nb.any():
            l = labels.point_labels(f, k[nb, 0], k[nb, 1], T[f][0], 'r3')[0]; c4 += [(l == 1).sum(), ((l == 3) | (l == 2)).sum(), (l == 0).sum(), (l == -1).sum()]
    pr('  %s: %d of %d answers on no box: %d / %d / %d / %d  (the 12-px border strip is %.1f%% of the frame)' % (nm, c4.sum(), tot, *c4, 100 * (1 - (512 - 24) * (640 - 24) / (512 * 640))))
open(ROOT + '/work/r3/tables/final_%s.txt' % name, 'w').write('\n'.join(out) + '\n')
