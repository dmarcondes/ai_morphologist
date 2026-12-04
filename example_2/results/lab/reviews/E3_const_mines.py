"""Reviewer E3 (constants): the mean number of mines in view, PARAMS mines = (1.0, 0.0867), and item (d): the law of the
number of sites in view per registered frame, from the repaired layout (work/r3/layout/layouts.pkl), with my own
projection code (site map_xy -> frame px by the frame's similarity G = (a, c): p = (z - c)/a; in view = centre in
[-0.5, W-0.5] x [-0.5, H-0.5], as layout_tools). Goodness of fit of the exponential-Poisson (geometric) law against
Gamma-Poisson (negative binomial) laws. No operator output is used.
  python3 -B reviews/E3_const_mines.py"""
import pickle, numpy as np
from scipy.special import gammaln
from scipy.optimize import minimize
LAB = '/lab'; lay = pickle.load(open(LAB + '/work/r3/layout/layouts.pkl', 'rb'))
FIDS = ['f%04d' % i for i in range(1, 218)]; SE = ['morning', 'noon', 'afternoon']
def sess(f): n = int(f[1:]); return 0 if n <= 75 else (1 if n <= 158 else 2)
H, W = lay['H'], lay['W']
nb = {f: len(np.load(LAB + '/data/%s/frame_target.npz' % f, allow_pickle=True)['boxes']) for f in FIDS}
rows = []
for f in FIDS:
    fr = lay['frames'][f]
    if not fr['registered']: rows.append((f, sess(f), False, -1, -1, nb[f])); continue
    a, c = fr['G']; S = [s for s in lay['sites'].values() if s['sess'] == fr['sess']]
    z = np.array([complex(*s['map_xy']) for s in S]); p = (z - c) / a; y, x = p.imag, p.real
    inv = (x >= -0.5) & (x <= W - 0.5) & (y >= -0.5) & (y <= H - 0.5)
    kind = np.array([s.get('kind', 'boxed') for s in S])
    rows.append((f, sess(f), True, int((inv & (kind == 'boxed')).sum()), int(inv.sum()), nb[f]))
reg = [r for r in rows if r[2]]; n = np.array([r[3] for r in reg]); npb = np.array([r[4] for r in reg]); ss = np.array([r[1] for r in reg])
print('registered frames: %d of %d; unregistered by session: %s' % (len(reg), len(rows), [sum(1 for r in rows if not r[2] and r[1] == s) for s in range(3)]))
def desc(v):
    q = np.percentile(v, [5, 10, 25, 50, 75, 95])
    return 'n %3d mean %.3f sd %.3f (ddof1 %.3f) min %d q05 %.1f q10 %.1f q25 %.1f med %.1f q75 %.1f q95 %.1f max %d | frames with 0,1,2,3 sites: %s' % (
        len(v), v.mean(), v.std(), v.std(ddof=1), v.min(), *q, v.max(), [int((v == j).sum()) for j in range(4)])
print('\n=== sites of kind boxed in view per registered frame (the population of mines = (1, 0.0867)) ===')
print(' all       ', desc(n))
for s in range(3): print(' %-10s' % SE[s], desc(n[ss == s]))
print(' boxed + probable sites, all:', desc(npb))
m = n.mean(); print('\nmean %.4f -> rate 1/mean = %.5f (PARAMS 0.0867 -> mean %.3f); session-out means (morning/noon/afternoon left out): %s' % (
    m, 1 / m, 1 / 0.0867, ' / '.join('%.2f' % n[ss != s].mean() for s in range(3))))
print('histogram of sites in view (value:frames):', {int(k): int((n == k).sum()) for k in np.unique(n)})
ub = [r for r in rows if not r[2]]
print('\nunregistered frames (no layout count): number of boxes per frame: %s ; frames with 0-3 boxes: %d of %d' % (sorted(r[5] for r in ub), sum(r[5] <= 3 for r in ub), len(ub)))
print('all 217 frames: frames with 0, 1, 2, 3 boxes: %s ; min boxes %d' % ([sum(nb[f] == j for f in FIDS) for j in range(4)], min(nb.values())))
print('registered frames: min boxes %d ; frames registered with exactly 3 boxes: %d' % (min(r[5] for r in reg), sum(r[5] == 3 for r in reg)))
# ---- laws of the count
def lp_nb(v, sh, rt):   # mu ~ Gamma(shape, rate), v | mu ~ Poisson(mu)
    return gammaln(v + sh) - gammaln(sh) - gammaln(v + 1) + sh * np.log(rt / (1 + rt)) - v * np.log(1 + rt)
def lp_pois(v, mu): return v * np.log(mu) - mu - gammaln(v + 1)
o = minimize(lambda t: -lp_nb(n, np.exp(t[0]), np.exp(t[1])).sum(), [np.log(6.0), np.log(0.5)], method='Nelder-Mead', options=dict(xatol=1e-8, fatol=1e-10, maxiter=4000))
shM, rtM = np.exp(o.x); sh_mom = m ** 2 / max(n.var() - m, 1e-9); rt_mom = m / max(n.var() - m, 1e-9)
LAWS = [('exponential-Poisson = geometric, Gamma(1, 0.0867) [PARAMS]', lambda v: lp_nb(v, 1.0, 0.0867)),
        ('Gamma(6.16, 0.534)-Poisson [lab, rejected]', lambda v: lp_nb(v, 6.16, 0.534)),
        ('Gamma-Poisson, moments of mu (var(n) - mean(n)): Gamma(%.2f, %.3f)' % (sh_mom, rt_mom), lambda v: lp_nb(v, sh_mom, rt_mom)),
        ('Gamma-Poisson, ML fit to the counts: Gamma(%.2f, %.3f)' % (shM, rtM), lambda v: lp_nb(v, shM, rtM)),
        ('Poisson(%.2f) (no spread of mu)' % m, lambda v: lp_pois(v, m))]
print('\n=== log-likelihood of the 185 counts (natural log) ; per session ; P(count <= 3) and the frames expected with 0-3 sites among 185 (observed 0) ; truncated at >= 4 (registration selects frames with >= 3-4 boxes) ===')
k = np.arange(0, 4)
for nm, f in LAWS:
    p3 = np.exp(f(k)).sum(); LLt = (f(n) - np.log(1 - p3)).sum()
    print(' %-70s total %9.2f | %s | P(<=3) %.4f, expected %.1f | truncated total %9.2f' % (nm, f(n).sum(), ' / '.join('%.2f' % f(n[ss == s]).sum() for s in range(3)), p3, 185 * p3, LLt))
g = LAWS[0][1](n).sum(); G = LAWS[1][1](n).sum(); GM = LAWS[3][1](n).sum()
print('\nlog LR Gamma(6.16,0.534) vs geometric: %.2f nats (%.3f per frame); ML Gamma-Poisson vs geometric: %.2f nats' % (G - g, (G - g) / len(n), GM - g))
k = np.arange(0, 4); p3t = [1 - np.exp(f(k)).sum() for _, f in LAWS]
print('truncated (>=4) log LR Gamma(6.16,0.534) vs geometric: %.2f nats' % ((LAWS[1][1](n).sum() - np.log(p3t[1]) * len(n)) - (LAWS[0][1](n).sum() - np.log(p3t[0]) * len(n))))
# one-sided goodness of fit on the left tail: P(min of 185 >= 4) under each law
for nm, f in LAWS[:2]: print('P(all 185 counts >= 4 | %s) = %.3e' % (nm.split(' [')[0], (1 - np.exp(f(np.arange(4))).sum()) ** 185))
print('per session (morning / noon / afternoon) min sites in view: %s ; frames with < 6 sites: %s' % ([int(n[ss == s].min()) for s in range(3)], [int((n[ss == s] < 6).sum()) for s in range(3)]))
# ---- all 217 frames: the 32 unregistered frames enter as censored counts, n >= (number of boxes) (a box is a mine in view
# except the 3 slips, which are in registered frames); this removes the selection of the registered population
bu = np.array([r[5] for r in ub])
def lsurv(f, b): return np.log(np.maximum(1 - np.array([np.exp(f(np.arange(int(q)))).sum() for q in b]), 1e-300))
print('\n=== 217 frames: 185 registered counts + 32 unregistered frames as censored counts n >= boxes ===')
for nm, f in LAWS: print(' %-70s log-lik %9.2f' % (nm, f(n).sum() + lsurv(f, bu).sum()))
o2 = minimize(lambda t: -(lp_nb(n, np.exp(t[0]), np.exp(t[1])).sum() + lsurv(lambda v: lp_nb(v, np.exp(t[0]), np.exp(t[1])), bu).sum()), [np.log(12.0), np.log(1.0)], method='Nelder-Mead', options=dict(xatol=1e-8, fatol=1e-10, maxiter=4000))
print(' Gamma-Poisson ML on the 217 (censored): Gamma(%.2f, %.3f), mean %.2f, log-lik %.2f' % (np.exp(o2.x[0]), np.exp(o2.x[1]), np.exp(o2.x[0] - o2.x[1]), -o2.fun))
print(' upper bound of the share of the 217 frames that can have 0-3 mines in view: %d / 217 = %.3f (geometric law: %.3f; Gamma(6.16,0.534): %.3f)' % (
    (bu <= 3).sum(), (bu <= 3).sum() / 217, np.exp(LAWS[0][1](np.arange(4))).sum(), np.exp(LAWS[1][1](np.arange(4))).sum()))
