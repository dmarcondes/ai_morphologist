"""Reviewer M round 3: robustness of the between-frame sd of a to the q law. q is a free nuisance per frame (profiled
out on the grid), a ~ Gamma(mean, sd) across frames by marginal ML (1-D integral on the grid). Output /tmp/revM3/priors/prof_tables.txt
  OMP_NUM_THREADS=1 python3 reviews/m3_priors_prof.py"""
import os, sys, pickle, numpy as np
os.environ['OMP_NUM_THREADS'] = '1'
from scipy.optimize import minimize
from scipy.stats import chi2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
OUT = '/tmp/revM3/priors'; D = pickle.load(open(OUT + '/data.pkl', 'rb')); L = []
def log(s=''): print(s, flush=True); L.append(s)
import importlib.util
sp = importlib.util.spec_from_file_location('m3pm', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'm3_priors_marg.py'))
src = open(sp.origin).read().split("log('# 3.")[0]; ns = {'__file__': sp.origin}; exec(compile(src, sp.origin, 'exec'), ns)   # definitions only
frame_ll, wa_, AG, sets, sess, SES = ns['frame_ll'], ns['wa_'], ns['AG'], ns['sets'], ns['sess'], ns['SES']
log('# 3b. a ~ Gamma(mean, sd) across frames, q profiled out per frame (max over the q grid); marginal ML over a on the grid')
for nm, fr in sets.items():
    P = frame_ll(fr).max(2)          # (frames, a grid)
    for tag in ['all'] + SES:
        idx = np.arange(len(fr)) if tag == 'all' else np.array([i for i, s in enumerate(sess[nm]) if s == tag])
        mx = P[idx].max(1); E = np.exp(P[idx] - mx[:, None])
        ll = lambda mu, sd: float(np.sum(np.log(np.maximum(E @ wa_(mu, sd), 1e-300)) + mx))
        best = None
        for st in ([np.log(0.1), np.log(0.02)], [np.log(0.1), np.log(0.005)], [np.log(0.07), np.log(0.05)]):
            r = minimize(lambda x: -ll(np.exp(x[0]), np.exp(x[1])), st, method='Nelder-Mead', options=dict(xatol=1e-4, fatol=1e-5))
            if best is None or r.fun < best.fun: best = r
        mu, sd = np.exp(best.x); lf = -best.fun
        r0 = minimize(lambda x: -ll(np.exp(x[0]), 0.0), [np.log(mu)], method='Nelder-Mead'); l0 = -r0.fun; LR = 2 * (lf - l0)
        prof = [(s_, max(-minimize(lambda x: -ll(np.exp(x[0]), s_), [np.log(mu)], method='Nelder-Mead').fun, -1e9) - lf) for s_ in (0.005, 0.01, 0.015, 0.02, 0.03, 0.04)]
        log('%-8s %-9s frames %3d: a mean %.4f sd %.4f (sd 0: a %.4f) LR %.2f p %.3g | profile sd_a: %s' % (nm, tag, len(idx), mu, sd, np.exp(r0.x[0]), LR, 0.5 * chi2.sf(max(LR, 0), 1), '  '.join('%.3f:%.2f' % p for p in prof)))
open(OUT + '/prof_tables.txt', 'w').write('\n'.join(L) + '\n')
