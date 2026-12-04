"""S1-D analysis of /tmp/S1/D_raw.pkl -> /tmp/S1/D_variants.tsv, /tmp/S1/D_tables.txt (printed)"""
import sys, pickle, csv, numpy as np
from scipy import stats
sys.path.insert(0, '/lab/reviews')
import S1_C_common as C
R = pickle.load(open(sys.argv[1] if len(sys.argv) > 1 else '/tmp/S1/D_raw.pkl', 'rb')); R.sort(key=lambda r: r['fid'])
SES = ['morning', 'noon', 'afternoon']; CLS = ['ap_plastic', 'ap_metal', 'at_plastic', 'at_metal']
RADII = np.round(2.0 * 1.25 ** np.arange(13), 2); BSTART = [RADII[a] for a in (0, 3, 6, 9)]; HB = [1, 2, 3, 8]
def ses(fid): return C.session('f%04d' % fid)
def band_of(r): return int(np.clip(np.digitize([r], BSTART)[0] - 1, 0, 3))
out = []
def P(*a): s = ' '.join(str(x) for x in a); print(s); out.append(s)
cheb = lambda t: max(abs(t[0]), abs(t[1]))

# ---------------- error counts of all variants
VARS = ['base', 'oracle', 'shift10', 'twopass', 'wideTh', 'vis_only']
rows = []; found = {}
for v in VARS:
    tot = dict(ap=0, at=0, fa=0); bys = {s: 0 for s in SES}; bycl = {(c, s): 0 for c in CLS for s in SES}; fas = {s: 0 for s in SES}
    fnd = []
    for r in R:
        m = r[v]; m = m[m[:, 2] >= 0]; s = ses(r['fid'])
        tp, pt = C.match(m[:, :2], m[:, 2], r['boxes'])
        ap = np.array([c.startswith('ap') for c in r['cls']], bool)
        a, b, f = int(((pt < 0) & ap).sum()), int(((pt < 0) & ~ap).sum()), int((tp < 0).sum())
        tot['ap'] += a; tot['at'] += b; tot['fa'] += f; bys[s] += a + b + f; fas[s] += f
        for k, c in enumerate(r['cls']):
            if pt[k] < 0: bycl[(c, s)] += 1
        fnd.append(pt >= 0)
    found[v] = fnd
    rows.append([v, tot['ap'], tot['at'], tot['fa'], tot['ap'] + tot['at'] + tot['fa']] + [bys[s] for s in SES]
                + [bycl[(c, s)] for c in CLS for s in SES] + [fas[s] for s in SES])
hdr = ['variant', 'AP_missed', 'AT_missed', 'false', 'total'] + ['err_' + s for s in SES] + \
      ['miss_%s_%s' % (c, s) for c in CLS for s in SES] + ['false_' + s for s in SES]
with open('/tmp/S1/D_variants.tsv', 'w') as f:
    f.write('\t'.join(hdr) + '\n'); [f.write('\t'.join(map(str, r)) + '\n') for r in rows]
P('## variants'); P('variant | AP | AT | false | total | morning | noon | afternoon')
for r in rows: P(' | '.join(map(str, r[:8])))
P('\n## missed by class x session (m/n/a), false by session')
ntg = {(c, s): sum(int((r['cls'] == c).sum()) for r in R if ses(r['fid']) == s) for c in CLS for s in SES}
P('variant | ' + ' | '.join(CLS) + ' | false'); P('n | ' + ' | '.join('/'.join(str(ntg[(c, s)]) for s in SES) for c in CLS))
for r in rows:
    d = dict(zip(hdr, r)); P(r[0] + ' | ' + ' | '.join('/'.join(str(d['miss_%s_%s' % (c, s)]) for s in SES) for c in CLS)
                             + ' | ' + '/'.join(str(d['false_' + s]) for s in SES))

# ---------------- D1 evidences of the best candidate on each target (baseline)
P('\n## D1 best candidate on target (max lo within box+2px): median u_V / u_Th, found vs missed')
D1 = {}
for r, fd in zip(R, found['base']):
    c = r['base_cand']; D = C.box_dist(c[:, :2], r['boxes']) if len(r['boxes']) else np.zeros((len(c), 0))
    for k, cl in enumerate(r['cls']):
        on = np.nonzero(D[:, k] <= 2)[0]
        rec = (np.nan, np.nan, np.nan) if len(on) == 0 else (lambda i: (r['base_U'][i, 0], r['base_U'][i, 1], r['base_lo'][i]))(on[np.argmax(r['base_lo'][on])])
        D1.setdefault((cl, ses(r['fid']), bool(fd[k])), []).append(rec)
P('class | session | found n: uV, uTh | missed n: uV, uTh | missed w/o candidate')
for cl in CLS:
    for s in SES:
        cells = []
        for fd in (True, False):
            a = np.array(D1.get((cl, s, fd), []), float).reshape(-1, 3); ok = np.isfinite(a[:, 0])
            cells.append('%d: %.1f, %.1f' % (len(a), np.median(a[ok, 0]) if ok.any() else np.nan, np.median(a[ok, 1]) if ok.any() else np.nan))
        nm = np.array(D1.get((cl, s, False), []), float).reshape(-1, 3)
        P(cl, '|', s, '|', cells[0], '|', cells[1], '|', int((~np.isfinite(nm[:, 0])).sum()) if len(nm) else 0)

# ---------------- D2 oracle shift
scale = {row['frame']: float(row['s']) for row in csv.DictReader(open('/tmp/S1/C_scale.tsv'), delimiter='\t')}
A = {a[0]: a[1] for a in pickle.load(open('/tmp/S1/A_shift.pkl', 'rb'))}
ok3 = np.array([len(r['boxes']) >= 3 for r in R]); fids = np.array([r['fid'] for r in R]); se = np.array([ses(f) for f in fids])
TS = np.array([r['tstar'] for r in R]); nT = np.hypot(TS[:, 0], TS[:, 1]); cT = np.abs(TS).max(1)
S = np.array([scale.get('f%04d' % f, np.nan) for f in fids])
def hband(r, pref):
    hs = 0.5 * np.sqrt((r['boxes'][:, 2] - r['boxes'][:, 0] + 1) * (r['boxes'][:, 3] - r['boxes'][:, 1] + 1))
    m = np.array([c.startswith(pref) for c in r['cls']])
    return HB[band_of(np.median(hs[m]))] if m.any() else np.nan
hAT = np.array([hband(r, 'at') for r in R]); hAP = np.array([hband(r, 'ap') for r in R])
P('\n## D2 t* (+-12, frames with >=3 boxes); |t| Euclid, cheb = max(|dy|,|dx|)')
P('group | n | median |t*| | q25-q75 | share cheb=12 (limit) | share cheb>h_AT | share cheb>h_AP | median dy, dx')
def d2row(name, m):
    m = m & ok3; a = m & np.isfinite(hAT); b = m & np.isfinite(hAP)
    P(name, '|', m.sum(), '| %.1f | %.1f-%.1f | %.0f%% | %.0f%% (n=%d) | %.0f%% (n=%d) | %+.0f, %+.0f' % (
        np.median(nT[m]), *np.percentile(nT[m], [25, 75]), 100 * (cT[m] == 12).mean(),
        100 * (cT[a] > hAT[a]).mean(), a.sum(), 100 * (cT[b] > hAP[b]).mean(), b.sum(), *np.median(TS[m], 0)))
for s in SES: d2row(s, se == s)
q = np.nanpercentile(S[ok3], [33.3, 66.7])
for name, m in [('s<%.0f' % q[0], S < q[0]), ('%.0f<=s<%.0f' % tuple(q), (S >= q[0]) & (S < q[1])), ('s>=%.0f' % q[1], S >= q[1])]: d2row(name, m)
d2row('all', np.ones(len(R), bool))
P('frames with <3 boxes (t*=0):', (~ok3).sum())
TA = np.array([A[f] for f in fids]); dA = np.abs(TS - TA).max(1); inA = np.abs(TA).max(1) < 6
P('agreement with A_shift (+-6): share cheb(t*-tA)<=1 / <=2: %.0f%% / %.0f%%; among A not at limit (n=%d): %.0f%% / %.0f%%; corr dy %.2f dx %.2f' % (
    100 * (dA[ok3] <= 1).mean(), 100 * (dA[ok3] <= 2).mean(), (ok3 & inA).sum(), 100 * (dA[ok3 & inA] <= 1).mean(), 100 * (dA[ok3 & inA] <= 2).mean(),
    np.corrcoef(TS[ok3, 0], TA[ok3, 0])[0, 1], np.corrcoef(TS[ok3, 1], TA[ok3, 1])[0, 1]))
for s in SES:
    m = ok3 & (se == s); P('  %s: share <=2 %.0f%%; A at limit %.0f%%, t* cheb>6 %.0f%%' % (s, 100 * (dA[m] <= 2).mean(), 100 * (~inA[m]).mean(), 100 * (cT[m] > 6).mean()))

P('\n## D2 u_Th at the box centre (lab window, box band): share >=3 / >=6 nats; no shift | LOO shift | t* (in-sample)')
for cl in CLS:
    for s in SES:
        a = np.concatenate([np.stack([r['uth0'], r['uth_loo'], r['uth_star']], 1)[r['cls'] == cl] for r in R if ses(r['fid']) == s])
        P(cl, s, 'n=%d |' % len(a), ' | '.join('%.0f%% / %.0f%%' % (100 * (a[:, j] >= 3).mean(), 100 * (a[:, j] >= 6).mean()) for j in range(3)))

# ---------------- D3
T10 = np.array([r['t10'] for r in R]); TH = np.array([r['that'] for r in R])
P('\n## D3 target-free shifts vs t* (frames with >=3 boxes)')
for name, T in [('shift10 (lab register)', T10), ('two-pass t_hat', TH)]:
    d = np.abs(T - TS).max(1); e = np.hypot(*(T - TS).T); z = (T == 0).all(1)
    P(name + ': share cheb<=2 of t* %.0f%%, median |t-t*| %.1f, share returning (0,0) %.0f%%' % (100 * (d[ok3] <= 2).mean(), np.median(e[ok3]), 100 * z[ok3].mean()))
    for s in SES:
        m = ok3 & (se == s); P('  %s: cheb<=2 %.0f%%, median |t-t*| %.1f, (0,0) %.0f%%' % (s, 100 * (d[m] <= 2).mean(), np.median(e[m]), 100 * z[m].mean()))
    nz = ok3 & ~z; P('  where t!=(0,0) (n=%d): cheb<=2 %.0f%%, median |t-t*| %.1f' % (nz.sum(), 100 * (d[nz] <= 2).mean(), np.median(e[nz])))
nv = np.array([r['n_vis_conf'] for r in R]); P('two-pass: frames with >=3 visible-confident objects: %d/217' % (nv >= 3).sum())

# ---------------- D4
P('\n## D4 t* along the flight (consecutive frames, both with >=3 boxes)')
for s in SES:
    m = np.nonzero(ok3 & (se == s))[0]; m = m[np.isin(m + 1, m)]
    dd = np.abs(TS[m + 1] - TS[m]); de = np.hypot(*(TS[m + 1] - TS[m]).T)
    rnd = np.nonzero(ok3 & (se == s))[0]; rng = np.random.default_rng(0)
    pr = [np.median(np.hypot(*(TS[rng.permutation(rnd)][1:] - TS[rng.permutation(rnd)][:-1]).T)) for _ in range(200)]
    mm = ok3 & (se == s) & np.isfinite(S)
    P('%s: pairs %d, median |d dy| %.1f |d dx| %.1f |d t| %.1f (random pairs in session %.1f); corr |t*| vs s: Pearson %.2f Spearman %.2f (n=%d)' % (
        s, len(m), np.median(dd[:, 0]), np.median(dd[:, 1]), np.median(de), np.median(pr),
        np.corrcoef(nT[mm], S[mm])[0, 1], stats.spearmanr(nT[mm], S[mm])[0], mm.sum()))
mm = ok3 & np.isfinite(S); P('all: corr |t*| vs s Pearson %.2f Spearman %.2f; dy vs s %.2f, dx vs s %.2f' % (
    np.corrcoef(nT[mm], S[mm])[0, 1], stats.spearmanr(nT[mm], S[mm])[0], stats.spearmanr(TS[mm, 0], S[mm])[0], stats.spearmanr(TS[mm, 1], S[mm])[0]))
P('LOO shift consistency: median over boxes of cheb(t_loo - t*): %.1f' % np.median([max(abs(a - TS[i][0]), abs(b - TS[i][1])) for i, r in enumerate(R) if ok3[i] for (a, b) in r['tloo']]))
open('/tmp/S1/D_tables.txt', 'w').write('\n'.join(out) + '\n')
