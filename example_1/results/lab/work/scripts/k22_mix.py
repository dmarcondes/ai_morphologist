# k22_mix.py [grtag=x1] [eps=1.0] : K22, the residual tolerance RES of the registered rules as a quantile of a fitted component.
# Data as k10_resid.py: after registration (NFA <= eps), distance D from each answer (S >= ln 7, outside target regions) of one exam to the
# nearest object (S >= -1.5) of the other. Model: with probability p the answer has its counterpart at distance R, R Rayleigh(sigma) (isotropic
# Gaussian error), and the other objects are Poisson of the measured density lam: P(D > d) = [1 - p + p exp(-d^2 / 2 sigma^2)] exp(-lam pi d^2).
# p, sigma by maximum likelihood; interval by bootstrap over women (500). Printed: the quantile of the matched component at 1.5, 2, 3 mm.
import sys, math, pickle, numpy as np
from scipy.optimize import minimize
sys.path.insert(0, 'work/scripts')
from objlib import *
tag = sys.argv[1] if len(sys.argv) > 1 else 'x1'; eps = float(sys.argv[2]) if len(sys.argv) > 2 else 1.0; LV = -1.5
REG = pickle.load(open(f'work/r2/k10_reg_{tag}.pkl', 'rb')); rows = []
for (w, v), r in REG.items():
    if r['nfa'] > eps: continue
    L = load(tag, w); R = L[v+'_recent']; Q = L[v+'_prior']; Pq = temporal.carry(Q['P'], r)
    for (a, Pa, b, Pb, im) in ((R, R['P'], Q, Pq, v+'_prior'), (Q, Pq, R, R['P'], v+'_recent')):
        sa = (a['S'] >= math.log(7)) & ~a['inreg']; sb = b['S'] >= LV
        if not sa.any() or not sb.any(): continue
        Dm = np.hypot(Pa[sa][:, None, 0]-Pb[sb][None, :, 0], Pa[sa][:, None, 1]-Pb[sb][None, :, 1]).min(1)
        dens = sb.sum()/temporal.breast_area(L[im]['geo'])
        for i, d in enumerate(Dm): rows.append((d, dens, a['paint'][sa][i], a['A'][sa][i], WOMEN.index(w)))
T = np.array(rows)


def fit(T):
    d = np.maximum(T[:, 0], 0.02); lam = T[:, 1]

    def nll(th):
        p = 1/(1+math.exp(-th[0])); s2 = math.exp(2*th[1]); g = np.exp(-d*d/(2*s2))
        f = p*(d/s2)*g+(1-p+p*g)*2*lam*math.pi*d
        return -np.sum(np.log(f)-lam*math.pi*d*d)
    best = min((minimize(nll, x0, method='Nelder-Mead') for x0 in ((0.0, 0.0), (1.0, 0.5), (-1.0, -0.5))), key=lambda o: o.fun)
    return 1/(1+math.exp(-best.x[0])), math.exp(best.x[1])


def q(s, d): return 1-math.exp(-d*d/(2*s*s))


rng = np.random.default_rng(0)
print(f'cache {tag}, pairs with NFA_reg <= {eps:g}: {len(T)} answers outside target regions (both directions)')
for nm, s in (('painted', T[:, 2] == 1), ('unpainted (image painted)', T[:, 2] == 0), ('body >= 1 mm2', T[:, 3] >= 1), ('all', T[:, 0] >= 0)):
    X = T[s]; p, sg = fit(X); B = []
    ws = np.unique(X[:, 4])
    for r in range(500):
        pick = rng.choice(ws, len(ws)); Y = np.concatenate([X[X[:, 4] == w] for w in pick]); B.append(fit(Y))
    B = np.array(B); lo, hi = np.quantile(B, (.05, .95), axis=0)
    print(f'  {nm}: n {len(X)} from {len(ws)} women | share with a counterpart p = {p:.2f} ({lo[0]:.2f}-{hi[0]:.2f}) | sigma = {sg:.2f} mm ({lo[1]:.2f}-{hi[1]:.2f})'
          f' | matched component within 1.5 / 2 / 3 mm: {q(sg, 1.5):.2f} / {q(sg, 2):.2f} ({q(hi[1], 2):.2f}-{q(lo[1], 2):.2f}) / {q(sg, 3):.2f}'
          f' | chance object within 2 mm: {(1-np.exp(-X[:, 1]*math.pi*4)).mean():.3f}')
