# Reviewer M2, Part B (2/2). pair_null.py : the two-view step under exchange of partners, from /tmp/M2/pairs/<w>.pkl (pair_dump.py).
# For each round (prior, recent) and ordered pair of women (i, j) the synthetic exam X(i, j) = (CC of i, MLO of j): the operator's
# own pair step (views.pairs of operators/final, most significant pair first, one to one, threshold pair score - log10(1/E_PAIR) >= 0)
# on the groups handed to the pair step (after the time rules), with each image's own nipple geometry. X(i, i) = the own exam.
# A region answers ONLY through a pair when its single final score a - log10(2/E_SINGLE) < 0 and the pair it is assigned to
# has pair score - log10(1/E_PAIR) >= 0. N_ij = such regions on CC(i) in X(i, j) + on MLO(i) in X(j, i) (regions of woman i only).
# Writes tables to stdout and per-region rows to /tmp/M2/pair_null_rows.pkl.
import sys, os, json, math, pickle, numpy as np
os.chdir('/lab'); sys.path.insert(0, 'operators/final'); sys.path.insert(1, 'work/lab')
import views
from evalreg import targets
WOMEN = [f'w{i:02d}' for i in range(1, 39)]
D = {w: pickle.load(open(f'/tmp/M2/pairs/{w}.pkl', 'rb')) for w in WOMEN}
E_SINGLE = D['w01']['E_SINGLE']; E_PAIR = D['w01']['E_PAIR']; RHO_MIN = D['w01']['RHO_MIN']
assert all(D[w]['ONE_TO_ONE'] and D[w]['TOL_V'] == views.TOL_V == 20.0 and D[w]['E_PAIR'] == E_PAIR and D[w]['E_SINGLE'] == E_SINGLE for w in WOMEN)
TS = math.log10(2/E_SINGLE); TP = math.log10(1/E_PAIR)
CALL = {(w, c['rnd']): c for w in WOMEN for c in D[w]['calls']}
assert len(CALL) == 76, len(CALL)
HASR = {w: any(targets(w, im)[0] > 0 for im in ('CC_recent', 'MLO_recent')) for w in WOMEN}
for w in WOMEN:                       # the single final score handed to the pair step is a - log10(2/E_SINGLE) (two images per exam)
    for c in D[w]['calls']:
        for g in c['A']+c['B']: assert abs(g['final']-(g['score']-TS)) < 1e-9

def step(A, gA, B, gB):
    """the operator's pair step on (A, B): per region of A and of B, the final score, the pair score of its assigned pair (or None)
    and the partner; plus every candidate pair in the band with f."""
    pr = sorted(views.pairs(A, gA, B, gB), key=lambda t: -t[2]); ua = set(); ub = set()
    fa = [g['score']-TS for g in A]; fb = [g['score']-TS for g in B]; pa = [None]*len(A); pb = [None]*len(B)
    for ia, ib, sc in pr:
        if ia in ua or ib in ub: continue
        ua.add(ia); ub.add(ib); sc -= TP; pa[ia] = (sc, ib); pb[ib] = (sc, ia)
        fa[ia] = max(fa[ia], sc); fb[ib] = max(fb[ib], sc)
    cand = []
    if gA is not None and gB is not None:
        for ia, ib, sc in pr:
            xa = views.nipple_distance(gA, A[ia]['cy'], A[ia]['cx']); xb = views.nipple_distance(gB, B[ib]['cy'], B[ib]['cx'])
            f = max(views.band(gB, xa), views.band(gA, xb))
            cand.append(dict(f=f, a=A[ia]['score'], b=B[ib]['score'], sc=sc-TP, ok=sc-TP >= 0))
    return fa, pa, fb, pb, cand
def pair_only(g, fin, p): return (g['score']-TS < 0) and p is not None and p[0] >= 0

def intarget(w, im, g):
    n, dts = targets(w, im)
    return n > 0 and min(dt[int(round(g['cy'])), int(round(g['cx']))] for dt in dts) <= 2.0

# check: the own step reproduces the operator's answer (final scores of the groups; K10 new bodies are not groups and are skipped)
nchk = 0
for (w, rnd), c in CALL.items():
    fa, pa, fb, pb, _ = step(c['A'], c['gA'], c['B'], c['gB'])
    for side, L, F in (('CC', c['A'], fa), ('MLO', c['B'], fb)):
        got = {(round(a[0], 3), round(a[1], 3)): a[3] for a in D[w]['answers'][f'{side}_{rnd}']}
        for g, fv in zip(L, F):
            k = (round(g['cy'], 3), round(g['cx'], 3))
            if fv >= 0: assert k in got and abs(got[k]-fv) < 1e-9, (w, rnd, side, k, fv, got.get(k)); nchk += 1
            else: assert k not in got
print(f'# check: own pair step reproduces the operator final score of all {nchk} answering groups (and no non-answering group answers)')

rows = []; CAND = {('prior', 'own'): [], ('prior', 'exch'): [], ('recent', 'own'): [], ('recent', 'exch'): []}
N = {}; NP = {}                                                     # N[(rnd, i, j)] = (total, in target, out of target); NP = lifting pairs in X(i,j)
for rnd in ('prior', 'recent'):
    for i in WOMEN:
        for j in WOMEN:
            cA = CALL[(i, rnd)]; cB = CALL[(j, rnd)]
            fa, pa, fb, pb, cand = step(cA['A'], cA['gA'], cB['B'], cB['gB'])
            CAND[(rnd, 'own' if i == j else 'exch')].extend(cand)
            lift = set()
            for k, g in enumerate(cA['A']):
                if pair_only(g, fa[k], pa[k]):
                    rows.append(dict(rnd=rnd, i=i, j=j, side='CC', w=i, g=g, partner=cB['B'][pa[k][1]], psc=pa[k][0],
                                     intg=rnd == 'recent' and intarget(i, 'CC_recent', g))); lift.add((k, pa[k][1]))
            for k, g in enumerate(cB['B']):
                if pair_only(g, fb[k], pb[k]):
                    rows.append(dict(rnd=rnd, i=i, j=j, side='MLO', w=j, g=g, partner=cA['A'][pb[k][1]], psc=pb[k][0],
                                     intg=rnd == 'recent' and intarget(j, 'MLO_recent', g))); lift.add((pb[k][1], k))
            NP[(rnd, i, j)] = len(lift)
for rnd in ('prior', 'recent'):                                    # regions of woman i: CC(i) in X(i, j), MLO(i) in X(j, i)
    for i in WOMEN:
        for j in WOMEN:
            r = [x for x in rows if x['rnd'] == rnd and ((x['side'] == 'CC' and x['i'] == i and x['j'] == j) or (x['side'] == 'MLO' and x['j'] == i and x['i'] == j))]
            N[(rnd, i, j)] = (len(r), sum(x['intg'] for x in r), sum(not x['intg'] for x in r))
pickle.dump(dict(rows=rows, N=N, NP=NP, CAND=CAND), open('/tmp/M2/pair_null_rows.pkl', 'wb'))

def table(label, rnd, women, comp):
    own = np.array([N[(rnd, i, i)][comp] for i in women], float)
    ex = np.array([[N[(rnd, i, j)][comp] for j in WOMEN if j != i] for i in women], float)          # (n_i, 37)
    idx = {w: k for k, w in enumerate(WOMEN)}
    shift = np.array([np.mean([N[(rnd, i, WOMEN[(idx[i]+s) % 38])][comp] for i in women]) for s in range(1, 38)])
    v, c = np.unique(ex, return_counts=True)
    dist = ' '.join(f'{int(a)}:{b}' for a, b in zip(v, c))
    ge = np.mean([(ex[k] >= own[k]).mean() for k in range(len(women))])
    print(f'| {label} | {len(women)} | {own.mean():.3f} ({int(own.sum())}) | {ex.mean():.3f} | {shift.min():.3f} / {np.median(shift):.3f} / {shift.max():.3f} '
          f'| {ex.mean(1).min():.3f} / {ex.mean(1).max():.3f} | {dist} | {int((own > 0).sum())} / {(ex > 0).mean():.3f} |')
W0 = [w for w in WOMEN if not HASR[w]]; W1 = [w for w in WOMEN if HASR[w]]
print('\n## Pair-only regions per exam (regions of woman i; own = X(i,i); exchange = CC(i) with MLO(j) and MLO(i) with CC(j), all 37 j)\n')
print('| stratum | n exams | own: mean (total) | exchange: mean over (i,j) | exchange: mean per cyclic shift j=i+s, min / median / max over s=1..37 '
      '| exchange: mean over j per exam i, min / max over i | exchange: distribution of N_ij (value:count) | exams with own > 0 / share of (i,j) with N_ij > 0 |')
print('|---|---|---|---|---|---|---|---|')
table('(i) priors, all 38', 'prior', WOMEN, 0)
table('(i) priors, women without regions', 'prior', W0, 0)
table('(i) priors, women with regions', 'prior', W1, 0)
table('(ii) recent, women without regions', 'recent', W0, 0)
table('(iii) recent, women with regions: all', 'recent', W1, 0)
table('(iii) ... inside target regions', 'recent', W1, 1)
table('(iii) ... outside target regions', 'recent', W1, 2)
table('recent, all 38', 'recent', WOMEN, 0)
print('\n## Pairs that lift at least one region, per synthetic exam X(i,j)\n')
print('| round | own: mean over 38 exams (total) | exchange: mean over 38*37 X(i,j) | distribution exchange (value:count) |\n|---|---|---|---|')
for rnd in ('prior', 'recent'):
    o = np.array([NP[(rnd, i, i)] for i in WOMEN]); e = np.array([NP[(rnd, i, j)] for i in WOMEN for j in WOMEN if i != j])
    v, c = np.unique(e, return_counts=True)
    print(f'| {rnd} | {o.mean():.3f} ({o.sum()}) | {e.mean():.3f} | {" ".join(f"{a}:{b}" for a, b in zip(v, c))} |')

print('\n## Own-exam pair-only regions, one row each\n')
print('| round | woman | stratum | image | centroid (row, col px) | a | single final | pair score - log10 2 | partner image, centroid, a | in target |\n|---|---|---|---|---|---|---|---|---|---|')
for x in rows:
    if x['i'] != x['j']: continue
    g, p = x['g'], x['partner']; side = x['side']; other = 'MLO' if side == 'CC' else 'CC'
    print(f"| {x['rnd']} | {x['w']} | {'regions' if HASR[x['w']] else 'no regions'} | {side} | ({g['cy']:.0f}, {g['cx']:.0f}) | {g['score']:.2f} | {g['score']-TS:.2f} | {x['psc']:.2f} "
          f"| {other} ({p['cy']:.0f}, {p['cx']:.0f}) a {p['score']:.2f} | {'yes' if x['intg'] else 'no'} |")

# paint: own-exam pairs lifting a region on (i) priors and (ii) recent exams of women without regions
def paint(w, im, g, px):
    m = np.load(f'data/{w}/{im}_target.npz')['mc_mask']
    rho = max(g.get('rd', g['r']), RHO_MIN)/px; cy, cx = g['cy'], g['cx']
    y0, y1 = max(int(cy-rho)-1, 0), min(int(cy+rho)+2, m.shape[0]); x0, x1 = max(int(cx-rho)-1, 0), min(int(cx+rho)+2, m.shape[1])
    yy, xx = np.ogrid[y0:y1, x0:x1]; disc = (yy-cy)**2+(xx-cx)**2 <= rho*rho
    from scipy import ndimage as ndi
    sub = m[y0:y1, x0:x1] & disc; lab, n = ndi.label(m[y0:y1, x0:x1], structure=np.ones((3, 3)))
    return int(sub.sum()), len(set(np.unique(lab[sub])) - {0})
print('\n## Own-exam lifting pairs on (i) priors and (ii) recent exams of women without regions: paint in the discs\n')
print('Disc = centroid of the group, radius max(rd, RHO_MIN) mm (rd = reach of the members from their centroid), as draw() before the disjointness/border limits.\n')
print('| round | woman | CC group (row, col), a, painted px / strokes in disc | MLO group (row, col), a, painted px / strokes in disc | regions lifted | groups on paint |\n|---|---|---|---|---|---|')
seen = set(); tally = {}
for x in rows:
    if x['i'] != x['j'] or not (x['rnd'] == 'prior' or not HASR[x['w']]): continue
    gc, gm = (x['g'], x['partner']) if x['side'] == 'CC' else (x['partner'], x['g'])
    key = (x['rnd'], x['w'], round(gc['cy'], 1), round(gc['cx'], 1), round(gm['cy'], 1), round(gm['cx'], 1))
    if key in seen: continue
    seen.add(key)
    nl = sum(1 for y in rows if y['i'] == y['j'] == x['w'] and y['rnd'] == x['rnd'] and
             {(round(y['g']['cy'], 1), round(y['g']['cx'], 1)), (round(y['partner']['cy'], 1), round(y['partner']['cx'], 1))} == {key[2:4], key[4:6]})
    pc = paint(x['w'], f"CC_{x['rnd']}", gc, D[x['w']]['px'][f"CC_{x['rnd']}"]); pm = paint(x['w'], f"MLO_{x['rnd']}", gm, D[x['w']]['px'][f"MLO_{x['rnd']}"])
    on = (pc[0] > 0) + (pm[0] > 0); lab = {2: 'both', 1: 'one', 0: 'none'}[on]
    st = '(i) prior' if x['rnd'] == 'prior' else '(ii) recent, no regions'; tally[(st, lab)] = tally.get((st, lab), 0)+1
    print(f"| {x['rnd']} | {x['w']} | ({gc['cy']:.0f}, {gc['cx']:.0f}) a {gc['score']:.2f}, {pc[0]} / {pc[1]} | ({gm['cy']:.0f}, {gm['cx']:.0f}) a {gm['score']:.2f}, {pm[0]} / {pm[1]} | {nl} | {lab} |")
print('\n| stratum | both on paint | one | none |\n|---|---|---|---|')
for st in ('(i) prior', '(ii) recent, no regions'):
    print(f"| {st} | {tally.get((st, 'both'), 0)} | {tally.get((st, 'one'), 0)} | {tally.get((st, 'none'), 0)} |")

print('\n## Candidate pairs in the band (|nipple distance difference| <= 20 mm), before the one-to-one assignment\n')
print('| round | pairing | n pairs | f: min / q10 / median / q90 / max | share f > 0.45 | share f > 0.5 | pairs with a >= 0 and b >= 0 | share passing (pair score - log10 2 >= 0) | min pair score - log10 2 |\n|---|---|---|---|---|---|---|---|---|')
for (rnd, kind), L in CAND.items():
    if not L: print(f'| {rnd} | {kind} | 0 | | | | | | |'); continue
    f = np.array([c['f'] for c in L]); nn = [c for c in L if c['a'] >= 0 and c['b'] >= 0]
    q = np.quantile(f, [0, .1, .5, .9, 1])
    print(f"| {rnd} | {kind} | {len(L)} | {' / '.join(f'{v:.3f}' for v in q)} | {(f > 0.45).mean():.3f} | {(f > 0.5).mean():.3f} | {len(nn)} | "
          f"{np.mean([c['ok'] for c in nn]):.3f} | {min(c['sc'] for c in L):.3f} |")
print(f"\nAll groups handed to the pair step have a > 0: {all(g['score'] > 0 for c in CALL.values() for g in c['A']+c['B'])}; "
      f"n groups: prior CC {sum(len(CALL[(w, 'prior')]['A']) for w in WOMEN)}, prior MLO {sum(len(CALL[(w, 'prior')]['B']) for w in WOMEN)}, "
      f"recent CC {sum(len(CALL[(w, 'recent')]['A']) for w in WOMEN)}, recent MLO {sum(len(CALL[(w, 'recent')]['B']) for w in WOMEN)}; "
      f"groups with single final < 0 (a < log10 4): {sum(g['score'] < TS for c in CALL.values() for g in c['A']+c['B'])}")
