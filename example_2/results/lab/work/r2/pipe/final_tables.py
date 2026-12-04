"""Tables of the report from a final run (work/r2/pipe/final_run.py):  python3 work/r2/pipe/final_tables.py NAME
-> work/r2/tables/final_NAME.txt.  Layout labels (physical mines) come from work/r2/layout (analysis instrument)."""
import sys, pickle, numpy as np
sys.path.insert(0, 'work/lib'); sys.path.insert(0, 'work/r2/layout'); sys.path.insert(0, 'work/r2/pipe')
import evalmines, layout_tools as lt, run3
name = sys.argv[1]; R = pickle.load(open('work/r2/runs/%s/full.pkl' % name, 'rb')); lab = pickle.load(open('work/r2/runs/%s/labels.pkl' % name, 'rb'))
fids = sorted(R); out = []
def pr(s=''): print(s); out.append(s)
T = {f: (lambda t: (t['boxes'].astype(float), np.array([str(c) for c in t['classes']])))(np.load('data/%s/frame_target.npz' % f, allow_pickle=True)) for f in fids}
S = {f: run3.session(f) for f in fids}; SE = ['morning', 'noon', 'afternoon']
def counts(key, thr):
    tot = {s: np.zeros(3, int) for s in SE}; cat = dict(dup=0, unboxed=0, non=0, unreg=0)
    for f in fids:
        r = R[f]; pred = np.column_stack([r['y'], r['x'], r[key]]); c = evalmines.count(pred, thr, *T[f]); tot[S[f]] += [c['ap_miss'], c['at_miss'], c['fa']]
        for (y, x, sc) in c['kept'][c['assign'] < 0]:
            j = np.argmin((r['y'] - y) ** 2 + (r['x'] - x) ** 2); v = lab[f][j]; cat['dup' if v in (2, 3) else ('unboxed' if v == 1 else ('non' if v == 0 else 'unreg'))] += 1
    return tot, cat
pr('== 1. result at the model threshold (log-odds 0)')
for key, nm in (('L_sensor', 'sensors only (before the spacing law)'), ('L', 'final')):
    tot, cat = counts(key, 0.0); a = sum(tot.values())
    pr('%s: %d AP / %d AT missed, %d answers on no box [on a physical mine without a box %d, on no mine %d, frame not registered %d, second answer in a box %d]' % (nm, a[0], a[1], a[2], cat['unboxed'], cat['non'], cat['unreg'], cat['dup']))
    pr('   ' + '  '.join('%s %d/%d/%d' % (s, *tot[s]) for s in SE))
pr('== 2. the triple along the threshold (final score)')
pr('threshold (log-odds) | posterior | AP missed | AT missed | answers on no box | of which: unboxed physical mine / no mine / unregistered / second in box | sum')
best = None
for thr in [4, 3, 2, 1.5, 1, 0.5, 0, -0.5, -1, -1.5, -2, -3]:
    tot, cat = counts('L', thr); a = sum(tot.values()); s = int(a.sum())
    pr('  %+.1f | %.2f | %d | %d | %d | %d / %d / %d / %d | %d' % (thr, 1 / (1 + np.exp(-thr)), a[0], a[1], a[2], cat['unboxed'], cat['non'], cat['unreg'], cat['dup'], s))
pr('== 3. recall by class and session, and by box half-size (final, threshold 0)')
rows = []
for f in fids:
    r = R[f]; pred = np.column_stack([r['y'], r['x'], r['L']]); c = evalmines.count(pred, 0.0, *T[f]); b, cl = T[f]
    for i in range(len(b)): rows.append((S[f], cl[i], np.sqrt((b[i, 2] - b[i, 0]) * (b[i, 3] - b[i, 1])) / 2, bool(c['taken'][i]), min(b[i, 0], b[i, 1], 511 - b[i, 2], 639 - b[i, 3]) <= 1))
ses = np.array([r[0] for r in rows]); cls = np.array([r[1] for r in rows]); hs = np.array([r[2] for r in rows]); ok = np.array([r[3] for r in rows]); brd = np.array([r[4] for r in rows])
for c_ in ['at_plastic', 'at_metal', 'ap_plastic', 'ap_metal']:
    pr('  %-10s ' % c_ + '  '.join('%s %d/%d (%.2f)' % (s, ok[(cls == c_) & (ses == s)].sum(), ((cls == c_) & (ses == s)).sum(), ok[(cls == c_) & (ses == s)].mean() if ((cls == c_) & (ses == s)).any() else 0) for s in SE) + '   all %.2f' % ok[cls == c_].mean())
for lo, hi in [(0, 4), (4, 6), (6, 8), (8, 11), (11, 14), (14, 20), (20, 99)]:
    m = (hs >= lo) & (hs < hi); pr('  half-size [%d, %d) px: %d boxes, recall %.2f' % (lo, hi, m.sum(), ok[m].mean() if m.any() else 0))
pr('  boxes touching the frame border: %d, recall %.2f ; others: recall %.2f' % (brd.sum(), ok[brd].mean(), ok[~brd].mean()))
pr('== 4. reliability of the posterior against physical mines (objects of registered frames)')
for key, nm in (('L_sensor', 'sensors only'), ('L', 'final')):
    L = np.concatenate([R[f][key] for f in fids]); l = np.concatenate([lab[f] for f in fids]); p = 1 / (1 + np.exp(-np.clip(L, -50, 50))); known = l >= 0
    pr('  %s: bin | objects | mean posterior | boxed target | physical mine without box | second object in a box | no mine' % nm)
    for lo, hi in [(0.05, 0.2), (0.2, 0.4), (0.4, 0.6), (0.6, 0.8), (0.8, 0.95), (0.95, 0.99), (0.99, 1.01)]:
        m = known & (p >= lo) & (p < hi); n = max(m.sum(), 1)
        pr('    [%.2f, %.2f) | %d | %.2f | %.2f | %.2f | %.2f | %.2f' % (lo, hi, m.sum(), p[m].mean() if m.any() else 0, (l[m] == 2).sum() / n, (l[m] == 1).sum() / n, (l[m] == 3).sum() / n, (l[m] == 0).sum() / n))
pr('== 5. answers (final log-odds >= 0) by the sensor that made them, per session: boxed target / unboxed physical mine / no mine / unknown')
for nm, cond in (('visible alone (v_V >= 6, v_Th < 2)', lambda U: (U[:, 0] >= 6) & (U[:, 1] < 2)), ('thermal alone (v_V < 2, v_Th >= 6)', lambda U: (U[:, 0] < 2) & (U[:, 1] >= 6)),
                 ('both (>= 4 each)', lambda U: (U[:, 0] >= 4) & (U[:, 1] >= 4)), ('neither above 4 (admitted by the pattern or weak pair)', lambda U: (U[:, 0] < 4) & (U[:, 1] < 4))):
    for s in SE:
        c = np.zeros(4, int)
        for f in fids:
            if S[f] != s: continue
            m = (R[f]['L'] >= 0) & cond(R[f]['U']); l = lab[f][m]; c += [(l == 2).sum(), (l == 1).sum(), (l == 0).sum(), ((l == -1) | (l == 3)).sum()]
        pr('  %-55s %-9s %4d / %3d / %3d / %3d' % (nm, s, *c))
pr('== 6. fitted parameters per session (median, quartiles)')
for s in SE:
    A = np.array([R[f]['par']['a'] for f in fids if S[f] == s]); Q = np.array([R[f]['par']['q'] for f in fids if S[f] == s]); lam = np.array([R[f]['par']['lam'] for f in fids if S[f] == s])
    d0 = [R[f]['d0'] for f in fids if S[f] == s]
    pr('  %-9s a_V %.3f (%.3f-%.3f)  a_Th %.3f (%.3f-%.3f)  q_V %.2f  q_Th by band %s  lambda %.1f (%.1f-%.1f)  spacing law applied in %d of %d frames'
       % (s, np.median(A[:, 0]), *np.percentile(A[:, 0], [25, 75]), np.median(A[:, 1]), *np.percentile(A[:, 1], [25, 75]), np.median(Q[:, 0, 0]), np.round(np.median(Q[:, :, 1], 0), 2).tolist(), np.median(lam), *np.percentile(lam, [25, 75]), sum(d is not None for d in d0), len(d0)))
A = np.array([R[f]['par']['a'] for f in fids]); it = np.array([R[f]['par']['iters'] for f in fids])
pr('  all: a_V max %.3f, a_Th max %.3f; iterations of the kept fit: median %d, max %d; frames with no answer: %d' % (A[:, 0].max(), A[:, 1].max(), np.median(it), it.max(), sum((R[f]['L'] >= 0).sum() == 0 for f in fids)))
sec = np.array([R[f]['seconds'] for f in fids]); pr('== 7. time per frame (one process among %s): median %.1f s, max %.1f s' % ('several', np.median(sec), sec.max()))
pr('== 8. named frames: boxes / answered targets / other answers')
for f in ['f0164', 'f0191', 'f0192', 'f0193', 'f0194', 'f0195', 'f0196', 'f0197']:
    r = R[f]; c = evalmines.count(np.column_stack([r['y'], r['x'], r['L']]), 0.0, *T[f]); pr('  %s: %d / %d / %d' % (f, len(T[f][0]), int(c['taken'].sum()), c['fa']))
r = R['f0043']; j = np.argmin((r['y'] - 30) ** 2 + (r['x'] - 482) ** 2)
pr('== 9. the equipment of f0043 (referee E: F008): object at (%d, %d): sensor log-odds %.2f, final %.2f, v_V %.1f, v_Th %.1f' % (r['y'][j], r['x'][j], r['L_sensor'][j], r['L'][j], r['U'][j, 0], r['U'][j, 1]))
open('work/r2/tables/final_%s.txt' % name, 'w').write('\n'.join(out) + '\n')
