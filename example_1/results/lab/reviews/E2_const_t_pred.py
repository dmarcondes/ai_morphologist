# E2_const_t_pred.py : review E2. The prediction of k19_score.py (bootstrap of women within strata, 30 + 30) and what it can say about
# missed women. (1) the lab's bootstrap re-run (same seed); (2) P(>= 1 missed woman of 30) by resampling the women's margins (best true
# region per woman with targets) -- below 0, and below delta; (3) a smoothed bootstrap: margin + a score perturbation drawn from the
# measured changes of true-region scores between runs of the same rules (front-end recalibrations K6, K21, K15; leave-one-woman-out tables;
# 16-row trim); (4) binomial: P(>= 1 of 30) under Beta posteriors of the rate given 0 of 19. Run from the lab root. Writes nothing.
import sys, pickle, numpy as np
sys.path.insert(0, 'work/lab')
from evalreg import evaluate, targets
from scipy.special import betaln
IM = ['CC_recent', 'MLO_recent']; WOMEN = [f'w{i:02d}' for i in range(1, 39)]
ld = lambda run: {w: pickle.load(open(f'work/r2/out_{run}/{w}.pkl', 'rb')) for w in WOMEN}
R = ld('X1d'); A = ld('Fall')
HAS = {w: sum(targets(w, im)[0] for im in IM) > 0 for w in WOMEN}; TW = [w for w in WOMEN if HAS[w]]; NW = [w for w in WOMEN if not HAS[w]]


def hit(w, im, cy, cx):
    n, dts = targets(w, im)
    if not n: return -1
    d = [dt[int(round(cy)), int(round(cx))] for dt in dts]
    return int(np.argmin(d)) if min(d) <= 2.0 else -1


def margins(Rr, Aa=None):
    m = {}
    for w in TW:
        bt = -np.inf
        for src in ([Aa] if Aa else [])+[Rr]:
            for im in IM:
                for (cy, cx, sc) in src[w][im]['regs']:
                    if hit(w, im, cy, cx) >= 0: bt = max(bt, sc)
        m[w] = bt
    return m


def true_scores(Rr):
    """(w, im, k) -> best score of a region finding target k, at the run's threshold."""
    out = {}
    for w in TW:
        for im in IM:
            for (cy, cx, sc) in Rr[w][im]['regs']:
                k = hit(w, im, cy, cx)
                if k >= 0: out[(w, im, k)] = max(out.get((w, im, k), -np.inf), sc)
    return out


if __name__ == '__main__':
    M = margins(R, A); v = np.array([M[w] for w in TW])
    print('margins of the 19 women with targets (best true region):', ' '.join(f'{w} {M[w]:.2f}' for w in sorted(TW, key=M.get)))
    # (1) lab bootstrap
    per = {}
    for w in WOMEN:
        e = evaluate({(w, im): [r for r in R[w][im]['regs'] if r[2] >= 0] for im in IM}, [w])
        per[w] = (e['regions_missed'], e['regions_false'], len(e['women_missed']), len(e['women_false']))
    rng = np.random.default_rng(0); XT = np.array([per[w] for w in TW]); XN = np.array([per[w] for w in NW]); D = []
    for _ in range(20000):
        D.append(XT[rng.integers(0, 19, 30)].sum(0)+XN[rng.integers(0, 19, 30)].sum(0))
    D = np.array(D)
    for j, nm in enumerate(('missed regions', 'false regions', 'missed women', 'false women')):
        print(f'(1) {nm:15s} mean {D[:, j].mean():5.2f}  5% {np.quantile(D[:, j], .05):.0f}  95% {np.quantile(D[:, j], .95):.0f}  P(>=1) {(D[:, j] >= 1).mean():.4f}')
    # (2) margins resampled
    rng = np.random.default_rng(1); S = rng.integers(0, 19, (20000, 30)); MV = v[S]
    for dl in (0.0, 0.15, 0.25, 0.5, 1.0):
        k = (MV < dl).sum(1); print(f'(2) resampled margins: women of 30 with margin < {dl:.2f}: mean {k.mean():.2f}, P(>= 1) {(k >= 1).mean():.4f}')
    # (3) perturbations of true-region scores between runs of the same rules
    base = true_scores(R); pool = []
    pairs = [('C3unregistered', 'K6shrink'), ('K6shrink', 'K21shape'), ('K21shape', 'X1d'), ('X1d', 'LOO'), ('X1d', 'Ftrim')]
    print('(3) changes of true-region scores (adopted score of the first run < 3) between runs:')
    for a, b in pairs:
        Sa = true_scores(ld(a)); Sb = true_scores(ld(b)); d = []; lost = 0
        for k, s in Sa.items():
            if s >= 3: continue
            if k in Sb: d.append(Sb[k]-s)
            else: lost += 1
        d = np.array(d); pool += list(d)
        print(f'    {a} -> {b}: n {len(d)} matched, {lost} lost below 0 (censored); median {np.median(d):+.2f}, sd {d.std():.2f}, |d| q90 {np.quantile(np.abs(d), .9):.2f}')
    pool = np.array(pool); print(f'    pooled n {len(pool)}: sd {pool.std():.2f}, 1.4826 MAD {1.4826*np.median(np.abs(pool-np.median(pool))):.2f} (censored losses not in the pool: optimistic)')
    rng = np.random.default_rng(2)
    for nm, eps in (('pooled empirical', lambda n: rng.choice(pool, n)), ('normal sd 0.3', lambda n: rng.normal(0, 0.3, n)), ('normal sd 0.5', lambda n: rng.normal(0, 0.5, n))):
        S = rng.integers(0, 19, (20000, 30)); MV = v[S]+eps(S.size).reshape(S.shape); k = (MV < 0).sum(1)
        print(f'(3) smoothed bootstrap ({nm}): missed women of 30: mean {k.mean():.2f}, 5% {np.quantile(k, .05):.0f}, 95% {np.quantile(k, .95):.0f}, P(>= 1) {(k >= 1).mean():.3f}')
    # (4) binomial with a posterior for the rate given 0 of 19
    for nm, a, b in (('Jeffreys Beta(0.5, 19.5)', 0.5, 19.5), ('uniform Beta(1, 20)', 1, 20)):
        p0 = np.exp(betaln(a, b+30)-betaln(a, b)); mean = 30*a/(a+b)
        print(f'(4) {nm}: expected missed of 30 {mean:.2f}; P(>= 1 of 30) {1-p0:.3f}')
    print('(4) at the Clopper-Pearson upper bound 0.146: P(>= 1 of 30) %.3f; at 1/19: %.3f' % (1-(1-0.146)**30, 1-(1-1/19)**30))
