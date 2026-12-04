"""Referee check of Proposition 6 (own-statistic peaks, own evidence).  Read-only on the lab; outputs in /tmp/revM/.
   python3 reviews/m_potcheck.py compute   # per-frame npz in /tmp/revM/pk/
   python3 reviews/m_potcheck.py verify    # check that the replicated U equals detect(...)['U'][:, :2] on 2 frames
   python3 reviews/m_potcheck.py analyse   # /tmp/revM/potcheck_rows.tsv, /tmp/revM/potcheck_result.md
"""
import os
for k in ['OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS']: os.environ[k] = '1'
import sys, json, glob, importlib.util, numpy as np
from multiprocessing import Pool

LAB = '/lab'
OUT = '/tmp/revM'; PK = OUT + '/pk'
TS = [3, 3.5, 4, 5, 6, 7, 8, 10, 12]
_m = None

def load():
    global _m
    if _m is None:
        spec = importlib.util.spec_from_file_location('final_model', LAB + '/operators/final/model.py')
        m = importlib.util.module_from_spec(spec); sys.modules['final_model'] = m; spec.loader.exec_module(m); _m = m
    return _m

def inbox(pts, boxes, g=2):
    """matrix (n_pts, n_boxes): point (y,x) inside box enlarged by g px (inclusive bounds)"""
    if len(boxes) == 0 or len(pts) == 0: return np.zeros((len(pts), len(boxes)), bool)
    y = pts[:, 0][:, None]; x = pts[:, 1][:, None]; B = np.asarray(boxes, float)
    return (y >= B[:, 0] - g) & (y <= B[:, 2] + g) & (x >= B[:, 1] - g) & (x <= B[:, 3] + g)

def work(fid):
    m = load(); P = m.PARAMS; d = LAB + '/data/%s/' % fid
    rgb = np.load(d + 'rgb.npy'); lw = np.load(d + 'lwir.npy')
    t = np.load(d + 'frame_target.npz', allow_pickle=True); boxes = np.asarray(t['boxes']).reshape(-1, 4)
    V, Th = m.statistics(rgb, lw, P)
    Th, shift = m.register(V, Th, P)                      # max_shift=0: identity, as in detect
    laws = {'V': m.BandLaw(V, P), 'Th': m.BandLaw(Th, P)}
    out = dict(boxes=boxes, shift=np.array(shift))
    for s, L in laws.items():
        for b in range(len(P['bands'])):
            pk = L.pk[b]; v, fit = L.law[b]
            u = L.evidence(pk, np.full(len(pk), b))
            out['%s%d_pk' % (s, b)] = pk
            out['%s%d_val' % (s, b)] = L.M[b][pk[:, 0].astype(int), pk[:, 1].astype(int)]   # peak value (order = peak order)
            out['%s%d_v' % (s, b)] = v
            out['%s%d_u' % (s, b)] = u
            out['%s%d_fit' % (s, b)] = np.array(fit if fit is not None else (np.nan, np.nan))
            out['%s%d_ib' % (s, b)] = inbox(pk, boxes)
    # candidates and U exactly as detect() forms them (lines 288-291)
    c = np.concatenate([p for L in laws.values() for p in L.pk]); c = c[np.lexsort((c[:, 1], c[:, 0]))]
    band = np.digitize(c[:, 2], [P['radii'][a] for a, _ in P['bands']]) - 1
    U = np.column_stack([L.evidence(c, band) for L in laws.values()])
    out['U'] = U; out['cand'] = c; out['band'] = band
    np.savez(PK + '/%s.npz' % fid, **out)
    return fid

def verify():
    m = load()
    for fid in ['f0001', 'f0120']:
        d = LAB + '/data/%s/' % fid
        ob, info = m.detect(np.load(d + 'rgb.npy'), np.load(d + 'lwir.npy'), return_all=True)
        z = np.load(PK + '/%s.npz' % fid)
        print(fid, 'cand equal', np.array_equal(info['cand'], z['cand']), 'U max abs diff', np.abs(info['U'][:, :2] - z['U']).max())

def q(a, ps=(0, 25, 50, 75, 100)):
    a = np.asarray(a, float)
    if len(a) == 0: return 'n/a'
    return ' / '.join('%.3g' % x for x in np.percentile(a, ps))

def analyse():
    m = load(); P = m.PARAMS; k0 = P['k0']
    fids = sorted(os.path.basename(p) for p in glob.glob(LAB + '/data/f*'))
    tod = {f: json.load(open(LAB + '/data/%s/frame.json' % f))['time_of_day'] for f in fids}
    rows = []; boxrows = []; Brec = []; Crec = []; Drec = []
    for f in fids:
        z = np.load(PK + '/%s.npz' % f); boxes = z['boxes']
        hs = np.sqrt((boxes[:, 2] - boxes[:, 0] + 1) * (boxes[:, 3] - boxes[:, 1] + 1)) / 2
        U = z['U']; Drec.append((f, U[:, 0].mean(), U[:, 1].mean(), (U[:, 0] == 0).mean(), (U[:, 1] == 0).mean(), len(U)))
        for s in ['V', 'Th']:
            for b in range(4):
                key = '%s%d' % (s, b); pk = z[key + '_pk']; val = z[key + '_val']; u = z[key + '_u']; v = z[key + '_v']
                fit = z[key + '_fit']; ib = z[key + '_ib']; n = len(pk)
                rank = np.empty(n, int); rank[np.argsort(-val, kind='stable')] = np.arange(1, n + 1)   # 1-based rank by value
                anyin = ib.any(1) if ib.shape[1] else np.zeros(n, bool)
                m25 = int((anyin & (rank <= k0)).sum()); mall = int(anyin.sum()); mdeep = int((anyin & (rank > k0)).sum())
                per_box = ib.sum(0)
                for j in range(len(boxes)): boxrows.append((s, b, per_box[j], hs[j]))
                bg = ~anyin
                cnt = [int((u[bg] > t).sum()) for t in TS]
                k1 = int(min(P['k1_max'], max(k0 + 15, round(P['tail_frac'] * n))))
                bhi = blo = np.nan
                if n >= 300:
                    bhi = (v[k0] - v[k1]) / np.log(k1 / k0)
                    k2 = min(2 * k1, n - 5); blo = (v[k1] - v[k2]) / np.log(k2 / k1)
                sp = [np.nan] * 4
                if np.isfinite(fit[0]):
                    sp = [(v[j - 1] - v[k0]) / (fit[1] * np.log(k0 / j)) for j in (1, 2, 5, 10)]
                rows.append(dict(frame=f, tod=tod[f], stat=s, band=b, n=n, nbox=len(boxes), m25=m25, m_all=mall, m_deep=mdeep,
                                 n_bg=int(bg.sum()), max_u_bg=float(u[bg].max()) if bg.any() else np.nan,
                                 fit_z0=fit[0], beta=fit[1], beta_hi=bhi, beta_lo=blo,
                                 **{'c%g' % t: c for t, c in zip(TS, cnt)},
                                 **{'sp%d' % j: x for j, x in zip((1, 2, 5, 10), sp)}))
    cols = list(rows[0].keys())
    with open(OUT + '/potcheck_rows.tsv', 'w') as fh:
        fh.write('\t'.join(cols) + '\n')
        for r in rows: fh.write('\t'.join(('%.5g' % r[c]) if isinstance(r[c], (float, np.floating)) else str(r[c]) for c in cols) + '\n')
    R = {c: np.array([r[c] for r in rows]) for c in cols}
    L = []; w = L.append
    w('# Proposition 6 check on own-statistic peaks (referee helper)\n')
    w('Frames: %d. Script: reviews/m_potcheck.py. Raw rows: /tmp/revM/potcheck_rows.tsv (one row per frame x stat x band).' % len(fids))
    w('Definitions: peaks = BandLaw(Z).pk[b] (Z in {V,Th}; Th after register(), identity since max_shift=0); u = BandLaw.evidence(pk, band=b) '
      '(z = max of M_b in a (2h+1) window, h=round(r_mid/3)). In box = (y,x) within target box enlarged by 2 px (inclusive). '
      'Rank = 1-based rank of the peak value M_b(y,x) among the n kept peaks. Note: the code anchors the tail at v[k0] with 0-based index, '
      'i.e. the 26th largest value (1-based), and k1 is also a 0-based index; I use the code as written.\n')
    w('Verification (`m_potcheck.py verify`, frames f0001 and f0120): the candidate array and U[:, :2] replicated here from statistics()/register()/BandLaw '
      'are identical to detect(rgb, lwir, return_all=True)[1]["cand"], ["U"][:, :2] (max abs diff 0.0). D uses the replicated U on all frames.\n')
    w('Caveats: the B nominal uses n (all peaks) while the observed count excludes the m_all in-box peaks (median 5-19 of 400 depending on case), so '
      'the nominal is overstated by at most m_all/n (a few %). For t near ln(n/25)=2.77, the count of u>t is pinned by construction (about 25 ranks minus in-box ones).\n')
    # ---- A
    w('## A. Peaks per mine (claim i)\n')
    w('Quantiles are min / q25 / median / q75 / max over frames.\n')
    w('| stat | band | n | m25 (top-25 in box) | m_all (any rank in box) | frames with box peaks at rank>25 | # such peaks | m25>=10 | m25>=15 | m25>=20 |')
    w('|---|---|---|---|---|---|---|---|---|---|')
    for s in ['V', 'Th']:
        for b in range(4):
            k = (R['stat'] == s) & (R['band'] == b)
            w('| %s | %d | %s | %s | %s | %d | %d | %d | %d | %d |' % (s, b, q(R['n'][k]), q(R['m25'][k]), q(R['m_all'][k]),
              (R['m_deep'][k] > 0).sum(), R['m_deep'][k].sum(), (R['m25'][k] >= 10).sum(), (R['m25'][k] >= 15).sum(), (R['m25'][k] >= 20).sum()))
    w('\nTarget boxes per frame: %s (total %d).' % (q(R['nbox'][(R['stat'] == 'V') & (R['band'] == 0)]), R['nbox'][(R['stat'] == 'V') & (R['band'] == 0)].sum()))
    w('m25 per frame summed over all 8 (stat,band) cases vs number of boxes is in the tsv.\n')
    w('Per target box: number of own-statistic peaks of the band inside the box (+2 px). Columns: share of boxes with 0 / 1 / 2 / 3+ peaks; max.\n')
    BR = np.array([(0 if s == 'V' else 1, b, c, h) for s, b, c, h in boxrows], float)
    cls = [(0, 6, '<6'), (6, 11, '6-11'), (11, 18, '11-18'), (18, 1e9, '>=18')]
    w('| stat | band | half-size class | #boxes | 0 | 1 | 2 | 3+ | max | mean |')
    w('|---|---|---|---|---|---|---|---|---|---|')
    for si, s in enumerate(['V', 'Th']):
        for b in range(4):
            for lo_, hi_, nm in [(0, 1e9, 'all')] + cls:
                k = (BR[:, 0] == si) & (BR[:, 1] == b) & (BR[:, 3] >= lo_) & (BR[:, 3] < hi_); c = BR[k, 2]
                if len(c) == 0: w('| %s | %d | %s | 0 | | | | | | |' % (s, b, nm)); continue
                w('| %s | %d | %s | %d | %.3f | %.3f | %.3f | %.3f | %d | %.2f |' % (s, b, nm, len(c), (c == 0).mean(), (c == 1).mean(), (c == 2).mean(), (c >= 3).mean(), c.max(), c.mean()))
    hsall = BR[(BR[:, 0] == 0) & (BR[:, 1] == 0), 3]
    w('\nBox half-size sqrt(h w)/2 over all boxes: %s; counts per class <6/6-11/11-18/>=18: %s\n' % (q(hsall), [int(((hsall >= a) & (hsall < c_)).sum()) for a, c_, _ in cls]))
    # ---- B
    w('## B. Calibration of the tail on background (own peaks not in any box)\n')
    w('Entry: observed count of u > t / nominal sum_frames n exp(-t)  [ratio]. ln(n/25) = %.2f for n=400: for t below it, u is a pure rank transform.\n' % np.log(400 / 25))
    def btable(sel, title):
        w('### ' + title + '\n')
        w('| stat | band | cases | ' + ' | '.join('t=%g' % t for t in TS) + ' |'); w('|---|---|---|' + '---|' * len(TS))
        for s in ['V', 'Th']:
            for b in range(4):
                k = sel & (R['stat'] == s) & (R['band'] == b); cells = []
                for t in TS:
                    o = R['c%g' % t][k].sum(); e = (R['n'][k] * np.exp(-t)).sum()
                    cells.append('%d/%.1f [%.2f]' % (o, e, o / e if e > 0 else np.nan))
                w('| %s | %d | %d | ' % (s, b, k.sum()) + ' | '.join(cells) + ' |')
        w('')
    allk = np.ones(len(R['n']), bool)
    btable(allk, 'B1. All frames')
    for t_ in ['morning', 'noon', 'afternoon']: btable(R['tod'] == t_, 'B2. Session %s' % t_)
    ref = R['m_all'] == 0
    w('B3 reference cases (m_all = 0) per (stat, band): ' + ', '.join('%s%d: %d' % (s, b, (ref & (R['stat'] == s) & (R['band'] == b)).sum()) for s in ['V', 'Th'] for b in range(4)) +
      '; frames with zero boxes: %d.\n' % (R['nbox'][(R['stat'] == 'V') & (R['band'] == 0)] == 0).sum())
    btable(ref, 'B3. Target-free reference (frame x band with no own peak in any box)')
    # pooled
    w('Pooled over all (stat,band), B1: ' + ', '.join('t=%g: %d/%.1f [%.2f]' % (t, R['c%g' % t].sum(), (R['n'] * np.exp(-t)).sum(), R['c%g' % t].sum() / (R['n'] * np.exp(-t)).sum()) for t in TS))
    w('\nPooled B3: ' + ', '.join('t=%g: %d/%.1f [%.2f]' % (t, R['c%g' % t][ref].sum(), (R['n'][ref] * np.exp(-t)).sum(), R['c%g' % t][ref].sum() / max((R['n'][ref] * np.exp(-t)).sum(), 1e-9)) for t in TS) + '\n')
    w('Max background u per case (quantiles over frames), B1: ' + '; '.join('%s%d: %s' % (s, b, q(R['max_u_bg'][(R['stat'] == s) & (R['band'] == b)])) for s in ['V', 'Th'] for b in range(4)) + '\n')
    # ---- C
    w('## C. Shape of the tail\n')
    w('beta_hi = (v[25]-v[k1])/ln(k1/25) (the lab beta), beta_lo = (v[k1]-v[k2])/ln(k2/k1), k2 = min(2 k1, n-5), 0-based indices, cases with n >= 300. Quantiles q25/median/q75 of beta_hi/beta_lo.\n')
    w('| stat | band | cases n>=300 | beta_hi/beta_lo q25 / med / q75 | median beta_hi | median beta_lo |'); w('|---|---|---|---|---|---|')
    for s in ['V', 'Th']:
        for b in range(4):
            k = (R['stat'] == s) & (R['band'] == b) & np.isfinite(R['beta_hi']) & np.isfinite(R['beta_lo']) & (R['beta_lo'] > 0)
            r_ = R['beta_hi'][k] / R['beta_lo'][k]
            w('| %s | %d | %d | %s | %.3g | %.3g |' % (s, b, k.sum(), q(r_, (25, 50, 75)), np.median(R['beta_hi'][k]) if k.any() else np.nan, np.median(R['beta_lo'][k]) if k.any() else np.nan))
    w('\nTop spacings on B3 reference cases: mean over cases of (v_(j) - v[25]) / (beta ln(25/j)), v_(j) = j-th largest (1-based), v[25] = the code anchor (26th largest). 1 = exponential; >1 heavier than fitted. Median in parentheses.\n')
    w('| stat | band | cases | j=1 | j=2 | j=5 | j=10 |'); w('|---|---|---|---|---|---|---|')
    for s in ['V', 'Th']:
        for b in range(4):
            k = ref & (R['stat'] == s) & (R['band'] == b) & np.isfinite(R['sp1'])
            w('| %s | %d | %d | ' % (s, b, k.sum()) + ' | '.join('%.2f (%.2f)' % (R['sp%d' % j][k].mean(), np.median(R['sp%d' % j][k])) if k.any() else 'n/a' for j in (1, 2, 5, 10)) + ' |')
    w('\nSame on all cases (incl. frames with mines in box), for comparison:\n')
    w('| stat | band | cases | j=1 | j=2 | j=5 | j=10 |'); w('|---|---|---|---|---|---|---|')
    for s in ['V', 'Th']:
        for b in range(4):
            k = (R['stat'] == s) & (R['band'] == b) & np.isfinite(R['sp1'])
            w('| %s | %d | %d | ' % (s, b, k.sum()) + ' | '.join('%.2f (%.2f)' % (R['sp%d' % j][k].mean(), np.median(R['sp%d' % j][k])) for j in (1, 2, 5, 10)) + ' |')
    # ---- D
    w('\n## D. Per-frame evidence of all candidates as the operator forms them (U[:,0]=u_V, U[:,1]=u_Th)\n')
    D = np.array([r[1:] for r in Drec], float)
    w('Quantiles over frames (min / q25 / median / q75 / max):\n')
    w('- number of candidates: %s' % q(D[:, 4]))
    w('- mean u_V: %s' % q(D[:, 0])); w('- mean u_Th: %s' % q(D[:, 1]))
    w('- share u_V = 0: %s' % q(D[:, 2])); w('- share u_Th = 0: %s' % q(D[:, 3]))
    for t_ in ['morning', 'noon', 'afternoon']:
        k = np.array([tod[r[0]] == t_ for r in Drec])
        w('- %s (%d frames): median mean u_V %.3f, mean u_Th %.3f, share0 V %.3f, Th %.3f' % (t_, k.sum(), *np.median(D[k, :4], 0)))
    w('')
    open(OUT + '/potcheck_result.md', 'w').write('\n'.join(L) + '\n')
    print('\n'.join(L))

if __name__ == '__main__':
    os.makedirs(PK, exist_ok=True)
    mode = sys.argv[1]
    if mode == 'compute':
        fids = sorted(os.path.basename(p) for p in glob.glob(LAB + '/data/f*'))
        todo = [f for f in fids if not os.path.exists(PK + '/%s.npz' % f)]
        with Pool(3) as p:
            for i, f in enumerate(p.imap_unordered(work, todo)): print(i, f, flush=True)
    elif mode == 'one': work(sys.argv[2])
    elif mode == 'verify': verify()
    elif mode == 'analyse': analyse()
