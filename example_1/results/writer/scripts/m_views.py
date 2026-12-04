"""H7: the two-view pairing step of the final operator (views.py, operator.answer lines 126-139), measured on the training data.

    NUMBA_NUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python3 -B writer/scripts/m_views.py \
        [<runs_dir> [<out_txt> [<operator_dir>]]]
    defaults: writer/work/runs/final, writer/work/m_views.txt, writer/operator
    (the operator directory is only read: its *.py are loaded with replay.load_operator; to avoid any __pycache__ inside
    writer/operator, point <operator_dir> at a copy, e.g. writer/work/tmp_m_views/op, which is what was run.)

Input: <runs_dir>/wNN/internals.pkl and <runs_dir>/wNN/<image>.npz (run_one.py), data/wNN/<image>.json and _target.npz.
The back end of the operator is replayed from the saved tables exactly as replay.py does (saved single-image groups, saved
places): operator.answer(res, px, vr, key, 'recent', time=True) is called, and views.pairs is wrapped (not changed) to record
the candidate groups that answer() submits to it (the groups still alive after the time rules: frame rules / unchanged), the
two geometries and the list of in-band pairs with their scores. The final scores returned by answer() are checked against the
saved region_scores of the run. The one-to-one greedy of answer() (most significant pair first) is repeated on the recorded
list only to know which pair was accepted; the result is checked against the final scores answer() returned.
"pair score" = the value answer() assigns: views.pairs score - log10(1/E_PAIR). "single final" = score - log10(2/E_SINGLE).
A group / region is "in a target" when its centre (group centroid cy, cx, rounded) lies inside a target region or within 2 mm
(the distance rule of evaluate.py). For (c) the answer regions are matched to targets by evaluate.image_errors on the saved
outputs; "found only thanks to the pair" = found with all answers, not found when the pair-only answers are removed (their
scores set below threshold, the drawn labels unchanged).
(a) target regions (8-connected components of region_mask) of the recent images: nipple distance of their centroid with
    views.geometry / views.nipple_distance (operator's nipple, operator's frame); women with targets in both views; several
    regions per view are paired by minimum total |difference| (linear_sum_assignment). Nipple prominence from
    temporal.nipple(geo['d'] > 0, q, full=True) per recent image.
(b) f = max(views.band(gB, xa), views.band(gA, xb)) for every (CC group, MLO group) of the candidates of the final run.
(c) final answer regions on the recent images: single (single final >= 0), pair-only (single final < 0, pair score >= 0), new body.
(d) exchanged women: CC_recent of woman a with MLO_recent of woman b != a, all 38 x 37 ordered combinations, each image with its
    own geometry, only the candidate groups (alive after the time rules of their own woman) outside target regions; answer() is
    called on the two-image exam with time=False (the groups are already filtered) and views.pairs recorded as above. Same for
    a = b (the women's own exams, groups outside targets). A pair is "answered" when accepted by the one-to-one greedy with pair
    score >= 0. Deterministic (no random numbers)."""
import sys, os, glob, json, pickle, math
import numpy as np
from scipy import ndimage as ndi
from scipy.optimize import linear_sum_assignment

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import replay                                           # load_operator (read only)
import evaluate                                         # image_errors

RUNS = os.path.join(ROOT, 'writer', 'work', 'runs', 'final')
OUT = os.path.join(ROOT, 'writer', 'work', 'm_views.txt')
OPDIR = os.path.join(ROOT, 'writer', 'operator')
NAMES = ('CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior'); RECENT = ('CC_recent', 'MLO_recent')

lines = []
def P(*a):
    s = ' '.join(str(x) for x in a); lines.append(s); print(s)


def q(x, ps=(0, 25, 50, 75, 90, 100)):
    x = np.asarray(x, float)
    if len(x) == 0: return 'n=0'
    return f'n={len(x)} ' + ' '.join(f'q{p}={np.percentile(x, p):.3g}' for p in ps)


def build_res(z):
    """as replay.replay's analyse: the dict of operator.analyse from the saved tables."""
    res = {}
    for n in NAMES:
        if n not in z: continue
        r = z[n]; geo = r['geo']
        if len(r['o']) == 0:
            res[n] = dict(o=r['o'], S=np.zeros(0), alive=np.zeros(0, bool), regions=[], geo=geo, ib=np.zeros(0, np.int64), pl=None)
            continue
        pl = dict(r['pl']); pl['geo'] = geo
        res[n] = dict(o=r['o'], S=r['S'], alive=np.ones(len(r['o']), bool), regions=[dict(g) for g in r['regions']], geo=geo,
                      ib=r['ib'], pl=pl)
    return res


def greedy(pr, E_PAIR):
    """the loop of operator.answer over the sorted pairs (repeated only to know which pair was accepted)."""
    ua = set(); ub = set(); acc = []
    for ia, ib, sc in sorted(pr, key=lambda t: -t[2]):
        if ia in ua or ib in ub: continue
        ua.add(ia); ub.add(ib); acc.append((ia, ib, sc-math.log10(1/E_PAIR)))
    return acc


def main():
    a = sys.argv[1:]
    runs = os.path.abspath(a[0]) if len(a) > 0 else RUNS
    out = os.path.abspath(a[1]) if len(a) > 1 else OUT
    opdir = os.path.abspath(a[2]) if len(a) > 2 else OPDIR
    op = replay.load_operator(opdir)
    views = sys.modules['views']; temporal = sys.modules['temporal']
    REC = []; orig = views.pairs

    def pairs(regsA, gA, regsB, gB, tol=views.TOL_V):
        o = orig(regsA, gA, regsB, gB, tol); REC.append(dict(A=regsA, gA=gA, B=regsB, gB=gB, out=list(o)))
        return o
    views.pairs = pairs
    L4 = math.log10(2/op.E_SINGLE); LP = math.log10(1/op.E_PAIR)
    P(f'm_views: runs={runs} operator={opdir}')
    P(f'constants: TOL_V={views.TOL_V} mm, E_SINGLE={op.E_SINGLE}, E_PAIR={op.E_PAIR}, single final = score - {L4:.4f}, pair score = views score - {LP:.4f}')

    women = sorted(os.path.basename(d) for d in glob.glob(os.path.join(runs, 'w*')))
    W = {}
    nmis = 0
    for w in women:
        z = pickle.load(open(os.path.join(runs, w, 'internals.pkl'), 'rb'))
        res = build_res(z); px = {n: float(z['px'][n]) for n in res}
        meta = {n: json.load(open(os.path.join(ROOT, 'data', w, n+'.json'))) for n in res}
        vr = {n: op._view_round(n, meta[n]) for n in res}; key = {vr[n]: n for n in res}
        for k in ('LOG', 'INFO', 'DISMISSED'): getattr(op, k).clear()
        REC.clear()
        ans = op.answer(res, px, vr, key, 'recent', time=True)
        rec = REC[0] if REC else None
        D = dict(res=res, px=px, vr=vr, ans=ans, rec=rec, tmask={}, dist={}, geom={}, saved={})
        for n in RECENT:
            if n not in res or res[n] is None: continue
            t = np.load(os.path.join(ROOT, 'data', w, n+'_target.npz'))['region_mask']; D['tmask'][n] = t
            D['dist'][n] = ndi.distance_transform_edt(~t) * px[n] if t.any() else None
            D['geom'][n] = views.geometry(res[n]['geo'], px[n], op.D_ZONE)
            s = np.load(os.path.join(runs, w, n+'.npz')); D['saved'][n] = s
            fin = np.array([g['final'] for g in ans.get(n, [])], float)
            if len(fin) != len(s['region_scores']) or not np.allclose(fin, s['region_scores']): nmis += 1
        W[w] = D
    P(f'replay check: images whose replayed final scores differ from the saved region_scores: {nmis} of {sum(len(D["saved"]) for D in W.values())}')

    def intarget(D, n, cy, cx):
        dm = D['dist'].get(n)
        if dm is None: return False
        y = min(max(int(round(cy)), 0), dm.shape[0]-1); x = min(max(int(round(cx)), 0), dm.shape[1]-1)
        return bool(dm[y, x] <= 2.0)

    # ---------------- (a) geometry ----------------
    P('\n(a) GEOMETRIC ASSUMPTION: nipple distance of target-region centroids, CC vs MLO (views.geometry / nipple_distance)')
    diffs = []; nboth = 0; nmulti = 0; none = []
    for w, D in W.items():
        dn = {}
        for n in RECENT:
            t = D['tmask'].get(n)
            if t is None or not t.any(): continue
            tl, nt = ndi.label(t, structure=np.ones((3, 3)))
            cen = ndi.center_of_mass(t, tl, range(1, nt+1))
            dn[n] = [views.nipple_distance(D['geom'][n], cy, cx) for cy, cx in cen]
        if len(dn) == 1: none.append(f'{w}:{list(dn)[0]}({len(list(dn.values())[0])})')
        if len(dn) < 2: continue
        nboth += 1; xa, xb = np.array(dn['CC_recent']), np.array(dn['MLO_recent'])
        C = np.abs(xa[:, None]-xb[None, :]); i, j = linear_sum_assignment(C)
        if len(xa) > 1 or len(xb) > 1: nmulti += 1
        for u, v in zip(i, j): diffs.append(xb[v]-xa[u])
        P(f'  {w}: CC targets {len(xa)} dn=' + ','.join(f'{x:.1f}' for x in xa) + f' | MLO targets {len(xb)} dn=' +
          ','.join(f'{x:.1f}' for x in xb) + ' | paired MLO-CC = ' + ','.join(f'{xb[v]-xa[u]:+.1f}' for u, v in zip(i, j)) +
          (' (several per view: paired by min total |diff|)' if len(xa) > 1 or len(xb) > 1 else ''))
    ad = np.abs(diffs)
    P(f'  women with targets in both recent views: {nboth} ({nmulti} with several regions in a view); women with targets in one view only: {len(none)} {none}')
    P(f'  |difference| (mm): {len(ad)} pairs, median {np.median(ad):.2f}, q0.9 {np.percentile(ad, 90):.2f}, max {ad.max():.2f}; '
      f'within TOL_V={views.TOL_V:.0f} mm: {(ad <= views.TOL_V).sum()}/{len(ad)} = {np.mean(ad <= views.TOL_V):.3f}; '
      f'signed MLO-CC median {np.median(diffs):+.2f}')
    proms = []; low = []
    for w, D in W.items():
        for n in RECENT:
            if n not in D['geom']: continue
            geo = D['res'][n]['geo']; nip, side, prom, txt = temporal.nipple(geo['d'] > 0, geo['q'], full=True)
            proms.append(prom)
            if prom <= 0 or prom < 5: low.append(f'{w}/{n} prom={prom:.2f} ({txt})')
    P(f'  nipple prominence (temporal.nipple full=True), recent images: min {min(proms):.2f} mm; {q(proms, (0, 10, 25, 50, 75, 100))}')
    P(f'  images with prominence 0: {sum(p <= 0 for p in proms)}; under 5 mm (incl. 0): {len(low)}')
    for s in low: P('    ' + s)

    # ---------------- (b) band share ----------------
    P('\n(b) BAND SHARE f of the candidate pairs (groups alive after the time rules, as answer() submits them to views.pairs)')
    allf = []; inband_f = []; inband_sc = []; ncand = 0; nin = 0; viol = 0; lbviol = 0; answered = []; ncandg = {n: 0 for n in RECENT}
    nwomen_pairs = 0
    for w, D in W.items():
        r = D['rec']
        if r is None: continue
        A, B, gA, gB = r['A'], r['B'], r['gA'], r['gB']
        ncandg['CC_recent'] += len(A); ncandg['MLO_recent'] += len(B)
        if gA is None or gB is None: continue
        xa = [views.nipple_distance(gA, g['cy'], g['cx']) for g in A]; xb = [views.nipple_distance(gB, g['cy'], g['cx']) for g in B]
        if A and B: nwomen_pairs += 1
        sco = {(i, j): sc-LP for i, j, sc in r['out']}
        for i in range(len(A)):
            for j in range(len(B)):
                f = max(views.band(gB, xa[i]), views.band(gA, xb[j])); allf.append(f); ncand += 1
                if (i, j) in sco:
                    nin += 1; inband_f.append(f); s = sco[(i, j)]; inband_sc.append(s)
                    if f <= 0.5 and s < 0: viol += 1
                    if s < -math.log10(2*f)-1e-9: lbviol += 1
        acc = greedy(r['out'], op.E_PAIR)
        for ia, ib, s in acc:                                    # check: the finals returned by answer()
            assert A[ia]['final'] >= s-1e-9 and B[ib]['final'] >= s-1e-9
            if s < 0: continue
            ga, gb = A[ia], B[ib]
            f = max(views.band(gB, xa[ia]), views.band(gA, xb[ib]))
            answered.append((w, ga, gb, xa[ia], xb[ib], f, s, intarget(D, 'CC_recent', ga['cy'], ga['cx']), intarget(D, 'MLO_recent', gb['cy'], gb['cx'])))
    allf = np.array(allf); inband_f = np.array(inband_f); inband_sc = np.array(inband_sc)
    P(f'  candidate groups: CC {ncandg["CC_recent"]}, MLO {ncandg["MLO_recent"]}; women with >= 1 candidate in each view: {nwomen_pairs}')
    P(f'  candidate pairs (CC group x MLO group): {ncand}; in the band (|dn diff| <= TOL_V): {nin} = {nin/max(ncand,1):.3f}')
    P(f'  f over all candidate pairs: min {allf.min():.3f} q25 {np.percentile(allf,25):.3f} median {np.median(allf):.3f} q75 {np.percentile(allf,75):.3f} max {allf.max():.3f}; '
      f'share f>0.45 {np.mean(allf>0.45):.3f}, f>0.5 {np.mean(allf>0.5):.3f}')
    if nin:
        P(f'  f over in-band pairs:       min {inband_f.min():.3f} q25 {np.percentile(inband_f,25):.3f} median {np.median(inband_f):.3f} q75 {np.percentile(inband_f,75):.3f} max {inband_f.max():.3f}; '
          f'share f>0.45 {np.mean(inband_f>0.45):.3f}, f>0.5 {np.mean(inband_f>0.5):.3f}')
        k = int(np.argmin(inband_sc))
        P(f'  in-band pairs with f <= 1/2: {(inband_f <= 0.5).sum()}, of them with pair score < 0 (violations of "f <= 1/2 => pair score >= 0"): {viol}')
        P(f'  pairs below the bound -log10(2f): {lbviol}; smallest pair score among in-band pairs: {inband_sc[k]:.3f} at f={inband_f[k]:.3f} (-log10(2f)={-math.log10(2*inband_f[k]):.3f})')
        P(f'  in-band pairs with pair score >= 0: {(inband_sc >= 0).sum()} of {nin}')
    P(f'  pairs answered (accepted one-to-one, pair score >= 0): {len(answered)}')
    P('    woman | CC group (cy,cx) px, score a, single final | MLO group (cy,cx), score b, single final | dn CC, dn MLO (mm) | f | pair score | CC in target, MLO in target')
    for w, ga, gb, da, db, f, s, ta, tb in answered:
        P(f'    {w} | ({ga["cy"]:.0f},{ga["cx"]:.0f}) a={ga["score"]:.2f} sf={ga["score"]-L4:.2f} | ({gb["cy"]:.0f},{gb["cx"]:.0f}) b={gb["score"]:.2f} sf={gb["score"]-L4:.2f}'
          f' | {da:.1f}, {db:.1f} | f={f:.3f} | {s:.2f} | {int(ta)}, {int(tb)}')

    # ---------------- (c) what the pair adds ----------------
    P('\n(c) WHAT THE PAIR STEP ADDS: final answer regions on the recent images (matched to targets by evaluate.image_errors)')
    cnt = {c: [0, 0] for c in ('single', 'pair', 'new')}; perw = []; only_pair_t = []; false_pair = []
    wdiag = [0, 0]                                    # women diagnosed only through pair-only regions: [with targets, without]
    for w, D in W.items():
        row = {c: [0, 0] for c in cnt}; regs_all = 0; regs_nonpair = 0; has_t = False
        for n in RECENT:
            if n not in D['saved']: continue
            s = D['saved'][n]; lab, sc, thr = s['region_labels'], s['region_scores'], float(s['region_threshold'])
            cand = D['rec']['A'] if n == 'CC_recent' else D['rec']['B']
            cat = []
            for g in D['ans'].get(n, []):
                if not any(g is c for c in cand): cat.append('new')
                elif g['score']-L4 >= 0: cat.append('single')
                else: cat.append('pair')
            nt, miss, fa, al = evaluate.image_errors(lab, sc, thr, D['tmask'][n], D['px'][n])
            has_t |= nt > 0
            for x in al:
                c = cat[x['k']-1]; row[c][0 if x['hit'] else 1] += 1; cnt[c][0 if x['hit'] else 1] += 1
                regs_all += 1; regs_nonpair += c != 'pair'
                if c == 'pair' and not x['hit']: false_pair.append(f'{w}/{n} ({x["cy"]:.0f},{x["cx"]:.0f}) final={x["score"]:.2f} ' + (f'nearest target {x["dist_mm"]:.1f} mm' if 'dist_mm' in x else 'no target in the image'))
            sc2 = sc.copy()
            for k, c in enumerate(cat):
                if c == 'pair': sc2[k] = -np.inf
            hit1 = {x['hit'] for x in al if x['hit']}
            hit2 = {x['hit'] for x in evaluate.image_errors(lab, sc2, thr, D['tmask'][n], D['px'][n])[3] if x['hit']}
            for t in sorted(hit1-hit2): only_pair_t.append(f'{w}/{n} target {t}')
        if regs_all and not regs_nonpair: wdiag[0 if has_t else 1] += 1
        if any(sum(v) for v in row.values()):
            perw.append(f'  {w} (targets {"yes" if has_t else "no"}): ' + ', '.join(f'{c} {row[c][0]} hit/{row[c][1]} false' for c in row if sum(row[c])))
    for c in cnt: P(f'  {c:6s}: {cnt[c][0]} found a target, {cnt[c][1]} found none')
    P(f'  targets found only thanks to the pair: {len(only_pair_t)} {only_pair_t}')
    P(f'  false regions made only by the pair: {len(false_pair)}')
    for s in false_pair: P('    ' + s)
    P(f'  women whose only recent answers are pair-only: {wdiag[0]} with targets, {wdiag[1]} without targets')
    P('  by woman (answer regions on the recent images):')
    for s in perw: P(s)

    # ---------------- (d) exchanged women ----------------
    P('\n(d) NULL WITH EXCHANGED WOMEN: CC_recent of woman a x MLO_recent of woman b, candidate groups outside targets only')
    outg = {}
    for w, D in W.items():
        if D['rec'] is None: continue
        outg[(w, 'CC_recent')] = [g for g in D['rec']['A'] if not intarget(D, 'CC_recent', g['cy'], g['cx'])]
        outg[(w, 'MLO_recent')] = [g for g in D['rec']['B'] if not intarget(D, 'MLO_recent', g['cy'], g['cx'])]
    P(f'  candidate groups outside targets: CC {sum(len(v) for (w, n), v in outg.items() if n == "CC_recent")}, '
      f'MLO {sum(len(v) for (w, n), v in outg.items() if n == "MLO_recent")}')
    ws = [w for w in W if (w, 'CC_recent') in outg]

    def exam(wa, wb):
        Da, Db = W[wa], W[wb]
        res = {}; px = {}; vr = {}
        for w, n, Dx in ((wa, 'CC_recent', Da), (wb, 'MLO_recent', Db)):
            r = dict(Dx['res'][n]); r['regions'] = [dict(g) for g in outg[(w, n)]]; res[n] = r
            px[n] = Dx['px'][n]; vr[n] = Dx['vr'][n]
        key = {vr[n]: n for n in res}
        REC.clear(); ans = op.answer(res, px, vr, key, 'recent', time=False)
        r = REC[0]; acc = greedy(r['out'], op.E_PAIR)
        A, B = r['A'], r['B']
        for ia, ib, s in acc: assert A[ia]['final'] >= s-1e-9 and B[ib]['final'] >= s-1e-9
        nans = sum(1 for _, _, s in acc if s >= 0)
        nadd = sum(1 for ia, ib, s in acc if s >= 0 and min(A[ia]['score'], B[ib]['score'])-L4 < 0)
        fs = []; scs = [sc-LP for _, _, sc in r['out']]
        if r['gA'] is not None and r['gB'] is not None:
            xa = [views.nipple_distance(r['gA'], g['cy'], g['cx']) for g in A]; xb = [views.nipple_distance(r['gB'], g['cy'], g['cx']) for g in B]
            for ia, ib, sc in r['out']:
                fs.append(max(views.band(r['gB'], xa[ia]), views.band(r['gA'], xb[ib])))
        return nans, nadd, len(r['out']), len(A)*len(B), fs, scs
    for label, combos in (('exchanged (a != b, all ordered pairs)', [(x, y) for x in ws for y in ws if x != y]),
                          ('own exams (a = b)', [(x, x) for x in ws])):
        N = []; NA = []; NI = 0; NC = 0; F = []; SC = []
        for x, y in combos:
            nans, nadd, ni, nc, fs, scs = exam(x, y); N.append(nans); NA.append(nadd); NI += ni; NC += nc; F += fs; SC += scs
        N = np.array(N); NA = np.array(NA)
        P(f'  {label}: {len(combos)} exams; candidate pairs {NC}, in band {NI} ({NI/max(NC,1):.3f})')
        P(f'    pairs answered per exam: mean {N.mean():.4f} (s.e. {N.std(ddof=1)/np.sqrt(len(N)) if len(N) > 1 else float("nan"):.4f}, exams not independent) '
          f'vs allowance E_PAIR = {op.E_PAIR}; share of exams with >= 1 answered pair {np.mean(N >= 1):.4f}; max {N.max()}')
        P(f'    ... of which pairs where at least one group is not answered on its own image (single final < 0): mean {NA.mean():.4f}, '
          f'share of exams {np.mean(NA >= 1):.4f}')
        if F:
            F = np.array(F); SC = np.array(SC)
            P(f'    f of in-band pairs: {q(F, (0, 25, 50, 75, 100))}; share f > 0.5 {np.mean(F > 0.5):.3f}')
            P(f'    in-band pairs with pair score >= 0: {(SC >= 0).sum()} of {len(SC)} (before one-to-one); with f <= 1/2 and pair score < 0: {((F <= 0.5) & (SC < 0)).sum()}; '
              f'smallest pair score {SC.min():.3f} at f={F[np.argmin(SC)]:.3f}')
    open(out, 'w').write('\n'.join(lines)+'\n')


if __name__ == '__main__':
    main()
