# k19_score.py [run=C3unregistered] [all=C3all] : K19, the score and the operating point of the round-2 operator, in-sample (38 women).
#  run: outputs at the operating point (threshold 0); all: the same operator with operator.REGION_THRESHOLD = -9 (every candidate group with
#  its final score, so that margins below the threshold exist).
#  A. scores of the true and of the false answer regions; B. best region per woman and her margin; C. regions on priors (no time rule there),
#  on paint or not; D. the four error counts against the threshold (a description of fragility, not a way to choose it);
#  E. prediction of the four error kinds on 30 + 30 women: bootstrap over women within the two strata, with its stated limits.
import sys, json, pickle, numpy as np
sys.path.insert(0, 'work/lab')
from evalreg import evaluate, targets
run = sys.argv[1] if len(sys.argv) > 1 else 'C3unregistered'; allr = sys.argv[2] if len(sys.argv) > 2 else 'C3all'
IM = ['CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior']; WOMEN = [f'w{i:02d}' for i in range(1, 39)]
R = {w: pickle.load(open(f'work/r2/out_{run}/{w}.pkl', 'rb')) for w in WOMEN}; A = {w: pickle.load(open(f'work/r2/out_{allr}/{w}.pkl', 'rb')) for w in WOMEN}
HAS = {w: sum(targets(w, im)[0] for im in IM[:2]) > 0 for w in WOMEN}
TW = [w for w in WOMEN if HAS[w]]; NW = [w for w in WOMEN if not HAS[w]]
print(f'women with target regions on the recent exam: {len(TW)}; without: {len(NW)} ({" ".join(NW)}); target regions: {sum(targets(w, im)[0] for w in WOMEN for im in IM[:2])}')


def hit(w, im, cy, cx):
    n, dts = targets(w, im)
    if not n: return -1
    d = [dt[int(round(cy)), int(round(cx))] for dt in dts]
    return int(np.argmin(d)) if min(d) <= 2.0 else -1


def onpaint(w, im, cy, cx, r_mm):
    """painted pixels within max(r, 2 mm) of the centre."""
    tg = np.load(f'data/{w}/{im}_target.npz')['mc_mask']; px = json.load(open(f'data/{w}/{im}.json'))['pixel_size_mm']
    r = int(round(max(r_mm, 2.0)/px)); y, x = int(round(cy)), int(round(cx)); sub = tg[max(0, y-r):y+r+1, max(0, x-r):x+r+1]
    yy, xx = np.ogrid[max(0, y-r):max(0, y-r)+sub.shape[0], max(0, x-r):max(0, x-r)+sub.shape[1]]
    return int(((sub > 0) & ((yy-y)**2+(xx-x)**2 <= r*r)).sum())


def radius(Rw, im, cy, cx):
    for g in Rw['groups'].get(im, []):
        if abs(g[0]-cy) < 2 and abs(g[1]-cx) < 2: return float(g[6])
    return 2.0


def classify(Rr, thr=0.0):
    """per recent image: true answers (best per target), false answers, missed targets; at threshold thr."""
    T = []; F = []; M = []
    for w in WOMEN:
        for im in IM[:2]:
            n, _ = targets(w, im); best = {}
            for (cy, cx, sc) in sorted(Rr[w][im]['regs'], key=lambda t: -t[2]):
                if sc < thr: continue
                k = hit(w, im, cy, cx)
                if k >= 0 and k not in best: best[k] = sc; T.append((w, im, cy, cx, sc))
                else: F.append((w, im, cy, cx, sc))
            M += [(w, im, k) for k in range(n) if k not in best]
    return T, F, M


T, F, M = classify(R)
print(f'\nA. at the operating point (threshold 0): {len(T)} true regions, {len(F)} false, {len(M)} targets missed')
ts = np.sort([t[4] for t in T]); fs = np.sort([f[4] for f in F])
print('  true regions, scores sorted: ' + ' '.join('%.2f' % s for s in ts))
print('  false regions, scores sorted: ' + ' '.join('%.2f' % s for s in fs))
print('  quantiles (q10, q25, median, q75, q90): true %s | false %s' % (np.round(np.quantile(ts, [.1, .25, .5, .75, .9]), 2), np.round(np.quantile(fs, [.1, .25, .5, .75, .9]), 2)))
for lv in (0.5, 1, 2, 3, 5): print(f'  score >= {lv}: true {int((ts >= lv).sum())} of {len(ts)}, false {int((fs >= lv).sum())} of {len(fs)}')
print('  false regions, on paint or not (painted pixels within max(r, 2 mm) of the centre):')
for (w, im, cy, cx, sc) in sorted(F, key=lambda t: -t[4]):
    print('    %s %-10s (%4.0f,%4.0f) score %5.2f  paint px %d  woman has targets: %s' % (w, im, cy, cx, sc, onpaint(w, im, cy, cx, radius(R[w], im, cy, cx)), HAS[w]))

print('\nB. best region per woman on the recent exam (from the run with every candidate; "-" = no candidate group at all: single-image NFA > 1 everywhere)')
print('  women WITH targets: best score of a region that finds a target (her margin above 0), and of any other region')
mt = {}; mf = {}
for w in WOMEN:
    bt = -np.inf; bf = -np.inf
    for im in IM[:2]:
        for (cy, cx, sc) in A[w][im]['regs']:
            if hit(w, im, cy, cx) >= 0: bt = max(bt, sc)
            else: bf = max(bf, sc)
    for (cy, cx, sc) in [x for im in IM[:2] for x in R[w][im]['regs']]:      # K10 answers are in the run at the operating point
        im_ = [im for im in IM[:2] if (cy, cx, sc) in R[w][im]['regs']][0]
        if hit(w, im_, cy, cx) >= 0: bt = max(bt, sc)
        else: bf = max(bf, sc)
    mt[w] = bt; mf[w] = bf
f = lambda v: '   -  ' if not np.isfinite(v) else '%6.2f' % v
for w in sorted(TW, key=lambda w: mt[w]): print(f'    {w}: true {f(mt[w])} | other {f(mf[w])}')
print('  women WITHOUT targets: best score of any region (negative: her margin of safety)')
for w in sorted(NW, key=lambda w: -mf[w]): print(f'    {w}: {f(mf[w])}')
v = np.array([mt[w] for w in TW]); u = np.array([mf[w] for w in NW])
print('  women with targets whose best true region is below 0.5: %d, below 1: %d, below 2: %d of %d' % ((v < .5).sum(), (v < 1).sum(), (v < 2).sum(), len(v)))
print('  women without targets whose best region is above -0.5: %d, above 0: %d, above 0.5: %d of %d' % ((u > -.5).sum(), (u > 0).sum(), (u > .5).sum(), len(u)))

print('\nC. regions on the prior exams (no earlier exam: no time rule, no new body); allowance of the nulls: 1 per exam')
P = [(w, im, cy, cx, sc, onpaint(w, im, cy, cx, radius(R[w], im, cy, cx))) for w in WOMEN for im in IM[2:] for (cy, cx, sc) in R[w][im]['regs']]
ps = np.array([p[4] for p in P]); pp = np.array([p[5] for p in P]) > 0
print('  %d regions in %d exams (%.2f per exam); on paint %d, off paint %d (off paint per exam %.2f)' % (len(P), len(WOMEN), len(P)/len(WOMEN), pp.sum(), (~pp).sum(), (~pp).sum()/len(WOMEN)))
print('  scores on paint: ' + ' '.join('%.2f' % s for s in np.sort(ps[pp]))); print('  scores off paint: ' + ' '.join('%.2f' % s for s in np.sort(ps[~pp])))
bw = {w: max([p[4] for p in P if p[0] == w], default=-np.inf) for w in WOMEN}
print('  women with a region on the prior exam: %d of 38 (with targets %d of %d, without %d of %d); with one >= 3: %d' % (sum(np.isfinite(bw[w]) for w in WOMEN), sum(np.isfinite(bw[w]) for w in TW), len(TW), sum(np.isfinite(bw[w]) for w in NW), len(NW), sum(bw[w] >= 3 for w in WOMEN)))
RF = [(w, im, cy, cx, sc, onpaint(w, im, cy, cx, radius(R[w], im, cy, cx))) for (w, im, cy, cx, sc) in F]
print('  recent exams, false regions: on paint %d, off paint %d, in 38 exams (off paint per exam %.2f; the three families allow 1.5 per exam under the nulls)' % (sum(r[5] > 0 for r in RF), sum(r[5] == 0 for r in RF), sum(r[5] == 0 for r in RF)/38))
print('  recent exams of the women without targets: %d false regions in %d exams (%.2f per exam), off paint %d' % (sum(not HAS[r[0]] for r in RF), len(NW), sum(not HAS[r[0]] for r in RF)/len(NW), sum((not HAS[r[0]]) and r[5] == 0 for r in RF)))

print('\nD. the four error counts against the threshold (candidate groups only: K10 answers held at their own score). In-sample; not used to choose.')
print('  threshold | missed | false | women missed | false women')
B = {w: {im: dict(regs=sorted(set(A[w][im]['regs']) | set(R[w][im]['regs']))) for im in IM[:2]} for w in WOMEN}
for thr in (-0.6, -0.3, 0.0, 0.1, 0.2, 0.3, 0.5, 0.7, 1.0, 1.5, 2.0, 3.0):
    ans = {(w, im): [r for r in B[w][im]['regs'] if r[2] >= thr] for w in WOMEN for im in IM[:2]}; e = evaluate(ans, WOMEN)
    print('  %5.1f | %2d | %2d | %d %s | %d %s' % (thr, e['regions_missed'], e['regions_false'], len(e['women_missed']), ' '.join(e['women_missed']), len(e['women_false']), ' '.join(e['women_false'])))

print('\nE. prediction on a set of 30 women with regions and 30 without (bootstrap over women within each stratum, 20000 draws; per woman:')
print('   her targets missed, her false regions, missed woman, false woman, as measured here in-sample at threshold 0)')
per = {}
for w in WOMEN:
    ans = {(w, im): [r for r in R[w][im]['regs'] if r[2] >= 0] for im in IM[:2]}; e = evaluate(ans, [w])
    per[w] = (e['regions_missed'], e['regions_false'], len(e['women_missed']), len(e['women_false']), e['n_targets'])
rng = np.random.default_rng(0); XT = np.array([per[w] for w in TW]); XN = np.array([per[w] for w in NW]); draws = []
for _ in range(20000):
    a = XT[rng.integers(0, len(XT), 30)].sum(0); b = XN[rng.integers(0, len(XN), 30)].sum(0); draws.append(a+b)
draws = np.array(draws)
for j, nm in enumerate(('target regions missed', 'false regions', 'women missed', 'false women', 'target regions (for scale)')):
    print('  %-28s mean %5.1f | 5 %% %4.0f | median %4.0f | 95 %% %4.0f' % (nm, draws[:, j].mean(), *np.quantile(draws[:, j], [.05, .5, .95])))
print('  per stratum, in-sample: women with targets: %d missed regions of %d, %d false regions, %d women missed of %d; women without: %d false regions, %d false women of %d'
      % (XT[:, 0].sum(), XT[:, 4].sum(), XT[:, 1].sum(), XT[:, 2].sum(), len(TW), XN[:, 1].sum(), XN[:, 3].sum(), len(NW)))
from scipy.stats import beta
def cp(k, n, a=0.10): return (beta.ppf(a/2, k, n-k+1) if k else 0.0, beta.ppf(1-a/2, k+1, n-k) if k < n else 1.0)
k, n = int(XT[:, 2].sum()), len(TW); lo, hi = cp(k, n); print('  women missed: %d of %d; 90 %% interval of the rate (%.3f, %.3f) -> of 30: %.1f to %.1f' % (k, n, lo, hi, 30*lo, 30*hi))
k, n = int(XN[:, 3].sum()), len(NW); lo, hi = cp(k, n); print('  false women: %d of %d; 90 %% interval of the rate (%.3f, %.3f) -> of 30: %.1f to %.1f' % (k, n, lo, hi, 30*lo, 30*hi))
