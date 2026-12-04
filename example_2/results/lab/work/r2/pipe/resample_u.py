"""C1 (M c): how far the evidence u of a FIXED value moves when the list that certifies it is resampled.
For every frame, statistic and band of the cache: the law of the list (m3.fit_law); the values x_t at which that law
gives u = t (t = 3, 5, 8, 12); then B bootstrap resamples of the list, law refitted, u(x_t) recomputed.
Reported: median and 90% quantile over lists of the bootstrap sd of u, and of the ratio sd/t; the same for the
round-1 law (rank law + tail anchored at rank k0 = 25) for comparison.
  python3 work/r2/pipe/resample_u.py CACHE  ->  work/r2/tables/resample_u_CACHE.txt"""
import os, sys, pickle, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import m3
name = sys.argv[1]; D = pickle.load(open('work/r2/cache/%s.pkl' % name, 'rb')); P = dict(m3.P3); P.update(D['P']); P['pred_r'] = True; rng = np.random.default_rng(0)
TS = [3.0, 5.0, 8.0, 12.0]; Bn = 40
def r1_law(x):          # round-1 BandLaw: rank law, tail beyond rank k0 with mean-excess scale of the k0 largest
    xs = np.sort(x)[::-1]; n = len(xs); k0 = min(25, n - 1); t = xs[k0]; th = max(np.mean(xs[:k0] - t), 1e-9)
    def u(v):
        rk = np.searchsorted(-xs, -v, side='right'); ub = -np.log(np.maximum(rk, 1) / (n + 1.0))
        return np.where(v > t, np.maximum(-np.log(k0 / (n + 1.0)) + (v - t) / th, ub), ub)
    return u
def invert(u_of, x, t):  # value at which the law gives u = t (bisection on a bracket above the list's median)
    lo, hi = np.median(x), x.max() + 50 * (x.max() - np.median(x)) + 1e-6
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if u_of(np.array([mid]))[0] < t: lo = mid
        else: hi = mid
    return 0.5 * (lo + hi)
out = {('r2', t): [] for t in TS}; out.update({('r1', t): [] for t in TS}); nl = 0
fids = sorted(D['objs'])[::3]
for f in fids:
    O = D['objs'][f]; T = O['pk']
    for k in range(O['K']):
        for b in range(len(P['bands'])):
            x = T[(T[:, 3] == k) & (T[:, 4] == b), 5 + k]
            if len(x) < 60: continue
            law = m3.fit_law(x, np.ones(len(x)), P)
            if law is None: continue
            nl += 1
            for tag, mk in (('r2', lambda v: (lambda L: (lambda z: m3.apply_law(L, z)))(m3.fit_law(v, np.ones(len(v)), P))), ('r1', r1_law)):
                u0 = mk(x); xt = [invert(u0, x, t) for t in TS]; us = []
                for _ in range(Bn):
                    xb = x[rng.integers(0, len(x), len(x))]
                    try: us.append(mk(xb)(np.array(xt)))
                    except Exception: pass
                us = np.array(us)
                for j, t in enumerate(TS): out[(tag, t)].append(us[:, j].std())
with open('work/r2/tables/resample_u_%s.txt' % name, 'w') as fh:
    def pr(s): print(s); fh.write(s + '\n')
    pr('bootstrap sd of the evidence u of a fixed value, over %d lists (every third frame, %d resamples each); cache %s' % (nl, Bn, name))
    pr('law                      u=3: median  q90 |  u=5: median  q90 |  u=8: median  q90 | u=12: median  q90')
    for tag, lab in (('r2', 'round 2 (top 30%, censored)'), ('r1', 'round 1 (25 largest)      ')):
        pr(lab + '  ' + ' | '.join('     %5.2f %5.2f' % (np.median(out[(tag, t)]), np.quantile(out[(tag, t)], 0.9)) for t in TS))
