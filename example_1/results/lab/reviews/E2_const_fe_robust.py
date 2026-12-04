# E2_const_fe_robust.py : Reviewer E2 helper. Robustness of the estimators' own choices for the front-end constants of operators/final
# (no operator run against targets). Reads the lab cache work/r2/gr_x1 and data/*/ (mc_mask, region_mask only as the lab scripts do),
# operator code from a /tmp copy of operators/final. Writes only under /tmp/reviewE2/const_fe/.
#  1. T0: median over images of b(T0)/b(t) on a grid, and the "start of plateau" by the reading "smallest T0 after which b stays within tol".
#  2. G: k21_shape estimator with the stopping rule NMIN = 10 / 20 / 40 grains; ln G(5), ln G(10) per cell (continuation as particles.ln_tail).
#  3. b0/tau: N >= 30 vs all priors vs N >= 100; bootstrap over women (1000) of b0, tau.
#  4. calibration (k21_calib, adopted score): mean fine objects >= 8 px from paint per recent image of the 19 women without target regions,
#     S >= 0, 1, ln 7, 3, 4: value, SE over images, 90 % bootstrap over women, share of resamples under the bound 6 exp(-s).
#  5. K15: bootstrap over women of the removed shares on TISSUE and CALCIUM from k15/<w>.pkl rows; how often the rule is met.
import sys, os, json, pickle, numpy as np
from scipy import ndimage as ndi
LAB = '/lab'; OUT = '/tmp/reviewE2/const_fe'
sys.path.insert(0, f'{OUT}/lab/operators/final')
import detect, body, particles
C = detect.C; TL = particles.TL; T0 = particles.T0
IM = ['CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior']; WOMEN = ['w%02d' % i for i in range(1, 39)]
K15DIR = sys.argv[1] if len(sys.argv) > 1 else f'{LAB}/work/r2/k15'
rng = np.random.default_rng(12345)
FINE = [(k, j) for k in range(2) for j in range(3)]; CELLS = [(k, j) for k in range(4) for j in range(3)]
TG = np.round(np.arange(3.0, 6.01, 0.25), 2)
BT = {}        # (w, im, cell) -> array of b(T0) on TG (nan when N < 30)
NB = {}; EX = {}
CAL = {}       # (w, im) -> fine-object scores >= 8 px from paint (recent images)
NOREG = [w for w in WOMEN if not any((np.load(f'{LAB}/data/{w}/{im}_target.npz')['region_mask'] > 0).any() for im in IM[:2])]
for w in WOMEN:
    G = pickle.load(open(f'{LAB}/work/r2/gr_x1/{w}.pkl', 'rb'))
    for im in IM:
        gr, geo = G[im]; mm = np.load(f'{LAB}/data/{w}/{im}_target.npz')['mc_mask'] > 0
        for (k, j) in FINE:
            v = gr[gr[:, C['oct']] == k, C[TL[j]]]; r = []
            for t in TG:
                e = v[v >= t]-t; r.append(np.median(e)/np.log(2) if len(e) >= 30 else np.nan)
            BT[(w, im, (k, j))] = np.array(r)
        if 'prior' in im:
            yy = np.clip(np.round(gr[:, 0]).astype(int), 0, mm.shape[0]-1); xx = np.clip(np.round(gr[:, 1]).astype(int), 0, mm.shape[1]-1)
            tissue = ~(ndi.binary_dilation(mm, iterations=8)[yy, xx] if mm.any() else np.zeros(len(gr), bool)) & (gr[:, C['body']] == 0)
            for (k, j) in CELLS:
                ok = gr[:, C['oct']] == k; v = gr[ok, C[TL[j]]]; e = v[v >= T0]-T0
                NB[(w, im, (k, j))] = (len(e), max(np.median(e)/np.log(2), 0.25) if len(e) else np.nan)
                if k < 2: EX[(w, im, (k, j))] = (v[tissue[ok] & (v >= T0)]-T0).astype(np.float64)
        elif w in NOREG:
            far = ndi.distance_transform_edt(~mm) >= 8 if mm.any() else np.ones(mm.shape, bool)
            particles.SHRINK = True; particles.SHAPE = True
            o, S, ib = particles.objects(gr, geo)
            yy = np.clip(np.round(o[:, 0]).astype(int), 0, mm.shape[0]-1); xx = np.clip(np.round(o[:, 1]).astype(int), 0, mm.shape[1]-1)
            CAL[(w, im)] = S[far[yy, xx] & (ib < 0)]
pickle.dump(dict(BT=BT, NB=NB, EX=EX, CAL=CAL, NOREG=NOREG), open(f'{OUT}/robust_cache.pkl', 'wb'))

P = print
# ---------------------------------------------------------------- 1. T0
P('1. T0. Median over the 152 images of b(T0)/b(4) per fine cell (cells with N >= 30 at both thresholds)')
P('   T0      | ' + ' '.join('%5.2f' % t for t in TG))
i4 = list(TG).index(4.0)
def ratio_table(ref):
    out = {}
    for c in FINE:
        A = np.array([BT[(w, im, c)] for w in WOMEN for im in IM])
        out[c] = np.array([np.nanmedian(A[:, i]/A[:, ref]) if np.isfinite(A[:, i]/A[:, ref]).sum() else np.nan for i in range(len(TG))])
    return out
R4 = ratio_table(i4)
for c in FINE: P('   (%d,%-3s) | ' % (c[0], TL[c[1]]) + ' '.join('%5.3f' % v for v in R4[c]))
P('\n   reading "start of plateau = smallest T0 on the grid such that b(T)/b(T0) stays within 1 +- tol for all T in [T0, Tend]"')
P('   (ratios from the median table, i.e. b(T)/b(T0) = med b(T)/b(4) / med b(T0)/b(4) approx.; also exact medians of b(T)/b(T0))')
for cells, nm in ((FINE[:3], 'octave 0'), (FINE[3:], 'octave 1'), (FINE, 'octaves 0-1')):
    for tend in (5.0, 6.0):
        for tol in (0.05, 0.08, 0.10, 0.15):
            st = None
            for ii, t in enumerate(TG):
                if t > tend: break
                ok = True
                for c in cells:
                    A = np.array([BT[(w, im, c)] for w in WOMEN for im in IM])
                    for jj in range(ii, len(TG)):
                        if TG[jj] > tend: break
                        r = np.nanmedian(A[:, jj]/A[:, ii])
                        if not np.isfinite(r) or abs(r-1) > tol: ok = False; break
                    if not ok: break
                if ok: st = t; break
            P('   %-11s Tend %.1f tol %.2f -> start %s' % (nm, tend, tol, st))
P('\n   max |median b(T)/b(c) - 1| over T in [c, 5] for candidate starts c (per cell):')
for cst in (3.5, 4.0, 4.5):
    ic = list(TG).index(cst); row = []
    for c in FINE:
        A = np.array([BT[(w, im, c)] for w in WOMEN for im in IM])
        row.append(max(abs(np.nanmedian(A[:, jj]/A[:, ic])-1) for jj in range(ic, len(TG)) if TG[jj] <= 5.0))
    P('   c = %.1f : ' % cst + ' '.join('(%d,%s) %.3f' % (c[0], TL[c[1]], r) for c, r in zip(FINE, row)) + ' | max %.3f' % max(row))
P('   drop of b from c - 0.5 to c (median b(c-0.5)/b(c)): ' + ' | '.join('c=%.1f: ' % cst + ' '.join('%.3f' % np.nanmedian(
    np.array([BT[(w, im, c)] for w in WOMEN for im in IM])[:, list(TG).index(cst-0.5)]/np.array([BT[(w, im, c)] for w in WOMEN for im in IM])[:, list(TG).index(cst)]) for c in FINE) for cst in (3.5, 4.0, 4.5)))

# ---------------------------------------------------------------- 2/3. b0, tau, G
def prior_of(women, nmin=30, cells=CELLS):
    Pr = {}
    for c in cells:
        v = np.array([NB[(w, im, c)] for w in women for im in IM[2:]], float); s = v[:, 0] >= nmin
        if s.sum() < 10: continue
        lb = np.log(v[s, 1]); sd = 1.4826*np.median(np.abs(lb-np.median(lb))); samp = np.sqrt(np.mean(1.44**2/v[s, 0]))
        Pr[c] = (float(np.exp(np.median(lb))), float(np.sqrt(max(sd*sd-samp*samp, 0.0))), int(s.sum()))
    return Pr
def shrunk(w, im, c, Pr):
    N, b = NB[(w, im, c)]; b0, tau = Pr[c][:2]
    if N == 0: return b0
    wt = tau*tau/(tau*tau+1.44**2/N); return float(np.exp(wt*np.log(b)+(1-wt)*np.log(b0)))
def shape_of(women, Pr, nmin=20, step=0.5):
    out = {}; Pr = {c: (round(Pr[c][0], 3), round(Pr[c][1], 3)) for c in Pr}      # the table as written into particles.py (k21_shape uses it)
    for c in FINE:
        x = np.sort(np.concatenate([EX[(w, im, c)]/shrunk(w, im, c, Pr) for w in women for im in IM[2:]])); n = len(x)
        xmax = step*np.floor(x[-nmin]/step); grid = np.arange(0, xmax+step/2, step)
        out[c] = np.log((n-np.searchsorted(x, grid, side='left'))/n)
    return out
def lnG(g, x, step=0.5):
    g = [round(float(v), 3) for v in g]                           # as written into particles.py
    xm = step*(len(g)-1); slope = (g[-5]-g[-1])/(4*step)
    return float(np.interp(x, step*np.arange(len(g)), g)) if x <= xm else g[-1]-slope*(x-xm)
Pf = prior_of(WOMEN)
P('\n3. b0 / tau per fine cell: N >= 30 (lab) | all priors (N >= 1) | N >= 100 | 90 % bootstrap over women (1000, N >= 30)')
BP = [prior_of([WOMEN[i] for i in rng.integers(0, 38, 38)], cells=FINE) for _ in range(1000)]
for nm, Pv in (('N>=30', Pf), ('all', prior_of(WOMEN, 1)), ('N>=100', prior_of(WOMEN, 100))):
    P('   %-7s ' % nm + ' | '.join('(%d,%s) b0 %.3f tau %.3f n %d' % (c[0], TL[c[1]], *Pv[c]) for c in FINE))
P('   boot b0  ' + ' | '.join('(%d,%s) %.3f-%.3f' % (c[0], TL[c[1]], *np.quantile([b[c][0] for b in BP], (.05, .95))) for c in FINE))
P('   boot tau ' + ' | '.join('(%d,%s) %.3f-%.3f' % (c[0], TL[c[1]], *np.quantile([b[c][1] for b in BP], (.05, .95))) for c in FINE))
P('\n2. G stopping rule (tabulate up to the last x with >= NMIN pooled grains, then continue with the slope of the last two units)')
S0 = json.load(open(f'{LAB}/work/r2/k21_G_x1.json'))
for nmin in (10, 20, 40):
    Sg = shape_of(WOMEN, Pf, nmin)
    if nmin == 20: P('   check NMIN 20 vs lab k21_G_x1.json: max |d| = %.2e' % max(np.abs(np.round(Sg[c], 4)-np.array(S0['%d,%d' % c])).max() for c in FINE))
    P('   NMIN %2d: ' % nmin + ' | '.join('(%d,%s) xmax %.1f lnG5 %.2f lnG10 %.2f' % (c[0], TL[c[1]], 0.5*(len(Sg[c])-1), lnG(Sg[c], 5), lnG(Sg[c], 10)) for c in FINE))
# exact empirical ln G(10) where the data reach it (no extrapolation)
P('   empirical share at x >= 10 (no table): ' + ' | '.join('(%d,%s) %s' % (c[0], TL[c[1]], (lambda x: '%.2f (%d grains)' % (np.log((x >= 10).mean()), (x >= 10).sum()) if (x >= 10).any() else '-inf (0)')(
    np.concatenate([EX[(w, im, c)]/shrunk(w, im, c, Pf) for w in WOMEN for im in IM[2:]]))) for c in FINE))

# ---------------------------------------------------------------- 4. calibration
SS = (0.0, 1.0, np.log(7), 3.0, 4.0)
cw = sorted(set(w for w, _ in CAL)); cnt = {w: np.array([[(CAL[(w, im)] >= s).sum() for s in SS] for im in IM[:2]]) for w in cw}
allc = np.concatenate([cnt[w] for w in cw]); m = allc.mean(0); se = allc.std(0, ddof=1)/np.sqrt(len(allc))
bm = np.array([np.concatenate([cnt[cw[i]] for i in rng.integers(0, len(cw), len(cw))]).mean(0) for _ in range(5000)])
P('\n4. calibration, recent images of the %d women without target regions (%d images), fine objects >= 8 px from paint, adopted score' % (len(cw), len(allc)))
P('   s      | ' + ' | '.join('%5.2f' % s for s in SS))
P('   bound  | ' + ' | '.join('%5.2f' % (6*np.exp(-s)) for s in SS))
P('   mean   | ' + ' | '.join('%5.2f' % v for v in m))
P('   SE img | ' + ' | '.join('%5.2f' % v for v in se))
P('   boot90 | ' + ' | '.join('%.2f-%.2f' % tuple(np.quantile(bm[:, i], (.05, .95))) for i in range(len(SS))))
P('   P(boot mean <= bound) | ' + ' | '.join('%.3f' % (bm[:, i] <= 6*np.exp(-s)).mean() for i, s in enumerate(SS)))
P('   per woman counts at ln 7: ' + ' '.join('%s:%d' % (w, cnt[w][:, 2].sum()) for w in cw))

# ---------------------------------------------------------------- 5. K15
NOREG15 = set('w04 w05 w06 w10 w12 w13 w16 w20 w22 w24 w26 w29 w30 w32 w33 w35 w36 w37 w38'.split())
P('\n   NOREG of k15_tab (hard-coded) equals NOREG from region_mask: %s' % (NOREG15 == set(NOREG)))
R = {}
for w in WOMEN:
    r = pickle.load(open(f'{K15DIR}/{w}.pkl', 'rb')); R[w] = r if len(r) else np.zeros((0, 15))
def shares(ws):
    tn = tr = cn = cr = 0
    for w in ws:
        r = R[w]
        if not len(r): continue
        ii, S, Sx, pt, inreg = r[:, 0], r[:, 10], r[:, 11], r[:, 12], r[:, 13]
        prior = ii >= 2; away = (pt == 0) | (pt == -1); ans = S >= np.log(7); rem = Sx < np.log(7)
        t = away & (prior | (w in NOREG15)) & ans; c = (pt == 1) & (inreg == 0) & ans
        tn += t.sum(); tr += (t & rem).sum(); cn += c.sum(); cr += (c & rem).sum()
    return tn, tr, cn, cr
tn, tr, cn, cr = shares(WOMEN)
P('\n5. K15 (rows from %s): TISSUE n %d removed %d (%.2f) | CALCIUM n %d removed %d (%.2f)' % (K15DIR, tn, tr, tr/tn, cn, cr, cr/cn))
cwm = [w for w in WOMEN if len(R[w]) and ((R[w][:, 12] == 1) & (R[w][:, 13] == 0) & (R[w][:, 10] >= np.log(7))).any()]
P('   CALCIUM answers come from %d women: %s' % (len(cwm), ' '.join('%s:%d' % (w, ((R[w][:, 12] == 1) & (R[w][:, 13] == 0) & (R[w][:, 10] >= np.log(7))).sum()) for w in cwm)))
bs = []
for _ in range(5000):
    a = shares([WOMEN[i] for i in rng.integers(0, 38, 38)])
    if a[0] and a[2]: bs.append((a[1]/a[0], a[3]/a[2]))
bs = np.array(bs); met = (bs[:, 0] >= 2*bs[:, 1]) & (bs[:, 0] >= 0.15)
P('   bootstrap over women (%d valid of 5000): tissue share 90 %% %.2f-%.2f | calcium share 90 %% %.2f-%.2f | P(calcium share = 0) %.2f' % (len(bs), *np.quantile(bs[:, 0], (.05, .95)), *np.quantile(bs[:, 1], (.05, .95)), (bs[:, 1] == 0).mean()))
P('   rule (tissue >= 2 x calcium and tissue >= 15 %%) met in %.3f of resamples; tissue >= 15 %% alone %.3f; tissue >= 2 x calcium alone %.3f' % (met.mean(), (bs[:, 0] >= 0.15).mean(), (bs[:, 0] >= 2*bs[:, 1]).mean()))
# exact binomial view: calcium 1 of 14
from scipy.stats import beta
P('   Clopper-Pearson 90 %%: tissue %d/%d %.2f-%.2f; calcium %d/%d %.2f-%.2f' % (tr, tn, beta.ppf(.05, tr, tn-tr+1), beta.ppf(.95, tr+1, tn-tr), cr, cn, beta.ppf(.05, cr, cn-cr+1) if cr else 0.0, beta.ppf(.95, cr+1, cn-cr)))
