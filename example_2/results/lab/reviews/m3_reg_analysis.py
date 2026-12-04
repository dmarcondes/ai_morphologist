"""Reviewer M round 3: tables from /tmp/revM3/reg/frames.pkl -> /tmp/revM3/reg/result.md, per_frame.tsv"""
import pickle, numpy as np
D = pickle.load(open('/tmp/revM3/reg/frames.pkl', 'rb')); FIDS = sorted(D)
def ses(f): n = int(f[1:]); return 'morning' if n <= 75 else ('noon' if n <= 158 else 'afternoon')
SM = 10; S = np.arange(-SM, SM + 1); DY, DX = np.meshgrid(S, S, indexing='ij'); DD = np.hypot(DY, DX); DISC = DD <= SM
L = []; P = L.append
def nrm(v): return float(np.hypot(*v))
has = [f for f in FIDS if D[f]['tstar'] is not None]
for f in FIDS:
    r = D[f]; r['err'] = nrm(np.subtract(r['t'], r['tstar'])) if r['tstar'] is not None else np.nan; r['at'] = nrm(r['tstar']) if r['tstar'] is not None else np.nan
# 1
P('## 1. Reproduction\nsession | frames | |t*| med (IQR) | within 2 px | median err | t_hat=0')
for s in ['morning', 'noon', 'afternoon', 'all']:
    ids = [f for f in has if s == 'all' or ses(f) == s]; e = np.array([D[f]['err'] for f in ids]); a = np.array([D[f]['at'] for f in ids])
    P('%s | %d | %.1f (%.1f-%.1f) | %d (%.0f%%) | %.1f | %d' % (s, len(ids), np.median(a), *np.percentile(a, [25, 75]), (e <= 2).sum(), 100 * (e <= 2).mean(), np.median(e), sum(D[f]['t'] == (0, 0) for f in ids)))
P('all 217: t_hat=0 in %d (of which fewer than 3 objects: %d)' % (sum(D[f]['t'] == (0, 0) for f in FIDS), sum(D[f]['n_obj'] < 3 for f in FIDS)))
# 2
def cls(n): return '0-2' if n < 3 else '3-5' if n <= 5 else '6-10' if n <= 10 else '11-20' if n <= 20 else '>20'
P('\n## 2. Error by number of objects used (frames with t*)\nclass | frames | median err | within 2 | beyond 5 | median |t*| | objects | share code0 | share code2 | share code1/3 | share -1')
for c in ['0-2', '3-5', '6-10', '11-20', '>20']:
    ids = [f for f in has if cls(D[f]['n_obj']) == c]
    if not ids: continue
    e = np.array([D[f]['err'] for f in ids]); a = np.array([D[f]['at'] for f in ids]); cd = np.concatenate([D[f]['codes'] for f in ids]) if ids else np.zeros(0)
    P('%s | %d | %.1f | %.2f | %.2f | %.1f | %d | %.2f | %.2f | %.2f | %.2f' % (c, len(ids), np.median(e), (e <= 2).mean(), (e > 5).mean(), np.median(a), len(cd), (cd == 0).mean(), (cd == 2).mean(), np.isin(cd, [1, 3]).mean(), (cd == -1).mean()))
# 3
big = [f for f in FIDS if nrm(D[f]['t']) > 9]
P('\n## 3. Bound\nframes with |t_hat| > 9: %d (with t*: %d); their err: %s' % (len(big), sum(f in has for f in big), ', '.join('%s %.1f' % (f, D[f]['err']) for f in big if f in has)))
P('their n_obj: %s; |t*| of them: %s' % ([D[f]['n_obj'] for f in big], ['%.1f' % D[f]['at'] for f in big if f in has]))
a = np.array([D[f]['at'] for f in has])
P('|t*| (202 frames): quantiles 10/25/50/75/90/max = %s; >5: %d, >7: %d, >9: %d, =10 (on the bound): %d' % (' '.join('%.1f' % v for v in np.percentile(a, [10, 25, 50, 75, 90, 100])), (a > 5).sum(), (a > 7).sum(), (a > 9).sum(), (a >= 9.95).sum()))
for s in ['morning', 'noon', 'afternoon']:
    aa = np.array([D[f]['at'] for f in has if ses(f) == s]); P('  %s: |t*| > 9: %d of %d' % (s, (aa > 9).sum(), len(aa)))
# 4
est = [f for f in has if D[f]['n_obj'] >= 3]
for f in FIDS:
    r = D[f]
    if r['n_obj'] >= 3:
        E = r['E']; v = E[DISC]; mu, sd = v.mean(), v.std(); i, j = r['t'][0] + SM, r['t'][1] + SM
        far = np.hypot(DY - r['t'][0], DX - r['t'][1]) > 3; r['z'] = (E[i, j] - mu) / sd; r['gap'] = (E[i, j] - E[DISC & far].max()) / sd
z = np.array([D[f]['z'] for f in est]); g = np.array([D[f]['gap'] for f in est]); e = np.array([D[f]['err'] for f in est]); a = np.array([D[f]['at'] for f in est])
P('\n## 4. Sharpness (frames with t* and >= 3 objects: %d)\nz: quantiles 10/50/90 %.2f %.2f %.2f; gap: %.2f %.2f %.2f; corr(z, gap) %.2f' % (len(est), *np.percentile(z, [10, 50, 90]), *np.percentile(g, [10, 50, 90]), np.corrcoef(z, g)[0, 1]))
for nm, x in [('z', z), ('gap', g)]:
    q = np.percentile(x, [100 / 3, 200 / 3]); P('%s thirds (cuts %.2f, %.2f) | frames | median err | within 2 | beyond 5 | median |t*| (t=0 err) | within 2 for t=0 | share err < |t*|' % (nm, *q))
    for k, m in enumerate([x <= q[0], (x > q[0]) & (x <= q[1]), x > q[1]]):
        P('  %d | %d | %.1f | %.2f | %.2f | %.1f | %.2f | %.2f' % (k + 1, m.sum(), np.median(e[m]), (e[m] <= 2).mean(), (e[m] > 5).mean(), np.median(a[m]), (a[m] <= 2).mean(), (e[m] < a[m]).mean()))
for nm, x, cuts in [('gap', g, [0.25, 0.5, 1.0]), ('z', z, [2.0, 2.5, 3.0])]:
    for c in cuts:
        m = x < c
        if m.sum(): P('  %s < %.2f: %d frames, median err %.1f vs median |t*| %.1f; within 2: %.2f vs %.2f' % (nm, c, m.sum(), np.median(e[m]), np.median(a[m]), (e[m] <= 2).mean(), (a[m] <= 2).mean()))
# 5
P('\n## 5. Per-box shift (box holds a thermal response: per-box best reading >= q90 of the frame\'s visible peaks of the band at that shift)')
rows = []; nfr = {s: 0 for s in ['morning', 'noon', 'afternoon']}; md_f = []
for f in has:
    r = D[f]; good = []
    for k, pb in enumerate(r['perbox']):
        if pb is None: continue
        i, j = pb['best'][0] + SM, pb['best'][1] + SM; q = r['q90'][pb['band'], i, j]
        if np.isfinite(q) and pb['bmax'] >= q and pb['bmax'] > 0: good.append(pb)
    if len(good) >= 6:
        nfr[ses(f)] += 1; ts = r['tstar']; d = [nrm(np.subtract(pb['best'], ts)) for pb in good]; md_f.append(np.median(d))
        for pb, dd_ in zip(good, d): rows.append((f, ses(f), pb['y'], pb['x'], pb['best'][0], pb['best'][1], dd_))
P('frames: %s; boxes: %d; median distance of per-box shift to t*: pooled %.1f, median of per-frame medians %.1f; share of boxes within 2 px of t*: %.2f; beyond 5: %.2f' % (nfr, len(rows), np.median([x[6] for x in rows]), np.median(md_f), np.mean([x[6] <= 2 for x in rows]), np.mean([x[6] > 5 for x in rows])))
def pooled(sub, pi, si):
    # within-frame regression: shift component on position, frame fixed effects
    X = []; Y = []; nf = 0
    for f in sorted(set(x[0] for x in sub)):
        rr = [x for x in sub if x[0] == f]; p = np.array([x[pi] for x in rr], float); s = np.array([x[si] for x in rr], float)
        X.append(p - p.mean()); Y.append(s - s.mean()); nf += 1
    X = np.concatenate(X); Y = np.concatenate(Y); b = (X * Y).sum() / (X * X).sum(); res = Y - b * X; dof = len(X) - nf - 1
    se = np.sqrt((res ** 2).sum() / dof / (X * X).sum()); return b, se, len(X), nf
P('session | dy on y: slope per 100 px (se) | dx on x: slope per 100 px (se) | boxes | frames')
for s in ['morning', 'noon', 'afternoon', 'all']:
    sub = [x for x in rows if s == 'all' or x[1] == s]
    if len(set(x[0] for x in sub)) < 2: P('%s | too few' % s); continue
    by = pooled(sub, 2, 4); bx = pooled(sub, 3, 5); P('%s | %.2f (%.2f) | %.2f (%.2f) | %d | %d' % (s, 100 * by[0], 100 * by[1], 100 * bx[0], 100 * bx[1], by[2], by[3]))
# 6
P('\n## 6. Selection effect: thermal reading of the objects used (frames with t* and >= 3 objects)')
P('group | n_obj class | objects | mean (median) at t_hat | at t* | at 0 | at -t_hat | share > q90 at t_hat | at t* | at 0 | at -t_hat')
for code, nm in [(0, 'no mine (0)'), (2, 'in box (2)')]:
    for c, lo, hi in [('3-5', 3, 5), ('6-10', 6, 10), ('>10', 11, 10 ** 6), ('all', 3, 10 ** 6)]:
        vals = {k: [] for k in 'tsza'}; sh = {k: [] for k in 'tsza'}
        for f in est:
            r = D[f]
            if not (lo <= r['n_obj'] <= hi): continue
            m = r['codes'] == code
            if not m.any(): continue
            for k, t in [('t', r['t']), ('s', r['tstar']), ('z', (0, 0)), ('a', (-r['t'][0], -r['t'][1]))]:
                i, j = t[0] + SM, t[1] + SM; v = r['obj_read'][m, i, j]; q = r['q90'][r['bands'][m], i, j]
                vals[k] += list(v); sh[k] += list(v > q)
        n = len(vals['t'])
        if n == 0: continue
        P('%s | %s | %d | %s | %s' % (nm, c, n, ' | '.join('%.2f (%.2f)' % (np.mean(vals[k]), np.median(vals[k])) for k in 'tsza'), ' | '.join('%.2f' % np.mean(sh[k]) for k in 'tsza')))
# 7
tsv = ['fid\tsession\tn_obj\tthat_y\tthat_x\ttstar_y\ttstar_x\terr\tz\tgap']
for f in FIDS:
    r = D[f]; ts = r['tstar'] or (np.nan, np.nan)
    tsv.append('%s\t%s\t%d\t%d\t%d\t%s\t%s\t%.2f\t%.2f\t%.2f' % (f, ses(f), r['n_obj'], r['t'][0], r['t'][1], ts[0], ts[1], r['err'], r.get('z', np.nan), r.get('gap', np.nan)))
open('/tmp/revM3/reg/per_frame.tsv', 'w').write('\n'.join(tsv) + '\n')
P('\n## 7. Stability within a session (per_frame.tsv)')
for s in ['morning', 'noon', 'afternoon', 'all']:
    pr = [(FIDS[i - 1], FIDS[i]) for i in range(1, len(FIDS)) if ses(FIDS[i - 1]) == ses(FIDS[i]) and (s == 'all' or ses(FIDS[i]) == s) and D[FIDS[i - 1]]['tstar'] is not None and D[FIDS[i]]['tstar'] is not None]
    A = np.array([D[a]['tstar'] for a, b in pr], float); Bv = np.array([D[b]['tstar'] for a, b in pr], float)
    ep = np.hypot(*(A - Bv).T); eh = np.array([D[b]['err'] for a, b in pr]); e0 = np.hypot(*Bv.T)
    sm = np.array([D[f]['tstar'] for f in has if s == 'all' or ses(f) == s], float)
    P('%s: pairs %d | lag-1 corr dy %.2f dx %.2f | median err: previous t* %.1f, t_hat %.1f, t=0 %.1f | within 2: %.2f, %.2f, %.2f | beyond 5: %.2f, %.2f, %.2f | session median t* (%.1f, %.1f), sd (%.1f, %.1f)' % (
        s, len(pr), np.corrcoef(A[:, 0], Bv[:, 0])[0, 1], np.corrcoef(A[:, 1], Bv[:, 1])[0, 1], np.median(ep), np.median(eh), np.median(e0), (ep <= 2).mean(), (eh <= 2).mean(), (e0 <= 2).mean(), (ep > 5).mean(), (eh > 5).mean(), (e0 > 5).mean(), *np.median(sm, 0), *sm.std(0)))
    # session-median predictor (not proposed; reference)
    md = np.median(sm, 0); es = np.hypot(*(sm - md).T); P('   err of the session-median t*: median %.1f, within 2 %.2f' % (np.median(es), (es <= 2).mean()))
open('/tmp/revM3/reg/result.md', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
