"""The errors of the sealed test (writer/test/, the organiser's run and count) and what the operator has at each of them.

    python3 -B test_errors.py            -> work/test_errors.txt, work/test_errors.pkl

Sources. The counts are the organiser's (test/<operator>/summary.json, errors_by_woman.csv, test_regions.json); this script
recounts them from the outputs with scripts/evaluate.py for the women whose targets were given (test/cases) and prints any
disagreement. What the operator has at an error is read from the tables of scripts/test_recent.py (the delivered operator on
the two recent images alone: objects, groups of each image, answer without the prior exam). The prior images of the test
were not given; a group that is answered without the prior exam and is absent from the scored answer was removed by a rule
of time, and which rule cannot be told.

Parts: (a) the four counts, three operators, training and test; (b) rates, with exact intervals and tests against the
training rates; (c) the margin of each woman with targets; (d) writer against the lab's final operator, image by image;
(e) every target not found; (f) every answer region that found none; (g) groups removed by the rules of time in the women
of test/cases; (h) images of the cases against the training images (objects per image, pixel size, scale of the tails).
Nothing is fitted, and no constant of the operator is read from the test."""
import os, sys, json, csv, math, pickle, glob
import numpy as np
from scipy import ndimage as ndi
from scipy.stats import binom, beta, fisher_exact

HERE = os.path.dirname(os.path.abspath(__file__)); WR = os.path.dirname(HERE); ROOT = os.path.dirname(WR)
sys.path.insert(0, HERE)
import evaluate as EV                       # noqa: E402
from run_one import load_operator          # noqa: E402

TEST = os.path.join(WR, 'test'); CASES = os.path.join(TEST, 'cases'); REC = os.path.join(WR, 'work', 'test', 'recent')
RECENT = ('CC_recent', 'MLO_recent'); LN7 = math.log(7.0)
OPS = (('round_1', 'lab, round 1'), ('lab_final', 'lab, final'), ('writer', 'writer'))
KINDS = ('women with a suspicious region left undiagnosed', 'women without one diagnosed', 'target regions not found',
         'answer regions that found none')
L = []


def P(*a):
    s = ' '.join(str(x) for x in a); print(s); L.append(s)


def ci(k, n, a=0.05):
    lo = 0.0 if k == 0 else beta.ppf(a/2, k, n-k+1); hi = 1.0 if k == n else beta.ppf(1-a/2, k+1, n-k)
    return lo, hi


def rate(k, n):
    lo, hi = ci(k, n)
    return f'{k}/{n} = {k/n:.3f} [{lo:.3f}, {hi:.3f}]'


def centroids(lab, scores, thr):
    out = []
    for k in range(1, len(scores)+1):
        if scores[k-1] < thr: continue
        m = lab == k
        if not m.any(): continue
        cy, cx = ndi.center_of_mass(m); out.append((float(cy), float(cx), float(scores[k-1])))
    return out


def grid_d(geo, px, y, x):
    q = geo['q']; off = geo['off']; d = geo['d']
    iy = np.clip(((np.asarray(y)-off[0]+0.5)*px/q).astype(int), 0, d.shape[0]-1)
    ix = np.clip(((np.asarray(x)-off[1]+0.5)*px/q).astype(int), 0, d.shape[1]-1)
    return d[iy, ix]


def dist_map(mask, px):
    return ndi.distance_transform_edt(~mask)*px


def at(D, y, x):
    iy = np.clip(np.rint(np.asarray(y)).astype(int), 0, D.shape[0]-1); ix = np.clip(np.rint(np.asarray(x)).astype(int), 0, D.shape[1]-1)
    return D[iy, ix]


def line_stats(p):
    """p (k, 2) mm: (largest extent, rms distance to the best line, ratio of the two principal standard deviations)."""
    if len(p) < 2: return 0.0, 0.0, 1.0
    c = p-p.mean(0); ev = np.linalg.eigvalsh(c.T @ c/len(p)); ev = np.maximum(ev, 0)
    D = np.hypot(p[:, None, 0]-p[None, :, 0], p[:, None, 1]-p[None, :, 1])
    return float(D.max()), float(np.sqrt(ev[0])), float(np.sqrt(ev[0]/max(ev[1], 1e-12)))


def main():
    op = load_operator(os.path.join(WR, 'operator')); G = sys.modules['groups']; V = sys.modules['views']
    cols = json.load(open(os.path.join(REC, 'columns.json')))['COLS']; C = {c: i for i, c in enumerate(cols)}
    NT = len(G.RADII)*len(G.THS)

    # ---------------------------------------------------------------- (0)
    ctl = sorted(glob.glob(os.path.join(WR, 'work', 'test', 'recent_train', 'w*'))); bad = 0
    for d in ctl:
        for n in RECENT:
            a = np.load(os.path.join(d, n+'.npz')); b = np.load(os.path.join(WR, 'work', 'runs', 'v_notime', os.path.basename(d), n+'.npz'))
            bad += not (np.array_equal(a['region_labels'], b['region_labels']) and np.allclose(a['region_scores'], b['region_scores'])
                        and a['mc'].shape == b['mc'].shape and np.allclose(a['mc'], b['mc']))
    P(f'(0) control of scripts/test_recent.py: the operator on the recent exam alone, on {len(ctl)} training women ({" ".join(os.path.basename(d) for d in ctl)}), '
      f'against the replay of the training tables without the prior exam (work/runs/v_notime): {2*len(ctl)} images, {bad} differ'); P('')

    # ---------------------------------------------------------------- (a)
    P('(a) the four kinds of error, each on its own (never added). Training: 38 women, 19 with targets, 39 target regions.')
    P('    Test: 60 women, 30 with targets, 64 target regions. Order: ' + ' / '.join(KINDS))
    S = {}
    for o, name in OPS:
        s = json.load(open(os.path.join(TEST, o, 'summary.json'))); e = s['errors (four kinds, never added together)']; S[o] = e
        P(f'    test      {name:14s}: ' + ' / '.join(str(e[k]) for k in KINDS) + f" | crashes {len(s['crashes'])}, over 30 min {len(s['over 30 min'])}, "
          f"over 4 GB {len(s['over 4 GB'])}, longest {s['longest_s']} s, largest memory {s['largest_memory_mb']} MB")
    TR = {}
    for f, name in ((os.path.join(ROOT, 'lab', 'organiser_runs', 'round_1'), 'lab, round 1'), (os.path.join(ROOT, 'lab', 'organiser_runs', 'round_2'), 'lab, final'),
                    (os.path.join(ROOT, 'organiser_run'), 'writer')):
        e = json.load(open(os.path.join(f, 'summary.json')))['errors (four kinds, never added together)']; TR[name] = e
        P(f'    training  {name:14s}: ' + ' / '.join(str(e[k]) for k in KINDS))
    rows = {o: {r['woman']: r for r in csv.DictReader(open(os.path.join(TEST, o, 'errors_by_woman.csv')))} for o, _ in OPS}
    W = rows['writer']; women = sorted(W)
    t = np.array([float(W[w]['time_s']) for w in women]); m = np.array([float(W[w]['peak_memory_mb']) for w in women])
    P(f'    writer on the test: time per woman median {np.median(t):.1f} s, max {t.max():.1f} s; peak memory median {np.median(m):.0f} MB, max {m.max():.0f} MB')

    # ---------------------------------------------------------------- (b)
    P(''); P('(b) rates of the writer operator: test, with exact 95 % intervals; training; Fisher exact test of training against test (two-sided)')
    TRN = {'women with a suspicious region left undiagnosed': (0, 19), 'women without one diagnosed': (3, 19), 'target regions not found': (5, 39)}
    TST = {'women with a suspicious region left undiagnosed': (S['writer'][KINDS[0]], 30), 'women without one diagnosed': (S['writer'][KINDS[1]], 30),
           'target regions not found': (S['writer'][KINDS[2]], 64)}
    for k in KINDS[:3]:
        a, b = TRN[k]; c, d = TST[k]; p = fisher_exact([[a, b-a], [c, d-c]])[1]
        P(f'    {k}: test {rate(c, d)}; training {rate(a, b)}; Fisher p = {p:.3f}')
    k10 = TST[KINDS[1]][0]
    P(f'    women without a target diagnosed: P(X >= {k10} | n = 30, p = 1/6) = {binom.sf(k10-1, 30, 1/6):.4f}; with p = 3/19: {binom.sf(k10-1, 30, 3/19):.4f}; '
      f'expected at 1/6: 5.0; at 3/19: {30*3/19:.1f}')
    TRg = json.load(open(os.path.join(TEST, 'writer', 'test_regions.json')))
    nreg = {w: {} for w in women}
    for r in TRg['regions']: nreg[r['woman']][r['view']] = r
    has = {w: W[w]['has_suspicious_region'] == 'True' for w in women}
    fa_no = sum(int(W[w]['false_regions']) for w in women if not has[w]); fa_yes = sum(int(W[w]['false_regions']) for w in women if has[w])
    P(f'    answer regions that found none: {fa_no+fa_yes} on 120 recent images = {(fa_no+fa_yes)/120:.3f} per image (training 16 on 76 = {16/76:.3f});')
    P(f'      in women without targets {fa_no} on 60 images = {fa_no/60:.3f} per image (training 6 on 38 = {6/38:.3f}); in women with targets {fa_yes} on 60 = {fa_yes/60:.3f} (training 10 on 38 = {10/38:.3f})')
    for nm, sel in (('without targets', [w for w in women if not has[w]]), ('with targets', [w for w in women if has[w]])):
        per = np.array([int(W[w]['false_regions']) for w in sel]); se = per.std(ddof=1)/math.sqrt(len(sel))
        P(f'      women {nm}: false regions per woman mean {per.mean():.2f} +- {se:.2f} (s.e. over women); women with at least one: {(per > 0).sum()} of {len(sel)}; '
          f'distribution {np.bincount(per).tolist()}')
    imgs_no = [(w, v) for w in women if not has[w] for v in ('CC', 'MLO')]
    k_img = sum(1 for w, v in imgs_no if len(nreg[w][v]['regions']) > 0)
    P(f'      images of women without targets with at least one answer region: {rate(k_img, len(imgs_no))} (training: 5 of 38)')
    sc_no = sorted(s for w, v in imgs_no for s, h in nreg[w][v]['regions'])
    P(f'      final scores of the {len(sc_no)} regions of women without targets: ' + ' '.join(f'{s:.2f}' for s in sc_no))
    P(f'      women without targets, highest final score per diagnosed woman: ' +
      ' '.join(f"{w}:{max(s for v in ('CC', 'MLO') for s, h in nreg[w][v]['regions']):.2f}" for w in women if not has[w] and W[w]['diagnosed'] == 'True'))

    # ---------------------------------------------------------------- (c)
    P(''); P('(c) women with targets: highest final score of an answer region that found a target (the margin of the diagnosis)')
    mar = []
    for w in women:
        if not has[w]: continue
        hit = [s for v in ('CC', 'MLO') for s, h in nreg[w][v]['regions'] if h]
        alls = [s for v in ('CC', 'MLO') for s, h in nreg[w][v]['regions']]
        mar.append((max(hit) if hit else -np.inf, w, len(hit), len(alls), int(W[w]['target_regions']), int(W[w]['target_regions_not_found'])))
    mar.sort()
    P('    ' + ' '.join(f'{w}:{s:.2f}' for s, w, *_ in mar))
    P(f'    women whose best region on a target scores under 0.5: {sum(1 for x in mar if x[0] < 0.5)} of {len(mar)}; under 1: {sum(1 for x in mar if x[0] < 1)}; '
      f'women found in one view only: {sum(1 for x in mar if x[2] == 1)}; women diagnosed by a region off the targets only: {sum(1 for x in mar if x[2] == 0 and x[3] > 0)}')
    P(f'    targets per woman: {np.bincount([x[4] for x in mar]).tolist()} (index = number of target regions); women with a target not found: {sum(1 for x in mar if x[5] > 0)}; '
      f'with all but one not found: {sum(1 for x in mar if x[5] == x[4]-1)}')

    # ---------------------------------------------------------------- (d)
    P(''); P('(d) writer against the lab\'s final operator on the 120 recent images (answer regions, by centroid within 3 px and score)')
    extra = {}
    ndiff = 0
    for w in women:
        for n in RECENT:
            za = np.load(os.path.join(TEST, 'writer', 'outputs', w, n+'.npz')); zb = np.load(os.path.join(TEST, 'lab_final', 'outputs', w, n+'.npz'))
            ca = centroids(za['region_labels'], za['region_scores'], float(za['region_threshold'])); cb = centroids(zb['region_labels'], zb['region_scores'], float(zb['region_threshold']))
            onlya = [a for a in ca if not any(math.hypot(a[0]-b[0], a[1]-b[1]) <= 3 for b in cb)]
            onlyb = [b for b in cb if not any(math.hypot(a[0]-b[0], a[1]-b[1]) <= 3 for a in ca)]
            chg = [(a, b) for a in ca for b in cb if math.hypot(a[0]-b[0], a[1]-b[1]) <= 3 and abs(a[2]-b[2]) > 1e-6]
            if onlya or onlyb or chg:
                ndiff += 1; extra[(w, n)] = onlya
                P(f'    {w} {n}: only writer {[(round(a[0]), round(a[1]), round(a[2], 2)) for a in onlya]}; only lab {[(round(b[0]), round(b[1]), round(b[2], 2)) for b in onlyb]}; '
                  f'score changed {[(round(a[0]), round(a[1]), round(b[2], 2), round(a[2], 2)) for a, b in chg]}')
            mca = za['mc']; mcb = zb['mc']
            if mca.shape != mcb.shape or (mca.size and not np.allclose(mca, mcb)):
                P(f'    {w} {n}: calcifications differ ({len(mca)} against {len(mcb)} rows; changed scores {int((~np.isclose(mca[:, 2], mcb[:, 2])).sum()) if mca.shape == mcb.shape else "-"})')
    P(f'    recent images whose regions differ: {ndiff} of 120')

    # ---------------------------------------------------------------- per case image
    cases = sorted(os.path.basename(d) for d in glob.glob(os.path.join(CASES, 'tst*')))
    P(''); P(f'cases given: {len(cases)} women ({sum(has[w] for w in cases)} with targets, {sum(not has[w] for w in cases)} without)')
    miss = []; false = []; removed = []; found = []; imgs = []; disagree = 0
    for w in cases:
        I = pickle.load(open(os.path.join(REC, w, 'internals.pkl'), 'rb')); geoV = {}; data = {}
        for n in RECENT:
            px = I['px'][n]; r = I[n]; o, Sc = r['o'], r['S']; geo = r['geo']
            z = np.load(os.path.join(TEST, 'writer', 'outputs', w, n+'.npz')); tz = np.load(os.path.join(CASES, w, n+'_target.npz'))
            tm = tz['region_mask']; mc = tz['mc_mask']
            nt, nmiss, nfa, ans = EV.image_errors(z['region_labels'], z['region_scores'], float(z['region_threshold']), tm, px)
            v = n.split('_')[0]; org = nreg[w][v]
            if (nt, nfa, len(ans)) != (org['n_target'], sum(1 for s, h in org['regions'] if not h), len(org['regions'])): disagree += 1; P('  DISAGREEMENT with the organiser:', w, n, nt, nfa, org)
            zr = np.load(os.path.join(REC, w, n+'.npz')); rec = centroids(zr['region_labels'], zr['region_scores'], float(zr['region_threshold']))
            zl = np.load(os.path.join(TEST, 'lab_final', 'outputs', w, n+'.npz')); labc = centroids(zl['region_labels'], zl['region_scores'], float(zl['region_threshold']))
            zone = o[:, C['dskin']] >= 6.0 if len(o) else np.zeros(0, bool)
            Z = geo['d'] >= 6.0; Az = float(Z.sum()*geo['q']**2)
            nS = {t: int((zone & (Sc >= t)).sum()) for t in G.THS}
            tl, _ = ndi.label(tm, np.ones((3, 3))); sl, ns = ndi.label(mc, np.ones((3, 3)))
            Dp = dist_map(mc, 1.0) if mc.any() else None
            gv = V.geometry(geo, px, op.D_ZONE); geoV[n] = gv
            groups = [dict(g) for g in r['regions']]
            for g in groups:
                g['alone'] = g['score']-math.log10(4.0); g['dn'] = V.nipple_distance(gv, g['cy'], g['cx']) if gv is not None else np.nan
                g['scored'] = next((a for a in ans if math.hypot(a['cy']-g['cy'], a['cx']-g['cx']) <= 3), None)
                g['notime'] = next((c for c in rec if math.hypot(c[0]-g['cy'], c[1]-g['cx']) <= 3), None)
            data[n] = dict(px=px, o=o, S=Sc, geo=geo, groups=groups, ans=ans, rec=rec, tl=tl, nt=nt, tm=tm, mc=mc, gv=gv)
            imgs.append(dict(w=w, n=n, px=px, Az=Az, nS=nS, n_obj=int(len(o)), has=has[w], n_ans=int((Sc >= LN7).sum()) if len(o) else 0))
            # targets
            for j in range(1, nt+1):
                T = tl == j; Dt = dist_map(T, px); hit = next((a for a in ans if a['hit'] == j), None)
                cy, cx = ndi.center_of_mass(T); area = float(T.sum()*px*px)
                near = (at(Dt, o[:, 0], o[:, 1]) <= 2.0) if len(o) else np.zeros(0, bool)
                st = [k for k in range(1, ns+1) if (T & (sl == k)).any()]; sd = sorted((math.sqrt(4*(sl == k).sum()/math.pi)*px for k in st), reverse=True)
                inz = near & zone; q = dict(w=w, n=n, j=j, area=area, cy=cy, cx=cx, strokes=len(st), sd=sd, px=px)
                q['k_all'] = int((near & (Sc >= -3)).sum()); q['k_band'] = int((near & ~zone & (Sc >= -3)).sum())
                q['dskin_c'] = float(grid_d(geo, px, cy, cx)); q['Sin'] = sorted((float(s) for s in Sc[inz & (Sc >= -3)]), reverse=True)
                for t in (-3.0, -1.5, 0.0, LN7):
                    sel = inz & (Sc >= t); k = int(sel.sum()); r3 = np.nan
                    if k >= 3:
                        p = o[sel][:, :2]*px; D = np.sort(np.hypot(p[:, None, 0]-p[None, :, 0], p[:, None, 1]-p[None, :, 1]), axis=1); r3 = float(D[:, 2].min())
                    q[('k', t)] = k; q[('r3', t)] = r3
                best = (np.inf, None)                                   # the quantity of failure F2, smallest over the tests
                for t in G.THS:
                    cen = np.nonzero(inz & (Sc >= t))[0]; allz = zone & (Sc >= t)
                    if len(cen) == 0: continue
                    pa = o[allz][:, :2]*px
                    for rr in G.RADII:
                        for c in cen:
                            k = int((np.hypot(*(pa-o[c, :2]*px).T) <= rr).sum())
                            if k < 3: continue
                            val = NT*nS[t]*binom.sf(k-2, nS[t]-1, min(math.pi*rr*rr/Az, 1.0))
                            if val < best[0]: best = (val, (t, rr, k, nS[t]))
                q['F2'] = best
                q['groups'] = [g for g in groups if at(Dt, g['cy'], g['cx']) <= 2.0]
                q['near_ans'] = min((float(at(Dt, a['cy'], a['cx'])) for a in ans), default=np.inf)
                q['near_grp'] = min(((float(at(Dt, g['cy'], g['cx'])), g) for g in groups), default=(np.inf, None), key=lambda x: x[0])
                q['hit'] = hit
                (found if hit else miss).append(q)
            # answer regions
            for a in ans:
                g = min(groups, key=lambda g: math.hypot(a['cy']-g['cy'], a['cx']-g['cx']), default=None)
                if g is not None and math.hypot(a['cy']-g['cy'], a['cx']-g['cx']) > 3: g = None
                a['w'] = w; a['n'] = n; a['px'] = px; a['g'] = g; a['in_lab'] = any(math.hypot(a['cy']-b[0], a['cx']-b[1]) <= 3 for b in labc)
                a['dskin'] = float(grid_d(geo, px, a['cy'], a['cx']))
                if g is None: a['rule'] = 'new body'
                else:
                    a['rule'] = 'pair' if a['score'] > g['alone']+1e-6 else 'single'
                    mem = g['mem']; pm = o[mem][:, :2]; a['k'] = int(g['k']); a['Smem'] = np.sort(Sc[mem])[::-1]
                    a['paint'] = int((at(Dp, pm[:, 0], pm[:, 1]) <= 6).sum()) if Dp is not None else 0
                    a['bodies'] = int((o[mem][:, C['body']] >= 0).sum()); a['line'] = line_stats(pm*px)
                    a['nbody_ids'] = len(set(int(b) for b in o[mem][:, C['body']] if b >= 0))
                if a['hit']: continue
                a['strokes15'] = 0
                if Dp is not None:
                    yy, xx = np.nonzero(mc); a['strokes15'] = len(set(sl[yy, xx][np.hypot(yy-a['cy'], xx-a['cx'])*px <= 7.5].tolist()))
                if nt:
                    Dt = dist_map(tm, px); a['d_target'] = float(at(Dt, a['cy'], a['cx']))
                else: a['d_target'] = np.inf
                false.append(a)
            for g in groups:
                if g['notime'] is not None and g['scored'] is None:
                    dT = float(at(dist_map(tm, px), g['cy'], g['cx'])) if nt else np.inf
                    removed.append(dict(w=w, n=n, g=g, d_target=dT, has=has[w]))
        # pairs in band, without the rules of time
        for n in RECENT:
            m = [x for x in RECENT if x != n][0]
            for g in data[n]['groups']:
                g['partners'] = [h for h in data[m]['groups'] if abs(h['dn']-g['dn']) <= V.TOL_V] if np.isfinite(g['dn']) else []
    if disagree == 0: P('recount of the cases with scripts/evaluate.py: agrees with the organiser on every image')

    # ---------------------------------------------------------------- (e)
    P(''); P(f'(e) target regions not found: {len(miss)} (organiser: {S["writer"][KINDS[2]]}); found in the cases: {len(found)}')
    P('    objects: those with S >= -3 within 2 mm of the region; zone = at 6 mm or more from the skin. F2 = smallest value over the tests of')
    P('    77 n(s) P(Bin(n(s)-1, pi r^2/|Z|) >= k-1), k counted about an object of the target (all objects of the zone in the disc); (s, r, k, n(s)).')
    for q in miss+found:
        tag = 'NOT FOUND' if q['hit'] is None else f"found {q['hit']['score']:.2f}"
        if q['hit'] is not None and q is found[0]: P(''); P('    the targets that are found, for comparison:')
        f2 = q['F2']; gs = q['groups']
        P(f"  {q['w']} {q['n'][:3].strip('_')} #{q['j']} {tag}: area {q['area']:.0f} mm2, skin {q['dskin_c']:.1f} mm; strokes {q['strokes']} "
          f"(diam mm: {' '.join(f'{d:.2f}' for d in q['sd'][:8])}{' ...' if len(q['sd']) > 8 else ''}); objects {q['k_all']} ({q['k_band']} in the band); "
          f"in zone k(-3) {q[('k', -3.0)]} k(-1.5) {q[('k', -1.5)]} k(0) {q[('k', 0.0)]} k(ln7) {q[('k', LN7)]}; r3(-3) {q[('r3', -3.0)]:.2f} mm; "
          f"scores {' '.join(f'{s:.1f}' for s in q['Sin'][:8])}")
        P(f"      F2 = {f2[0]:.3g} at {f2[1]}; groups at the target: " +
          ('; '.join(f"NFA {10**-g['score']:.3g} (alone {g['alone']:.2f}) k={g['k']} s={g['s']:.1f} r={g['r']:.1f} dn={g['dn']:.0f} mm, "
                     f"without time {'answered '+format(g['notime'][2], '.2f') if g['notime'] else 'not answered'}, scored {'yes' if g['scored'] else 'no'}, "
                     f"partners in band {[(round(h['score'], 2), 'kept' if h['scored'] else 'not in the scored answer') for h in g.get('partners', [])]}" for g in gs) or 'none')
          + f"; nearest scored region {q['near_ans']:.1f} mm; nearest group {q['near_grp'][0]:.1f} mm")

    # ---------------------------------------------------------------- (f)
    P(''); P(f'(f) answer regions that found none: {len(false)} (organiser: {S["writer"][KINDS[3]]})')
    P('    rule: single (NFA <= 1/4 alone), pair, new body. k members; S>=ln7: members answered alone; paint: members within 6 px of the paint;')
    P('    bodies: members that are bodies; extent, rms: largest distance between members and rms distance to their best line (mm); ratio of the principal s.d.;')
    P('    strokes15: painted strokes in the tile of 15 mm; target: distance to the nearest target (mm); lab: also answered by the lab\'s final operator.')
    for a in sorted(false, key=lambda a: (a['w'], a['n'], -a['score'])):
        if a['g'] is None:
            P(f"  {a['w']} {a['n'][:3].strip('_')} score {a['score']:.2f} NEW BODY at ({a['cy']:.0f},{a['cx']:.0f}); skin {a['dskin']:.1f}; target {a['d_target']:.1f}; lab {a['in_lab']}"); continue
        g = a['g']
        P(f"  {a['w']} {a['n'][:3].strip('_')} score {a['score']:.2f} {a['rule']:6s} alone {g['alone']:.2f} k={a['k']} s={g['s']:.1f} r={g['r']:.1f} | S>=ln7 {int((a['Smem'] >= LN7).sum())} "
          f"paint {a['paint']} bodies {a['bodies']} ({a['nbody_ids']} distinct) | extent {a['line'][0]:.1f} rms {a['line'][1]:.2f} ratio {a['line'][2]:.2f} | strokes15 {a['strokes15']} "
          f"skin {a['dskin']:.1f} target {a['d_target']:.1f} lab {a['in_lab']} | without time {'yes' if g['notime'] else 'NO'}")
    by = {}
    for a in false: by[a['rule']] = by.get(a['rule'], 0)+1
    P(f'    by rule: {by}; not answered by the lab\'s final operator: {sum(1 for a in false if not a["in_lab"])}')
    P(f'    inside a target or within 2 mm of it (a second region of a found target): {sum(1 for a in false if a["d_target"] <= 2.0)}; within 15 mm of a target: {sum(1 for a in false if a["d_target"] <= 15.0)}')
    fg = [a for a in false if a['g'] is not None]
    P(f'    members at the paint: all members {sum(1 for a in fg if a["paint"] == a["k"])}, more than half {sum(1 for a in fg if a["paint"] > a["k"]/2)}, none {sum(1 for a in fg if a["paint"] == 0)} (of {len(fg)})')
    P(f'    threshold of the group s = -3: {sum(1 for a in fg if a["g"]["s"] <= -3)}; s >= 0: {sum(1 for a in fg if a["g"]["s"] >= 0)}; k = 3: {sum(1 for a in fg if a["k"] == 3)}; k >= 6: {sum(1 for a in fg if a["k"] >= 6)}')
    P(f'    in women without targets: {sum(1 for a in false if not has[a["w"]])}; in women with targets: {sum(1 for a in false if has[a["w"]])}')

    # ---------------------------------------------------------------- (g)
    P(''); P(f'(g) groups answered without the prior exam and absent from the scored answer (removed by a rule of time, or left without a partner by one): {len(removed)}')
    for x in removed:
        g = x['g']
        P(f"  {x['w']} {x['n'][:3].strip('_')} without time {g['notime'][2]:.2f} (alone {g['alone']:.2f}) k={g['k']} s={g['s']:.1f} r={g['r']:.1f}; nearest target {x['d_target']:.1f} mm; woman with targets {x['has']}")
    P(f"    in a target (within 2 mm): {sum(1 for x in removed if x['d_target'] <= 2)}; elsewhere: {sum(1 for x in removed if x['d_target'] > 2)}, of which in women without targets {sum(1 for x in removed if not x['has'])}")
    newb = [a for d in [false] for a in d if a['g'] is None]
    allans = [(w, n) for w in cases for n in RECENT]
    P(f'    regions of the scored answer with no group at their place (new bodies): among the false ones {len(newb)}; among the regions that found a target: '
      f'{sum(1 for q in found if q["hit"].get("g") is None)}')
    onlyscored = [(q['w'], q['n']) for q in found if q['hit'].get('g') is not None and q['hit']['g']['notime'] is None]
    P(f'    regions of the scored answer on a target whose group is not answered without the prior exam: {onlyscored}')

    # ---------------------------------------------------------------- (h)
    P(''); P('(h) the recent images of the cases against the 76 recent training images (tables of work/runs/final)')
    tr = []
    for d in sorted(glob.glob(os.path.join(WR, 'work', 'runs', 'final', 'w*'))):
        I = pickle.load(open(os.path.join(d, 'internals.pkl'), 'rb'))
        for n in RECENT:
            o = I[n]['o']; Sc = I[n]['S']; zone = o[:, C['dskin']] >= 6.0
            tr.append({t: int((zone & (Sc >= t)).sum()) for t in (-3.0, -1.5, 0.0, 1.5)} | {'px': I['px'][n], 'ans': int((Sc >= LN7).sum())})
    for t in (-3.0, -1.5, 0.0, 1.5):
        a = np.array([x[t] for x in tr]); b = np.array([x['nS'][t] for x in imgs]); bn = np.array([x['nS'][t] for x in imgs if not x['has']])
        P(f'    n({t:4.1f}) per image: training median {np.median(a):.0f} (quartiles {np.percentile(a, 25):.0f}, {np.percentile(a, 75):.0f}); test cases median {np.median(b):.0f} '
          f'({np.percentile(b, 25):.0f}, {np.percentile(b, 75):.0f}); test cases without targets median {np.median(bn):.0f}')
    P(f"    pixel sizes of the test cases: {sorted(set(round(x['px'], 6) for x in imgs))}; of the training: {sorted(set(round(x['px'], 6) for x in tr))}")
    a = np.array([x['ans'] for x in tr]); b = np.array([x['n_ans'] for x in imgs])
    P(f'    objects with S >= ln 7 per image: training mean {a.mean():.1f}, median {np.median(a):.0f}; test cases mean {b.mean():.1f}, median {np.median(b):.0f}')
    allmc = []
    for w in women:
        for n in RECENT:
            z = np.load(os.path.join(TEST, 'writer', 'outputs', w, n+'.npz')); allmc.append((has[w], w in cases, int((z['mc'][:, 2] >= float(z['mc_threshold'])).sum()) if len(z['mc']) else 0,
                                                                                         int((z['mc'][:, 2] >= -3).sum()) if len(z['mc']) else 0))
    A = np.array(allmc, float)
    P(f'    all 120 recent test images (from the scored outputs; no zone): calcifications answered per image mean {A[:, 2].mean():.1f} (training 1306/152 = 8.6 over all images); '
      f'objects with S >= -3 median {np.median(A[:, 3]):.0f}; in the 60 images of women without targets: answered mean {A[A[:, 0] == 0, 2].mean():.1f}, objects median {np.median(A[A[:, 0] == 0, 3]):.0f}')
    open(os.path.join(WR, 'work', 'test_errors.txt'), 'w').write('\n'.join(L)+'\n')
    for a in false+[q['hit'] for q in found]:
        if a.get('g') is not None: a['g'] = {k: v for k, v in a['g'].items() if k not in ('partners', 'scored')}
    pickle.dump(dict(miss=[{k: v for k, v in q.items() if k not in ('groups', 'near_grp', 'hit')} for q in miss],
                     false=false), open(os.path.join(WR, 'work', 'test_errors.pkl'), 'wb'))


if __name__ == '__main__':
    main()
