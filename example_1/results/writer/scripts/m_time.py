"""H6. Registration index and time rules of the final operator on own and on FOREIGN prior images (training data).

    PYTHONDONTWRITEBYTECODE=1 python3 m_time.py [runs_dir] [operator_dir] [out_file]
    defaults: writer/work/runs/final  writer/operator  writer/work/m_time.txt

Uses only the saved internals of the run (per image: pl = object places, S, regions, geo, o; LOG, DISMISSED) and calls the
operator's own functions exactly as operator.answer() calls them:
  temporal.register_exams(R['P'], R['S'], Q['P'], Q['S'], temporal.breast_area(Q geo)); temporal.Pair(R, Q, reg);
  Pair.unchanged(c, max(g['r'], reach of members from c), g['s']) with c = temporal.points(geo, px, [[cy, cx]]);
  temporal.stable(g, frame(recent), prior regions, frame(prior)); temporal.old(points(members), S, Q, SQ, G, cell) with
  Q = points of the prior objects of S >= S_GROUP, (G, cell) = breast_points(prior geo); Pair.new_bodies(MC_THRESHOLD).
For the per-level details (n_r, n_q, m) the loop of register_exams over temporal.LEVELS is repeated with temporal.thin and
temporal.register (same calls), and checked against register_exams. The lab's former probability
p_old = 1 - exp(-n_q pi RES^2 / area) is applied to the same (m, n_r, n_q) of each level (min over the levels).
For temporal.old the values (j, NFA_match, dS) are recorded by wrapping temporal.constellation (old() calls it).
Foreign pair = a recent image against the prior image of the same view of another woman (nothing in it is the same tissue).
Works on the lab's operator too (work/variants/lab on work/runs/lab): its rule returns no (nu, P_A, P_B), printed as nan.
Target regions: centroid (rounded) inside a target region or within 2 mm of it (distance transform of the region mask,
as evaluate.image_errors counts). Deterministic (no randomness)."""
import sys, os, glob, json, pickle, importlib.util, math
import numpy as np
from scipy import ndimage as ndi
from scipy.stats import binom, beta

HERE = os.path.dirname(os.path.abspath(__file__)); WR = os.path.dirname(HERE); ROOT = os.path.dirname(WR)
RUNS = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(WR, 'work', 'runs', 'final')
OPD = os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 else os.path.join(WR, 'operator')
OUTF = os.path.abspath(sys.argv[3]) if len(sys.argv) > 3 else os.path.join(WR, 'work', 'm_time.txt')
NAN = dict(nu=float('nan'), pa=float('nan'), pb=float('nan'))     # an operator whose rule has no (nu, P_A, P_B): the lab's
VIEWS = ('CC', 'MLO')

spec = importlib.util.spec_from_file_location('op_under_test', os.path.join(OPD, 'operator.py'))
op = importlib.util.module_from_spec(spec); spec.loader.exec_module(op)
T = sys.modules['temporal']
COLS = json.load(open(os.path.join(RUNS, 'columns.json')))['COLS']; C = {c: i for i, c in enumerate(COLS)}

LINES = []
def pr(*a):
    s = ' '.join(str(x) for x in a); LINES.append(s); print(s, flush=True)

# ---- load ----
women = sorted(os.path.basename(d) for d in glob.glob(os.path.join(RUNS, 'w*')))
Z = {w: pickle.load(open(os.path.join(RUNS, w, 'internals.pkl'), 'rb')) for w in women}
def img(w, n):
    r = Z[w].get(n)
    if r is None or len(r['o']) == 0: return None
    pl = dict(r['pl']); pl['geo'] = r['geo']
    return dict(pl=pl, o=r['o'], S=r['S'], regions=r['regions'], geo=r['geo'], px=float(Z[w]['px'][n]))
I = {(w, n): img(w, n) for w in women for v in VIEWS for n in (v+'_recent', v+'_prior')}
for k, r in I.items():
    if r is not None: assert np.array_equal(r['o'][:, :2], r['o'][:, [C['y'], C['x']]])

EDT = {}
def target(w, n, cy, cx):
    """(in target region or within 2 mm, distance mm) of the rounded point, as evaluate.image_errors."""
    if (w, n) not in EDT:
        t = np.load(os.path.join(ROOT, 'data', w, n+'_target.npz'))['region_mask']
        EDT[(w, n)] = ndi.distance_transform_edt(t == 0)*I[(w, n)]['px'] if t.any() else None
    D = EDT[(w, n)]
    if D is None: return False, np.inf
    y = min(max(int(round(cy)), 0), D.shape[0]-1); x = min(max(int(round(cx)), 0), D.shape[1]-1)
    return bool(D[y, x] <= 2.0), float(D[y, x])
HAS = {w: any(np.load(os.path.join(ROOT, 'data', w, v+'_recent_target.npz'))['region_mask'].any() for v in VIEWS) for w in women}

NT = (2*T.T_MAX/T.RES)**2*(2*T.A_MAX+1)
def reg_full(R, Q):
    """register_exams(R, Q) plus per-level details (same calls as register_exams) and the NFA with the former p."""
    area = T.breast_area(Q['geo'])
    best = T.register_exams(R['P'], R['S'], Q['P'], Q['S'], area)
    lev = []; old = None
    for lv in T.LEVELS:
        a = R['S'] >= lv; b = Q['S'] >= lv
        if not a.any() or not b.any(): continue
        Pr, Pq = T.thin(R['P'][a], R['S'][a]), T.thin(Q['P'][b], Q['S'][b])
        r = T.register(Pr, Pq, area)
        if r is None: continue
        nr, nq = len(Pr), len(Pq)
        pold = 1-math.exp(-nq*math.pi*T.RES**2/max(area, 1.0))
        nfo = 3*NT*binom.sf(r['m']-1, nr, pold)
        lev.append(dict(level=lv, m=r['m'], nfa=r['nfa']*3, nr=nr, nq=nq, alpha=r['alpha'], t=r['t'], Pr=Pr, Pq=Pq, nfa_old=nfo))
        if old is None or nfo < old: old = nfo
    if best is not None:
        L = [l for l in lev if l['level'] == best['level']][0]
        assert abs(L['nfa']-best['nfa']) <= 1e-12*max(1, best['nfa']) and L['m'] == best['m']
        d = np.hypot(*(L['Pr'][:, None, :]-T.carry(L['Pq'], best)[None, :, :]).transpose(2, 0, 1)).min(1)
        best = dict(best, nr=L['nr'], nq=L['nq'], resid=d[d <= T.RES], nfa_old=old, area=area)
    return best

def group_args(R, g, geo, px):
    Pm = R['P'][g['mem']]; c = T.points(geo, px, [[g['cy'], g['cx']]])[0]
    return c, max(g['r'], float(np.hypot(*(Pm-c).T).max())), g['s']

def frame_rules(n_img, p_img, g):
    """stable and old for group g of recent image n_img against prior p_img, as operator.answer (old recorded even when stable)."""
    fr = T.frame(n_img['geo'], n_img['px']); fp = T.frame(p_img['geo'], p_img['px'])
    st = T.stable(g, fr, p_img['regions'], fp)
    rec = {}
    if fp is None or len(p_img['o']) == 0: return st, None, rec
    sel = p_img['S'] >= op.S_GROUP
    Q = T.points(p_img['geo'], p_img['px'], p_img['o'][sel][:, :2]); SQ = p_img['S'][sel]; G, cell = T.breast_points(p_img['geo'])
    orig = T.constellation
    def wrap(*a, **k):
        r = orig(*a, **k); rec['c'] = r; return r
    T.constellation = wrap
    try:
        od = T.old(T.points(n_img['geo'], n_img['px'], n_img['o'][g['mem']][:, :2]), n_img['S'][g['mem']], Q, SQ, G, cell)
    finally:
        T.constellation = orig
    return st, od, rec.get('c')

def q(x, ps=(0.5, 0.9, 0.95)):
    x = np.asarray(x, float)
    return ' '.join(f'q{p}={np.quantile(x, p):.3f}' for p in ps)+f' max={x.max():.3f}' if len(x) else 'none'

def share(k, n):
    p = k/n if n else float('nan')
    return f'{k}/{n} = {p:.4f} +- {math.sqrt(p*(1-p)/n) if n else float("nan"):.4f}'

pr(f'H6 m_time: runs = {RUNS}  operator = {OPD}')
pr(f'constants: RES={T.RES} T_MAX={T.T_MAX} A_MAX={T.A_MAX} N_T={NT:.0f} LEVELS={tuple(round(l, 3) for l in T.LEVELS)} '
   f'EPS_GROUP={T.EPS_GROUP} EPS_NEW={T.EPS_NEW} ALPHA_E={T.ALPHA_E} TOL_T={T.TOL_T} RHO={T.RHO}')

# ================= (a) own pairs =================
pr('\n(a) OWN PAIRS: recent image vs prior of the same view (same woman)')
OWN = {}
recents = [(w, v) for w in women for v in VIEWS if I[(w, v+'_recent')] is not None and I[(w, v+'_prior')] is not None]
pr(f'pairs: {len(recents)}')
pr('woman view  NFA_reg      LOG_NFA      m  n_r n_q level  rot(deg) shift(mm)        NFA_oldp     ratio_old/new')
mism = 0; allres = []; regres = []; ratios = []; flips = []
for w, v in recents:
    R, Q = I[(w, v+'_recent')]['pl'], I[(w, v+'_prior')]['pl']
    b = reg_full(R, Q); OWN[(w, v)] = b
    lg = Z[w]['LOG'].get(v+'_recent', {}).get('reg')
    if b is None:
        pr(f'{w} {v:3s} not registered (register_exams None); LOG {lg}'); mism += lg is not None; continue
    ok = lg is not None and abs(lg[0]-b['nfa']) <= 1e-9*max(1, b['nfa']) and lg[1] == b['m'] and abs(lg[2]-b['alpha']) < 1e-12 \
        and np.allclose(lg[3], b['t'], atol=1e-9)
    mism += not ok
    ratio = b['nfa_old']/b['nfa'] if b['nfa'] > 0 else np.nan; ratios.append(ratio)
    for th in (1.0, 0.01):
        if (b['nfa'] <= th) != (b['nfa_old'] <= th): flips.append((w, v, th, b['nfa'], b['nfa_old']))
    allres.extend(b['resid'])
    if b['nfa'] <= 1: regres.extend(b['resid'])
    pr(f'{w} {v:3s} {b["nfa"]:11.4g} {(lg[0] if lg else float("nan")):11.4g} {b["m"]:3d} {b["nr"]:4d} {b["nq"]:3d} {b["level"]:5.2f} '
       f'{math.degrees(b["alpha"]):6.0f}   ({b["t"][0]:6.2f},{b["t"][1]:6.2f})  {b["nfa_old"]:11.4g}  {ratio:.4f}{"" if ok else "  LOG MISMATCH"}')
nf = np.array([OWN[k]['nfa'] if OWN[k] is not None else np.inf for k in recents])
pr(f'LOG reproduced for {len(recents)-mism}/{len(recents)} pairs (nfa, m, alpha, t)')
for th in (1, 0.1, 0.01, 0.001): pr(f'  NFA_reg <= {th:g}: {(nf <= th).sum()}/{len(nf)}')
pr(f'  not registered (NFA_reg > 1 or None): {(nf > 1).sum()}: ' + ', '.join(f'{w}{v}' for (w, v), x in zip(recents, nf) if x > 1))
pr(f'  register_exams None: {sum(OWN[k] is None for k in recents)}')
lv = [OWN[k]['level'] for k in recents if OWN[k] is not None]
pr('  level chosen: ' + ', '.join(f'{l:.2f}: {sum(abs(x-l) < 1e-9 for x in lv)}' for l in T.LEVELS))
for key in ('m', 'nr', 'nq'):
    x = [OWN[k][key] for k in recents if OWN[k] is not None]; pr(f'  {key}: min {min(x)} median {np.median(x):.1f} max {max(x)}')
x = np.abs([math.degrees(OWN[k]['alpha']) for k in recents if OWN[k] is not None]); pr(f'  |rotation| deg: median {np.median(x):.0f} q0.9 {np.quantile(x, .9):.0f} max {x.max():.0f}')
x = np.array([np.hypot(*OWN[k]['t']) for k in recents if OWN[k] is not None]); pr(f'  |shift| mm: median {np.median(x):.2f} q0.9 {np.quantile(x, .9):.2f} max {x.max():.2f}')
xr = [np.hypot(*OWN[k]['t']) for k in recents if OWN[k] is not None and OWN[k]['nfa'] <= 1]
xa = [abs(math.degrees(OWN[k]['alpha'])) for k in recents if OWN[k] is not None and OWN[k]['nfa'] <= 1]
pr(f'  registered (NFA<=1) only: |rotation| median {np.median(xa):.0f} max {max(xa):.0f} deg; |shift| median {np.median(xr):.2f} max {max(xr):.2f} mm')
for nm, rr in (('all 76 pairs', allres), ('registered pairs (NFA<=1)', regres)):
    rr = np.array(rr); pr(f'  residuals of matched landmark pairs, {nm}: n={len(rr)} {q(rr)} share<=1mm {np.mean(rr <= 1):.3f}')
pr(f'  former p = 1-exp(-n_q pi RES^2/area): NFA_old/NFA_new ratio min {np.nanmin(ratios):.4f} max {np.nanmax(ratios):.4f} '
   f'(the former p is smaller, so NFA_old <= NFA_new)')
pr(f'  status changes at 1 or 0.01: {len(flips)} ' + '; '.join(f'{w}{v} at {th:g}: new {a:.4g} old {b:.4g}' for w, v, th, a, b in flips))

# ================= (b) foreign pairs =================
pr('\n(b) FOREIGN PAIRS: recent image vs prior of the same view of each other woman')
FOR = {}
for w, v in recents:
    R = I[(w, v+'_recent')]['pl']
    for w2 in women:
        if w2 == w or I[(w2, v+'_prior')] is None: continue
        FOR[(w, v, w2)] = reg_full(R, I[(w2, v+'_prior')]['pl'])
keys = sorted(FOR); nfF = np.array([FOR[k]['nfa'] if FOR[k] is not None else np.inf for k in keys])
pr(f'foreign pairs: {len(keys)} (all; none skipped); register_exams None: {sum(FOR[k] is None for k in keys)}')
for th, use in ((1, 'EPS_GROUP (group rule)'), (0.1, ''), (0.01, 'EPS_NEW (new bodies)'), (0.001, '')):
    s = nfF <= th; ks = [k for k, t in zip(keys, s) if t]
    pr(f'  NFA_reg <= {th:<6g}: {share(int(s.sum()), len(keys))}  recent images {len({(k[0], k[1]) for k in ks})}, recent women '
       f'{len({k[0] for k in ks})}, prior women {len({k[2] for k in ks})}  {use}')
    nfo = np.array([FOR[k]['nfa_old'] if FOR[k] is not None else np.inf for k in keys])
    pr(f'      (former p: {share(int((nfo <= th).sum()), len(keys))})')
pr('  (SE = binomial over pairs; pairs sharing a recent image are not independent)')
pr(f'  foreign NFA_reg quantiles: {q(nfF[np.isfinite(nfF)], (0.01, 0.05, 0.1, 0.5))}; min {nfF.min():.4g}')
pr(f'  foreign m: median {np.median([FOR[k]["m"] for k in keys if FOR[k]]):.0f}; own m: median {np.median([OWN[k]["m"] for k in recents if OWN[k]]):.0f}')
fl = [f'{k[0]}{k[1]}<-{k[2]}:{FOR[k]["nfa"]:.3g}(m={FOR[k]["m"]})' for k in keys if FOR[k] and FOR[k]['nfa'] <= 1]
pr('  foreign pairs with NFA_reg <= 1 (recent<-prior woman: NFA_reg, m):')
for i in range(0, len(fl), 8): pr('    ' + ', '.join(fl[i:i+8]))
cnt = {}
for k in keys:
    if FOR[k] and FOR[k]['nfa'] <= 1: cnt[k[2]] = cnt.get(k[2], 0)+1
pr('  prior women most often falsely registered (NFA<=1): ' + ', '.join(f'{w}:{c}' for w, c in sorted(cnt.items(), key=lambda t: (-t[1], t[0]))[:6]))

# ================= (c) group rule on own pairs =================
pr('\n(c) REGISTERED RULE "was there" on OWN pairs (groups that reached Pair.unchanged in the run)')
pr('woman image      cy     cx  score   r     s    k  nu       P_A       P_B       P_e n_old n_new n_gone   P_c  dism  tgt(d mm) has_tgt  LOG_ok')
nC = 0; okC = 0; dism_c = 0
for w, v in recents:
    n = v+'_recent'; b = OWN[(w, v)]
    if b is None or b['nfa'] > T.EPS_GROUP: continue
    Ri = I[(w, n)]; P = T.Pair(Ri['pl'], I[(w, v+'_prior')]['pl'], b)
    lg = Z[w]['LOG'][n]['groups']
    assert len(lg) == len(Ri['regions'])
    for g, L in zip(Ri['regions'], lg):
        un, t = P.unchanged(*group_args(Ri['pl'], g, Ri['geo'], Ri['px']))
        ok = abs(L[0]-g['cy']) < 1e-9 and L[3] == un and all(abs(L[4][k]-t[k]) <= 1e-9*max(1, abs(t[k])) for k in t)
        nC += 1; okC += ok; dism_c += un; t = {**NAN, **t}
        it, d = target(w, n, g['cy'], g['cx'])
        pr(f'{w} {n:10s} {g["cy"]:6.0f} {g["cx"]:6.0f} {g["score"]:5.2f} {g["r"]:4.1f} {g["s"]:5.1f} {t["k"]:3d} {t["nu"]:3} {t["pa"]:9.3g} '
           f'{t["pb"]:9.3g} {t["pe"]:9.3g} {t["n_old"]:5d} {t["n_new"]:5d} {t["n_gone"]:6d} {t["pc"]:5.3f} {"yes" if un else "no":4s} '
           f'{"IN" if it else "out"}({d:5.1f}) {"yes" if HAS[w] else "no":3s}  {"ok" if ok else "MISMATCH"}')
pr(f'groups at the rule: {nC}; dismissed: {dism_c}; recomputation equals LOG: {okC}/{nC}')

# ================= (d) group rule on foreign pairs =================
pr('\n(d) "was there" on FOREIGN pairs: every recent group x every foreign prior of the same view, best displacement of register_exams')
rows = []
for w, v in recents:
    n = v+'_recent'; Ri = I[(w, n)]
    if not Ri['regions']: continue
    for w2 in women:
        k = (w, v, w2)
        if k not in FOR: continue
        b = FOR[k]
        if b is None: rows.append(None); continue
        P = T.Pair(Ri['pl'], I[(w2, v+'_prior')]['pl'], b)
        for g in Ri['regions']:
            un, t = P.unchanged(*group_args(Ri['pl'], g, Ri['geo'], Ri['px']))
            rows.append(dict(w=w, n=n, w2=w2, nfa=b['nfa'], un=un, **{**NAN, **t}))
nnone = sum(r is None for r in rows); rows = [r for r in rows if r is not None]
ngr = sum(len(I[(w, v+'_recent')]['regions']) for w, v in recents)
pr(f'recent groups submitted: {ngr} (in {sum(1 for w, v in recents if I[(w, v+"_recent")]["regions"])} images); tests: {len(rows)} '
   f'(pairs with no registration returned: {nnone})')
for nm, sub in (('all foreign tests', rows), ('foreign tests with NFA_reg <= 1', [r for r in rows if r['nfa'] <= 1])):
    pr(f'  {nm}: n = {len(sub)}')
    if not sub: continue
    pe = np.array([r['pe'] for r in sub]); pa = np.array([r['pa'] for r in sub]); pb = np.array([r['pb'] for r in sub])
    pr(f'    P_e <= 0.01 (nominal 0.01): {share(int((pe <= .01).sum()), len(sub))}')
    pr(f'    P_A <= 0.005 (nominal 0.005): {share(int((pa <= .005).sum()), len(sub))}')
    pr(f'    P_B <= 0.005 (nominal 0.005): {share(int((pb <= .005).sum()), len(sub))}')
    pr(f'    dismissed (P_e <= 0.01 and P_c > 0.5): {share(int(sum(r["un"] for r in sub)), len(sub))}')
    pr(f'    nu>0: {np.mean([r["nu"] > 0 for r in sub]):.3f}; nu/k median {np.median([r["nu"]/max(r["k"], 1) for r in sub]):.2f}')
    if len(sub) <= 40:
        for r in sub: pr(f'      {r["w"]} {r["n"]} <- {r["w2"]}: NFA_reg {r["nfa"]:.3g} k {r["k"]} nu {r["nu"]} P_A {r["pa"]:.3g} P_B {r["pb"]:.3g} P_e {r["pe"]:.3g} dism {r["un"]}')
pa = np.array([r['pa'] for r in rows]); ed = [1.0, 0.1, 0.01, 0.005, 0.001, 1e-4, 1e-5, 0]
pr('  histogram of P_A (all foreign tests): ' + '; '.join(f'P_A=1: {int((pa >= 1).sum())}'.split(';') +
   [f'[{ed[i+1]:g},{ed[i]:g}): {int(((pa < ed[i]) & (pa >= ed[i+1])).sum())}' for i in range(len(ed)-1)]))
pe = np.array([r['pe'] for r in rows])
pr('  histogram of P_e (all foreign tests): ' + '; '.join([f'P_e=1: {int((pe >= 1).sum())}'] +
   [f'[{ed[i+1]:g},{ed[i]:g}): {int(((pe < ed[i]) & (pe >= ed[i+1])).sum())}' for i in range(len(ed)-1)]))
pr('  P_e < 0.001: %d (expected under a valid P_e: at most %.1f); P_e < 1e-5: %d' % ((pe < 1e-3).sum(), 1e-3*len(pe), (pe < 1e-5).sum()))
for nm, sub in (('all', rows), ('NFA_reg <= 1', [r for r in rows if r['nfa'] <= 1])):
    n1 = sum(r['pe'] <= .01 for r in sub); lo, hi = (beta.ppf(.025, n1, len(sub)-n1+1) if n1 else 0.0), beta.ppf(.975, n1+1, len(sub)-n1)
    pr(f'  exact 95 % interval of the share with P_e <= 0.01, {nm}: {n1}/{len(sub)}: {lo:.4f} to {hi:.4f} (tests treated as independent, which they are not)')
pa_own = []
pr('  (own registered groups of (c) for comparison: see (c))')

# ================= (e) frame rules =================
pr('\n(e) FRAME RULES (stable, old) where the pair is not registered')
pr('own pairs (groups of recent images with NFA_reg > 1 or no registration), as operator.answer: old only on groups not stable')
pr('woman image      cy     cx  score  k  stable  old   j/k  NFA_match   dS    applied_outcome  tgt  has_tgt  DISMISSED_ok')
nE = 0; okE = 0
for w, v in recents:
    n = v+'_recent'; b = OWN[(w, v)]; Ri = I[(w, n)]
    if (b is not None and b['nfa'] <= T.EPS_GROUP) or not Ri['regions']: continue
    dis = Z[w]['DISMISSED'].get(n, [])
    for g in Ri['regions']:
        st, od, cst = frame_rules(Ri, I[(w, v+'_prior')], g)
        out = 'stable' if st else ('old' if od else 'kept')
        dl = [d[0] for d in dis if abs(d[1]-g['cy']) < 1e-6 and abs(d[2]-g['cx']) < 1e-6]
        ok = (dl == [] and out == 'kept') or dl == [out]
        nE += 1; okE += ok; it, d = target(w, n, g['cy'], g['cx'])
        j, nfm, dS = cst if cst else (0, np.inf, 0.0)
        pr(f'{w} {n:10s} {g["cy"]:6.0f} {g["cx"]:6.0f} {g["score"]:5.2f} {len(g["mem"]):2d}  {str(st):6s} {str(od):5s} {j:2d}/{len(g["mem"]):<2d} '
           f'{nfm:9.3g} {dS:6.2f}   {out:8s}        {"IN" if it else "out"}  {"yes" if HAS[w] else "no":3s}     {"ok" if ok else "MISMATCH"}')
pr(f'groups: {nE}; outcome equals DISMISSED: {okE}/{nE}')
FE = []
for w, v in recents:
    n = v+'_recent'; Ri = I[(w, n)]
    for w2 in women:
        k = (w, v, w2)
        if k not in FOR: continue
        for g in Ri['regions']:
            st, od, cst = frame_rules(Ri, I[(w2, v+'_prior')], g)
            j, nfm, dS = cst if cst else (0, np.inf, 0.0)
            FE.append(dict(st=st, od=bool(od), j=j, k=len(g['mem']), nfm=nfm, nfa=FOR[k]['nfa'] if FOR[k] else np.inf))
for nm, sub in (('all foreign tests', FE), ('foreign tests with NFA_reg > 1 (where the operator applies them)', [r for r in FE if r['nfa'] > 1])):
    pr(f'foreign, {nm}: n = {len(sub)}')
    pr(f'  stable true: {share(sum(r["st"] for r in sub), len(sub))}')
    pr(f'  old true:    {share(sum(r["od"] for r in sub), len(sub))}')
    ns = [r for r in sub if not r['st']]
    pr(f'  old true among not stable (as applied): {share(sum(r["od"] for r in ns), len(ns))}; dismissed by either: '
       f'{share(sum(r["st"] or r["od"] for r in sub), len(sub))}')
jk = np.array([r['j']/r['k'] for r in FE]); nfm = np.array([r['nfm'] for r in FE])
pr('  j/k (all foreign tests): ' + '; '.join(f'{lo:.2f}-{hi:.2f}: {int(((jk >= lo) & (jk < hi)).sum())}' for lo, hi in ((0, .25), (.25, .5), (.5, .75), (.75, 1))) +
   f'; =1: {int((jk >= 1).sum())}')
pr('  NFA_match (all foreign tests): ' + '; '.join(f'<= {t:g}: {int((nfm <= t).sum())}' for t in (1e-3, 1e-2, 0.1, 1, 10)) + f'; inf (j=0): {int(np.isinf(nfm).sum())}')
pr('  NFA_match among j = k: ' + '; '.join(f'<= {t:g}: {int(((nfm <= t) & (jk >= 1)).sum())}' for t in (0.01, 0.1, 1, 10)) + f' of {int((jk >= 1).sum())}')

# ================= (f) new bodies =================
pr('\n(f) NEW-BODY RULE (Pair.new_bodies(MC_THRESHOLD)) under NFA_reg <= EPS_NEW')
def newb(R, Q, b, w, n, check):
    P = T.Pair(R, Q, b); idx, nt = P.new_bodies(op.MC_THRESHOLD)
    tg = [target(w, n, R['c'][i, 0], R['c'][i, 1]) for i in idx] if check else []
    return idx, nt, tg
tt = tn = ti = 0; okF = 0; nimg = 0
pr('forward (own pairs):')
for w, v in recents:
    n = v+'_recent'; b = OWN[(w, v)]
    if b is None or b['nfa'] > T.EPS_NEW: continue
    R, Q = I[(w, n)]['pl'], I[(w, v+'_prior')]['pl']
    idx, nt, tg = newb(R, Q, b, w, n, True)
    lg = Z[w]['LOG'][n]['new']; ok = len(lg) == len(idx) and all(abs(L[0]-R['c'][i, 0]) < 1e-9 and abs(L[1]-R['c'][i, 1]) < 1e-9 for L, i in zip(lg, idx))
    nimg += 1; okF += ok; tt += nt; tn += len(idx); ti += sum(t[0] for t in tg)
    pr(f'  {w} {n:10s} NFA_reg {b["nfa"]:.3g}: tested {nt}, new {len(idx)}' + ''.join(
        f'  [({R["c"][i, 0]:.0f},{R["c"][i, 1]:.0f}) A={R["A"][i]:.1f}mm2 score={-math.log10(nt*T.Q_NEW/(op.E_NEW/2)):.2f} {"IN" if t[0] else "out"}({t[1]:.1f}mm)]'
        for i, t in zip(idx, tg)) + f'  has_tgt {HAS[w]}  LOG {"ok" if ok else "MISMATCH"}')
pr(f'  total: images {nimg}, bodies tested {tt}, called new {tn}, of which in a target region {ti}; LOG reproduced {okF}/{nimg}')
pr('reversed (prior as recent, recent as prior; register_exams and Pair applied with the roles exchanged):')
rt = rn = 0; ri = 0; rnf = []
for w, v in recents:
    R, Q = I[(w, v+'_prior')]['pl'], I[(w, v+'_recent')]['pl']
    b = T.register_exams(R['P'], R['S'], Q['P'], Q['S'], T.breast_area(Q['geo'])); rnf.append(b['nfa'] if b else np.inf)
    if b is None or b['nfa'] > T.EPS_NEW: continue
    idx, nt, _ = newb(R, Q, b, w, v+'_prior', False); ri += 1; rt += nt; rn += len(idx)
    pr(f'  {w} {v}_prior<-recent NFA_reg {b["nfa"]:.3g}: tested {nt}, new {len(idx)}' + ''.join(f' [({R["c"][i, 0]:.0f},{R["c"][i, 1]:.0f}) A={R["A"][i]:.1f}]' for i in idx))
rnf = np.array(rnf)
pr(f'  reversed NFA_reg <= 1: {(rnf <= 1).sum()}, <= 0.01: {(rnf <= .01).sum()} of {len(rnf)}')
pr(f'  total reversed: images {ri}, bodies tested {rt}, called new {rn} (all false by the null used by the lab)')
pr(f'  rate forward outside target regions: {tn-ti}/{tt}; reversed: {rn}/{rt}; Q_NEW = {T.Q_NEW:.4f}')

open(OUTF, 'w').write('\n'.join(LINES)+'\n')
print('wrote', OUTF)
