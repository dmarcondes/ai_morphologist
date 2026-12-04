"""Reviewer M round 3: marginal ML of the hierarchical model a ~ Gamma(mean, sd), q ~ Beta(alpha, beta) with alpha >= 1
(no mass piling at q = 0; beta free, so a J-shape at q = 1 is allowed), per-frame likelihood of the lab's EM law
integrated on a grid; all frames and per session. Input /tmp/revM3/priors/data.pkl. Output /tmp/revM3/priors/marg_tables.txt
  OMP_NUM_THREADS=1 python3 reviews/m3_priors_marg.py"""
import os, sys, pickle, numpy as np
os.environ['OMP_NUM_THREADS'] = '1'
from scipy.optimize import minimize
from scipy.special import gammaln
from scipy.stats import chi2
OUT = '/tmp/revM3/priors'; D = pickle.load(open(OUT + '/data.pkl', 'rb')); L = []
def log(s=''): print(s, flush=True); L.append(s)
SES = ['morning', 'noon', 'afternoon']
sets = {}
for g, nm in ((0, 'visible'), (1, 'thermal')): sets[nm] = [(d['U'][:, g], d['UM'][:, g]) for d in D['cand']]
sets['object'] = [(d['z'], np.zeros(len(d['z']))) for d in D['obj']]
sess = {'visible': [d['s'] for d in D['cand']], 'thermal': [d['s'] for d in D['cand']], 'object': [d['s'] for d in D['obj']]}
AG = np.exp(np.linspace(np.log(2e-3), 0.0, 320)); XQ = np.linspace(-7, 7, 161); QG = 1 / (1 + np.exp(-XQ))
lA = np.log(AG); lQ = np.log(QG); l1Q = np.log1p(-QG)
def frame_ll(fr):
    """u > 0: q a exp(-a (u - um)) + (1 - q) exp(-u) ; u = 0: 1 - q   (the law hyper._ml maximises)"""
    out = np.zeros((len(fr), len(AG), len(QG)))
    for i, (u, um) in enumerate(fr):
        acc = (u == 0).sum() * l1Q[None, :] + np.zeros((len(AG), 1))
        for uu, mm in zip(u[u > 0], um[u > 0]): acc += np.logaddexp(lQ[None, :] + (lA - AG * (uu - mm))[:, None], l1Q[None, :] - uu)
        out[i] = acc
    return out
def _pm(x, x0):
    w = np.zeros(len(x)); j = int(np.clip(np.searchsorted(x, x0) - 1, 0, len(x) - 2)); t = float(np.clip((x0 - x[j]) / (x[j + 1] - x[j]), 0, 1)); w[j] = 1 - t; w[j + 1] = t; return w
def wa_(mu, sd):
    if sd <= 0: return _pm(lA, np.log(mu))
    k = (mu / sd) ** 2; r = mu / sd ** 2; lw = (k - 1) * lA - r * AG + lA; lw -= lw.max(); w = np.exp(lw); return w / w.sum()
def wq_ab(al, be):
    lw = (al - 1) * lQ + (be - 1) * l1Q + lQ + l1Q; lw -= lw.max(); w = np.exp(lw); return w / w.sum()
def beta_ms(al, be): m = al / (al + be); return m, np.sqrt(m * (1 - m) / (al + be + 1))
class Marg:
    def __init__(s, LL): s.mx = LL.max((1, 2)); s.F, s.A, s.Q = LL.shape; s.E = np.exp(LL - s.mx[:, None, None]).reshape(-1, s.Q)
    def ll(s, wa, wq): v = (s.E @ wq).reshape(s.F, s.A) @ wa; return float(np.sum(np.log(np.maximum(v, 1e-300)) + s.mx))
    def fit(s, fix_sa=None, fix_sq=None, x0=None, multi=True):
        """x = [log mu_a, log sd_a, q-part]; q-part: (log(alpha - 1), log beta) if sd_q free; logit(mean q) if sd_q fixed"""
        def unpack(x):
            mu_a = np.exp(x[0]); sd_a = fix_sa if fix_sa is not None else np.exp(x[1])
            if fix_sq is None: al = 1 + np.exp(x[2]); be = np.exp(x[3]); m, sq = beta_ms(al, be)
            else:
                m = 1 / (1 + np.exp(-x[2])); sq = fix_sq
                if sq > 0: kap = m * (1 - m) / sq ** 2 - 1; al, be = m * kap, (1 - m) * kap
                else: al = be = np.inf
            return mu_a, sd_a, m, sq, al, be
        def f(x):
            mu_a, sd_a, m, sq, al, be = unpack(x)
            if fix_sq is not None and fix_sq > 0 and (al < 1 or be <= 0): return 1e300
            wq = _pm(XQ, np.log(m / (1 - m))) if (fix_sq is not None and fix_sq <= 0) else wq_ab(al, be)
            return -s.ll(wa_(mu_a, sd_a), wq)
        mu_a, sd_a, m, sq = x0[:4]; m = min(max(m, 0.05), 0.97)
        if fix_sq is None:
            kap = max(m * (1 - m) / max(sq, 0.02) ** 2 - 1, 1.5 / m); al = max(m * kap, 1.05); be = (1 - m) * kap; q0 = [np.log(al - 1), np.log(be)]
        else: q0 = [np.log(m / (1 - m)), 0.0]
        st0 = np.array([np.log(mu_a), np.log(max(sd_a, 2e-3))] + q0); starts = [st0]
        if multi: starts += [st0 + np.array([0, -1.0, 0.7, 0.7]), st0 + np.array([0, 0.5, -0.7, -0.7])]
        best = None
        for st in starts:
            r = minimize(f, st, method='Nelder-Mead', options=dict(xatol=1e-3, fatol=1e-4, maxiter=1500, maxfev=3000))
            if best is None or r.fun < best.fun: best = r
        return unpack(best.x), -best.fun
log('# 3. marginal ML: a ~ Gamma(mean, sd) truncated to [2e-3, 1]; q ~ Beta(alpha, beta), alpha >= 1, beta > 0; independent across frames')
log('grid: a 320 log-spaced points in [2e-3, 1]; q 161 logit-spaced points in [0.0009, 0.9991]; sd = 0: point mass (linear between the two nodes)')
log('LR = 2 (logL_free - logL_restricted); boundary null: p ~ 0.5 P(chi2_1 > LR). q law reported as mean, sd (and alpha, beta).')
R = {}
for nm, fr in sets.items():
    LLall = frame_ll(fr)
    for tag in ['all'] + SES:
        idx = np.arange(len(fr)) if tag == 'all' else np.array([i for i, s in enumerate(sess[nm]) if s == tag])
        mg = Marg(LLall[idx]); x0 = (0.1 if nm != 'object' else 0.07, 0.02, 0.85 if nm != 'thermal' else 0.55, 0.15)
        th, lf = mg.fit(x0=x0); a0, l0a = mg.fit(fix_sa=0.0, x0=th); q0, l0q = mg.fit(fix_sq=0.0, x0=th); b0, l00 = mg.fit(fix_sa=0.0, fix_sq=0.0, x0=th)
        lr = lambda l: (2 * (lf - l), 0.5 * chi2.sf(max(2 * (lf - l), 0), 1))
        pa = [(sa, mg.fit(fix_sa=sa, x0=th, multi=False)[1] - lf) for sa in (0.0, 0.005, 0.01, 0.015, 0.02, 0.03, 0.04)]
        pq = [(sq, mg.fit(fix_sq=sq, x0=th, multi=False)[1] - lf) for sq in (0.0, 0.03, 0.06, 0.1, 0.15, 0.2, 0.25)]
        log('%-8s %-9s frames %3d | free: a mean %.4f sd %.4f ; q mean %.4f sd %.4f (Beta %.2f, %.2f) ; logL %.2f' % (nm, tag, len(idx), th[0], th[1], th[2], th[3], th[4], th[5], lf))
        log('%-18s sd_a=0: a %.4f, LR %.2f (p %.3g) | sd_q=0: q %.4f, a sd %.4f, LR %.2f (p %.3g) | both 0: a %.4f q %.4f, LR %.2f (2 df)' % ('', a0[0], *lr(l0a), q0[2], q0[1], *lr(l0q), b0[0], b0[2], 2 * (lf - l00)))
        log('%-18s profile logL - max over sd_a: %s' % ('', '  '.join('%.3f:%.2f' % p for p in pa)))
        log('%-18s profile logL - max over sd_q: %s' % ('', '  '.join('%.2f:%.2f' % p for p in pq)))
        R[(nm, tag)] = dict(free=th, lf=lf, sa0=(a0, l0a), sq0=(q0, l0q), both0=(b0, l00), prof_a=pa, prof_q=pq)
    del LLall
pickle.dump(R, open(OUT + '/marg.pkl', 'wb')); open(OUT + '/marg_tables.txt', 'w').write('\n'.join(L) + '\n')
