# Reviewer M, round 1. time_analyse.py : measurements B1-B5 on the exchangeability of the two exams (time rules of the delivered operator).
# Input: /tmp/reviewM/time/prep_<w>.pkl (time_prep.py), /tmp/reviewM/out/base.json, lab work/time13.txt (for comparison only).
# Output: stdout (markdown tables), and /tmp/reviewM/time/b3_pairs.json (all pairs of B3).
import sys, json, pickle, re
import numpy as np
from scipy.spatial import cKDTree
from scipy.optimize import linear_sum_assignment
from scipy.stats import binomtest
sys.path.insert(0, '/tmp/reviewM/op')
import temporal
LAB = '/lab'; TD = '/tmp/reviewM/time'
WOMEN = [f'w{i:02d}' for i in range(1, 39)]
TW = {'w01', 'w02', 'w03', 'w07', 'w08', 'w09', 'w11', 'w14', 'w15', 'w17', 'w18', 'w19', 'w21', 'w23', 'w25', 'w27', 'w28', 'w31', 'w34'}
V = ('CC', 'MLO'); LN12 = float(np.log(12)); K = 1.4826
P = {w: pickle.load(open(f'{TD}/prep_{w}.pkl', 'rb')) for w in WOMEN}
BASE = json.load(open('/tmp/reviewM/out/base.json'))['women']


def f(x, n=2): return 'nan' if x is None or (isinstance(x, float) and np.isnan(x)) else f'{x:.{n}f}'


# ---------------------------------------------------------------- B1
print('## B1 acquisition\n')
print('| woman | targets | px recent (CC/MLO) | px prior (CC/MLO) | shape CC recent | shape CC prior | shape MLO recent | shape MLO prior | differs |')
print('|---|---|---|---|---|---|---|---|---|')
PXDIFF = {}; SHDIFF = {}
for w in WOMEN:
    d = P[w]; sh = {im: (d[im]['rows'], d[im]['cols']) for im in d}
    for v in V:
        PXDIFF[(w, v)] = abs(d[v+'_recent']['px']-d[v+'_prior']['px']) > 1e-9; SHDIFF[(w, v)] = sh[v+'_recent'] != sh[v+'_prior']
    dif = []
    if any(PXDIFF[(w, v)] for v in V): dif.append('pixel')
    if any(SHDIFF[(w, v)] for v in V): dif.append('shape')
    print(f"| {w} | {'yes' if w in TW else 'no'} | {d['CC_recent']['px']}/{d['MLO_recent']['px']} | {d['CC_prior']['px']}/{d['MLO_prior']['px']} | "
          f"{sh['CC_recent'][0]}x{sh['CC_recent'][1]} | {sh['CC_prior'][0]}x{sh['CC_prior'][1]} | {sh['MLO_recent'][0]}x{sh['MLO_recent'][1]} | "
          f"{sh['MLO_prior'][0]}x{sh['MLO_prior'][1]} | {', '.join(dif) or '-'} |")
pxw = sorted({w for (w, v), x in PXDIFF.items() if x}); shw = sorted({w for (w, v), x in SHDIFF.items() if x})
print(f'\npixel size differs recent vs prior: {len(pxw)} women {pxw} ({sum(PXDIFF.values())} of 76 (woman, view) pairs);'
      f' shape differs: {len(shw)} women {shw} ({sum(SHDIFF.values())} pairs)\n')

# ---------------------------------------------------------------- B2
print('## B2 image statistics, recent vs prior (76 (woman, view) pairs)\n')
PAIRS = [(w, v) for w in WOMEN for v in V]
SUB = [('all', lambda w, v: True), ('targets (19 w)', lambda w, v: w in TW), ('no targets (19 w)', lambda w, v: w not in TW),
       ('equal px', lambda w, v: not PXDIFF[(w, v)]), ('different px', lambda w, v: PXDIFF[(w, v)]),
       ('equal px & shape', lambda w, v: not (PXDIFF[(w, v)] or SHDIFF[(w, v)])), ('different shape', lambda w, v: SHDIFF[(w, v)])]


def topscore(w, im): return max([g[2] for g in BASE[w][im]['groups']], default=0.0)


QTY = []
for k in range(4):
    for L in ('T8', 'T15', 'T30'):
        QTY.append((f'N oct{k} {L}', 'log', lambda d, k=k, L=L: d['fits'][f'{k}_{L}'][0], None))
        QTY.append((f'b oct{k} {L}', 'log', lambda d, k=k, L=L: d['fits'][f'{k}_{L}'][1], None))
QTY += [('n particles S>=-3 (zone)', 'log', lambda d: d['n3'], None), ('n particles S>=0 (zone)', 'log', lambda d: d['n0'], None),
        ('n particles S>=ln12 (zone)', 'log', lambda d: max(d['n12'], 0), None), ('breast area', 'log', lambda d: d['area'], None),
        ('n groups (base.json)', 'diff', None, lambda w, im: len(BASE[w][im]['groups'])), ('top group score (0 if none)', 'diff', None, topscore)]
print('Entries: median of log(recent/prior) [log] or of recent - prior [diff] | #recent>prior / #pairs (ties) | two-sided sign test p (ties dropped).\n')
print('| quantity | type | ' + ' | '.join(s for s, _ in SUB) + ' |'); print('|---|---|' + '---|'*len(SUB))
B2RAW = {}
for name, typ, fd, fw in QTY:
    vals = {}
    for w, v in PAIRS:
        a = fd(P[w][v+'_recent']) if fd else fw(w, v+'_recent'); b = fd(P[w][v+'_prior']) if fd else fw(w, v+'_prior')
        if typ == 'log': x = np.log(a/b) if (a > 0 and b > 0) else (np.inf if a > 0 else (-np.inf if b > 0 else 0.0))
        else: x = a-b
        vals[(w, v)] = x
    B2RAW[name] = vals; cells = []
    for s, sel in SUB:
        x = np.array([vals[p] for p in PAIRS if sel(*p)]); n = len(x); gt = int((x > 0).sum()); lt = int((x < 0).sum())
        p = binomtest(gt, gt+lt).pvalue if gt+lt else 1.0
        cells.append(f'{f(float(np.median(x)))} \\| {gt}/{n} ({n-gt-lt}) \\| {p:.2g}')
    print(f'| {name} | {typ} | ' + ' | '.join(cells) + ' |')
print()

# ---------------------------------------------------------------- B3
print('## B3 score of one calcification in two exams, by direction of selection\n')


def pairs(Pp, SP, Q, SQ, tol=15.0, rho=1.0):                      # = work/scripts/time14.py pairs()
    best = None
    for i in range(len(Pp)):
        for q in np.nonzero(np.hypot(*(Q-Pp[i]).T) <= tol)[0]:
            D = np.hypot(Pp[:, None, 0]+(Q[q, 0]-Pp[i, 0])-Q[None, :, 0], Pp[:, None, 1]+(Q[q, 1]-Pp[i, 1])-Q[None, :, 1])
            cost = np.where(D <= rho, D, 1e3); rr, cc = linear_sum_assignment(cost); ok = cost[rr, cc] < 1e3
            if ok.sum() == len(Pp) and (best is None or cost[rr, cc].sum() < best[0]): best = (cost[rr, cc].sum(), rr, cc)
    return best


TRI = {'recent': [], 'prior': []}   # per direction: list of triples, each = dict(w, v, pairs=[(ir, ip, Sr, Sp, inT)], dS)
for w in WOMEN:
    for v in V:
        R = P[w][v+'_recent']
        for src, a, b, sgn in (('recent', v+'_recent', v+'_prior', 1), ('prior', v+'_prior', v+'_recent', -1)):
            A = P[w][a]; B = P[w][b]; Xa, Sa, Xb, Sb = A['X'], A['S'], B['X'], B['S']
            st = np.nonzero(Sa >= LN12)[0]
            if len(st) < 3 or len(Xb) < 3: continue
            tr = cKDTree(Xa[st]); seen = set()
            for i in st:
                dd, nb = tr.query(Xa[i], k=3)
                if dd[2] > 8.0: continue
                tri = tuple(sorted(st[nb]))
                if tri in seen: continue
                seen.add(tri); idx = list(tri)
                j, nfa, dS = temporal.constellation(Xa[idx], Sa[idx], Xb, Sb, B['G'], B['cell'])
                if not (j == 3 and nfa <= 1): continue
                _, rr, cc = pairs(Xa[idx], Sa[idx], Xb, Sb); prs = []
                for r_, c_ in zip(rr, cc):
                    ir, ip = (idx[r_], int(c_)) if sgn == 1 else (int(c_), idx[r_])
                    prs.append((int(ir), int(ip), float(R['S'][ir]), float(P[w][v+'_prior']['S'][ip]), bool(R['inT'][ir])))
                TRI[src].append(dict(w=w, v=v, pairs=prs, dS=sgn*dS, nfa=nfa))


def stats(x):
    x = np.asarray(x, float)
    if len(x) == 0: return '0 | - | - | - | - | - | -'
    m = np.median(x)
    return (f'{len(x)} | {f(m)} | {f(np.percentile(x, 25))} / {f(np.percentile(x, 75))} | {f((x > 0).mean())} | {f(K*np.median(np.abs(x)))} | '
            f'{f(K*np.median(np.abs(x-m)))}')


def pairset(tris):
    d = {}
    for t in tris:
        for p in t['pairs']: d[(t['w'], t['v'], p[0], p[1])] = p
    return d


def tmean(t): return float(np.mean([p[2]-p[3] for p in t['pairs']]))


def tin(t): return sum(p[4] for p in t['pairs'])


print('Columns: n | median d | quartiles | fraction d > 0 | 1.4826 median|d| (about 0) | 1.4826 MAD (about the median); d = S_recent - S_prior.')
print('"inside" = the recent particle lies in region_mask of the recent image; a triple is inside when its 3 recent particles are inside,'
      ' elsewhere when none is (mixed triples counted apart).\n')
print('| direction | set | unit | n | median | quartiles | frac > 0 | 1.4826 med\\|d\\| | 1.4826 MAD |'); print('|---|---|---|---|---|---|---|---|---|')
ALL = {}
for src in ('recent', 'prior', 'pooled'):
    tris = TRI['recent']+TRI['prior'] if src == 'pooled' else TRI[src]
    ps = pairset(tris); ALL[src] = (tris, ps)
    sets = [('all', lambda k, p: True, lambda t: True), ('inside target', lambda k, p: p[4], lambda t: tin(t) == 3),
            ('elsewhere', lambda k, p: not p[4], lambda t: tin(t) == 0), ('women without targets', lambda k, p: k[0] not in TW, lambda t: t['w'] not in TW)]
    for nm, sp, stt in sets:
        dp = [p[2]-p[3] for k, p in ps.items() if sp(k, p)]
        print(f'| {src} | {nm} | pairs | {stats(dp)} |')
        dt = [tmean(t) for t in tris if stt(t)]
        print(f'| {src} | {nm} | triple means | {stats(dt)} |')
    mixed = sum(0 < tin(t) < 3 for t in tris)
    print(f'| {src} | (mixed triples: {mixed}; triples {len(tris)}; distinct pairs {len(ps)}; women {len({t["w"] for t in tris})}) | | | | | | | |')
print()
# overlap of the two directions
pr, pp = pairset(TRI['recent']), pairset(TRI['prior']); both = set(pr) & set(pp)
print(f'distinct pairs: source=recent {len(pr)}, source=prior {len(pp)}, in both {len(both)}, pooled {len(set(pr) | set(pp))}')
print(f'triples: source=recent {len(TRI["recent"])}, source=prior {len(TRI["prior"])}; pooled triple means (time13 (1) construction, triples not deduplicated): '
      f'n {len(TRI["recent"])+len(TRI["prior"])}, median {f(np.median([t["dS"] for t in TRI["recent"]+TRI["prior"]]))}, '
      f'1.4826 median|.| {f(K*np.median(np.abs([t["dS"] for t in TRI["recent"]+TRI["prior"]])))}')
ps = ALL['pooled'][1]; dpool = np.array([p[2]-p[3] for p in ps.values()])
print(f'check against work/time14.txt (87 pairs, median 4.49, 1.4826 MAD 3.91): pairs {len(dpool)}, median {f(np.median(dpool))}, '
      f'1.4826 MAD {f(K*np.median(np.abs(dpool-np.median(dpool))))}, 1.4826 median|d| {f(K*np.median(np.abs(dpool)))}')
mr = np.median([p[2]-p[3] for p in pr.values()]) if pr else np.nan; mp = np.median([p[2]-p[3] for p in pp.values()]) if pp else np.nan
print(f'median d over pairs: source=recent {f(mr)}, source=prior {f(mp)} (pure selection bias under exchangeability predicts opposite signs, equal size)')
mr3 = np.median([tmean(t) for t in TRI['recent']]) if TRI['recent'] else np.nan; mp3 = np.median([tmean(t) for t in TRI['prior']]) if TRI['prior'] else np.nan
for src in ('recent', 'prior'):
    cnt = {}
    for k in pairset(TRI[src]): cnt[(k[0], k[1])] = cnt.get((k[0], k[1]), 0)+1
    print(f'pairs per (woman, view), source={src}: ' + ', '.join(f"{w} {v} {n}{'' if w in TW else ' (no target)'}" for (w, v), n in sorted(cnt.items())))
print(f'median d over triple means: source=recent {f(mr3)}, source=prior {f(mp3)}\n')

# null spread candidates and within-triple correlation
print('### candidate null spreads\n')
print('| direction | pair set | single pairs: 1.4826 med\\|d\\| | single: 1.4826 MAD | triple means: 1.4826 med\\|m\\| | triple: 1.4826 MAD | ratio MAD(triple)/(MAD(single)/sqrt3) | implied rho | ratio med\\|.\\| version | implied rho |')
print('|---|---|---|---|---|---|---|---|---|---|')
M0 = None
for src in ('recent', 'prior', 'pooled'):
    tris, ps = ALL[src]
    for nm, sp, stt in (('all', lambda p: True, lambda t: True), ('non-target (elsewhere)', lambda p: not p[4], lambda t: tin(t) == 0)):
        dp = np.array([p[2]-p[3] for p in ps.values() if sp(p)]); dt = np.array([tmean(t) for t in tris if stt(t)])
        if len(dp) == 0 or len(dt) == 0: print(f'| {src} | {nm} | n={len(dp)} | | n={len(dt)} | | | | | |'); continue
        a1 = K*np.median(np.abs(dp)); b1 = K*np.median(np.abs(dp-np.median(dp))); a3 = K*np.median(np.abs(dt)); b3 = K*np.median(np.abs(dt-np.median(dt)))
        rb = b3/(b1/np.sqrt(3)); ra = a3/(a1/np.sqrt(3))
        print(f'| {src} | {nm} (pairs {len(dp)}, triples {len(dt)}) | {f(a1)} | {f(b1)} | {f(a3)} | {f(b3)} | {f(rb)} | {f((rb**2-1)/2)} | {f(ra)} | {f((ra**2-1)/2)} |')
        if src == 'pooled' and nm.startswith('non'): M0 = float(np.median(dp))
print(f'\nm0 = median d of the pooled non-target pairs = {f(M0)}\n')
json.dump({src: [dict(w=t['w'], v=t['v'], dS=t['dS'], pairs=t['pairs']) for t in TRI[src]] for src in TRI}, open(f'{TD}/b3_pairs.json', 'w'))

# ---------------------------------------------------------------- B4
print('## B4 rule (2) per recent group\n')
lab13 = {}
for line in open(f'{LAB}/work/time13.txt'):
    m = re.match(r'\s+(w\d\d) (CC|MLO)\s+(TARGET|false)\s+score\s+([-\d.]+) k\s+(\d+) s\s+([-\d.]+) \| matched\s+(\d+) \| NFA_match\s+(\S+) \| dS\s+([-\d.]+) z', line)
    if m: lab13.setdefault((m[1], m[2]), []).append(dict(score=float(m[4]), k=int(m[5]), j=int(m[7]), nfa=float(m[8]), dS=float(m[9]), tg=m[3] == 'TARGET'))
SDS = (3.9, 7.2, 11.9); Z = temporal.Z_INC
ROWS = []; nbase = 0; mism = []
for w in WOMEN:
    for v in V:
        R = P[w][v+'_recent']; Pr = P[w][v+'_prior']; bg = BASE[w][v+'_recent']['groups']; nbase += len(bg)
        if len(R['regs']) != len(bg) or any(abs(g['score']-b[2]) > 1e-6 or abs(g['cy']-b[0]) > 1e-3 for g, b in zip(R['regs'], bg)): mism.append((w, v))
        ansc = [(a[0], a[1]) for a in BASE[w][v+'_recent']['regs']]
        for g in R['regs']:
            if g['score'] < 0: continue
            pos = np.searchsorted(R['idx'], g['mem']); assert np.array_equal(R['idx'][pos], g['mem'])
            Pm = R['X'][pos]; Sm = R['S'][pos]
            j, nfa, dS = temporal.constellation(Pm, Sm, Pr['X'], Pr['S'], Pr['G'], Pr['cell'])
            k = len(Pm)
            ROWS.append(dict(w=w, v=v, score=g['score'], k=k, kg=g['k'], s=g['s'], j=j, nfa=nfa, dS=dS, tg=g['dT'] <= 2.0, cy=g['cy'], cx=g['cx'],
                             ans=any(abs(g['cy']-a[0]) < 1e-3 and abs(g['cx']-a[1]) < 1e-3 for a in ansc)))
print(f'groups recomputed from the cache equal base.json groups: {"yes" if not mism else "NO " + str(mism)} ({nbase} recent groups in base.json, {len(ROWS)} with score >= 0)\n')
# rule (1) status for each group (needed to know whether the decision of rule (2) matters)


def frames(w, im):
    c = pickle.load(open(f'/tmp/reviewM/cache/{w}_{im}.pkl', 'rb')); return temporal.frame(c['geo'], c['px'])


FR = {(w, im): frames(w, im) for w in WOMEN for im in ('CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior')}
for r in ROWS:
    fr = FR[(r['w'], r['v']+'_recent')]; fp = FR[(r['w'], r['v']+'_prior')]; p = fr(r['cy'], r['cx'])
    r['prior'] = [(float(np.hypot(*(p-fp(q[0], q[1])))), q[2]) for q in BASE[r['w']][r['v']+'_prior']['groups']]
    r['stable'] = any(dd <= 15 and sc >= r['score'] for dd, sc in r['prior'])
print('Decision "old & not increased" = j == k, NFA_match <= 1 and z < 1.645. z = dS sqrt(k)/SD_S; z\' = (dS - m0) sqrt(k)/SD_S, m0 = ' + f(M0) + '.')
print('stable1 = removed by rule (1) already; ans = answer region in base.json; lab = agreement with work/time13.txt table (2) (- = not listed there).\n')
hdr = '| woman | view | target | score | k | s | matched j | NFA_match | dS | ' + ' | '.join(f'z {sd}' for sd in SDS) + ' | ' + ' | '.join(f"z' {sd}" for sd in SDS) + ' | stable1 | ans | lab |'
print(hdr); print('|' + '---|'*(hdr.count('|')-1))
nagree = ndis = nlab = 0; dis = []
for r in ROWS:
    zs = [r['dS']*np.sqrt(r['k'])/sd for sd in SDS]; zp = [(r['dS']-M0)*np.sqrt(r['k'])/sd for sd in SDS]
    m = r['j'] == r['k'] and r['nfa'] <= 1
    r['dec'] = {('m0=0', sd): m and z < Z for sd, z in zip(SDS, zs)}; r['dec'].update({('m0', sd): m and z < Z for sd, z in zip(SDS, zp)})
    L = [x for x in lab13.get((r['w'], r['v']), []) if abs(x['score']-r['score']) < 0.006]
    if L:
        x = L[0]; nlab += 1
        ok = x['k'] == r['k'] and x['j'] == r['j'] and abs(x['dS']-r['dS']) < 0.006 and (abs(x['nfa']-r['nfa']) <= 0.06*max(abs(r['nfa']), 1e-9) or (np.isinf(x['nfa']) and np.isinf(r['nfa'])))
        nagree += ok; labs = 'same' if ok else f"DIFF (lab k {x['k']} j {x['j']} NFA {x['nfa']:.2g} dS {x['dS']:.2f})"
        if not ok: dis.append((r['w'], r['v'], r['score']))
    else: labs = '-'
    print(f"| {r['w']} | {r['v']} | {'T' if r['tg'] else '-'} | {f(r['score'])} | {r['k']} | {r['s']:.1f} | {r['j']} | {r['nfa']:.2g} | {f(r['dS'])} | "
          + ' | '.join(f(z) for z in zs) + ' | ' + ' | '.join(f(z) for z in zp) + f" | {'yes' if r['stable'] else '-'} | {'yes' if r['ans'] else '-'} | {labs} |")
nl = sum(len(x) for x in lab13.values())
print(f'\nwork/time13.txt table (2): {nl} rows; matched to my groups by (woman, view, score): {nlab}; identical k, j, NFA, dS: {nagree}; different: {dis}\n')
print('### decision changes relative to the operator (SD_S 3.9, m0 = 0)\n')
print('| case | groups whose decision changes | target? | stable by rule (1)? |'); print('|---|---|---|---|')
ref = ('m0=0', 3.9)
for case in [('m0=0', 7.2), ('m0=0', 11.9), ('m0', 3.9), ('m0', 7.2), ('m0', 11.9)]:
    ch = [r for r in ROWS if r['dec'][case] != r['dec'][ref]]
    nm = f'SD_S {case[1]}, m0 = ' + ('0' if case[0] == 'm0=0' else f(M0))
    if not ch: print(f'| {nm} | none | | |')
    for r in ch:
        print(f"| {nm} | {r['w']} {r['v']} score {f(r['score'])} k {r['k']} dS {f(r['dS'])}: {'removed' if r['dec'][case] else 'kept'} (operator: {'removed' if r['dec'][ref] else 'kept'}) | {'T' if r['tg'] else 'no'} | {'yes' if r['stable'] else 'no'} |")
M0S = [('pooled non-target pairs', M0), ('source=recent non-target pairs', float(np.median([p[2]-p[3] for p in pairset(TRI['recent']).values() if not p[4]]))),
       ('pooled pairs of women without targets', float(np.median([p[2]-p[3] for k, p in pairset(TRI['recent']+TRI['prior']).items() if k[0] not in TW])))]
print('\n### the eligible groups (j == k, NFA_match <= 1) under other null means m0\n')
print('Entry: R = removed (old & not increased), K = kept by rule (2).\n')
print('| group | target | dS | k | stable1 | ' + ' | '.join(f'SD {sd}, m0 {f(m)} ({nm})' for nm, m in [('none', 0.0)]+M0S for sd in SDS) + ' |')
print('|---|---|---|---|---|' + '---|'*(len(SDS)*(len(M0S)+1)))
for r in [r for r in ROWS if r['j'] == r['k'] and r['nfa'] <= 1]:
    print(f"| {r['w']} {r['v']} {f(r['score'])} | {'T' if r['tg'] else 'no'} | {f(r['dS'])} | {r['k']} | {'yes' if r['stable'] else '-'} | " +
          ' | '.join('R' if (r['dS']-m)*np.sqrt(r['k'])/sd < Z else 'K' for nm, m in [('none', 0.0)]+M0S for sd in SDS) + ' |')
old = [r for r in ROWS if r['dec'][ref]]
print(f"\nremoved by rule (2) in the operator: {[(r['w'], r['v'], round(r['score'], 2), 'T' if r['tg'] else 'no') for r in old]}")
allm = [r for r in ROWS if r['j'] == r['k'] and r['nfa'] <= 1]
print(f"all-matched with NFA_match <= 1 (eligible): {[(r['w'], r['v'], round(r['score'], 2), round(r['dS'], 2), 'T' if r['tg'] else 'no') for r in allm]}\n")

# ---------------------------------------------------------------- B5
print('## B5 rule (1): prior groups of the same view near each recent group\n')
print('Distances in the nipple frame (temporal.frame) between the recent group centroid and every prior group (base.json); listed as distance:score.\n')
print('| woman | view | target | score | prior groups <= 15 mm | 15-20 mm | 20-30 mm | stable (prior >= within 15) | prior < within 15 |'); print('|---|---|---|---|---|---|---|---|---|')
for r in ROWS:
    def lst(a, b): return ', '.join(f'{dd:.1f}:{sc:.2f}' for dd, sc in sorted(r['prior']) if a < dd <= b) or '-'
    lo = any(dd <= 15 and sc < r['score'] for dd, sc in r['prior'])
    r['lo'] = lo
    print(f"| {r['w']} | {r['v']} | {'T' if r['tg'] else '-'} | {f(r['score'])} | {lst(-1, 15)} | {lst(15, 20)} | {lst(20, 30)} | {'yes' if r['stable'] else '-'} | {'yes' if lo else '-'} |")
print()
for tg in (True, False):
    S_ = [r for r in ROWS if r['tg'] == tg]
    print(f"{'target' if tg else 'non-target'} groups: {len(S_)}; with a prior group within 15 mm scoring >= (stable): {sum(r['stable'] for r in S_)}; "
          f"with a prior group within 15 mm scoring less: {sum(r['lo'] for r in S_)} (of which without any >= one: {sum(r['lo'] and not r['stable'] for r in S_)}); "
          f"with any prior group within 15 / 20 / 30 mm: {sum(any(dd <= 15 for dd, _ in r['prior']) for r in S_)} / {sum(any(dd <= 20 for dd, _ in r['prior']) for r in S_)} / "
          f"{sum(any(dd <= 30 for dd, _ in r['prior']) for r in S_)}")
