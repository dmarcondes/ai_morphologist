"""Reviewer M round 3: is the across-frame law of (a, q) more than the sampling noise of the per-frame ML?
Input /tmp/revM3/priors/data.pkl (reviews/m3_priors_data.py). Output /tmp/revM3/priors/result_tables.txt, boot.npz.
  OMP_NUM_THREADS=1 python3 reviews/m3_priors_boot.py"""
import os, sys, pickle, numpy as np
os.environ['OMP_NUM_THREADS'] = '1'
from scipy.optimize import minimize
from scipy.special import gammaln, betaln, logsumexp
from scipy.stats import chi2
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.join(ROOT, 'work', 'r3')); import hyper
OUT = '/tmp/revM3/priors'; D = pickle.load(open(OUT + '/data.pkl', 'rb')); L = []
def log(s=''): print(s, flush=True); L.append(s)
SES = ['morning', 'noon', 'afternoon']
# ---------------------------------------------------------------- data sets: list of (u, um, got) per frame
sets = {}
for g, nm in ((0, 'visible'), (1, 'thermal')):
    sets[nm] = [(d['U'][:, g], d['UM'][:, g], d['got']) for d in D['cand']]
sets['object'] = [(d['z'], np.zeros(len(d['z'])), d['got']) for d in D['obj']]
sess = {'visible': [d['s'] for d in D['cand']], 'thermal': [d['s'] for d in D['cand']], 'object': [d['s'] for d in D['obj']]}
def pad(fr):
    m = max(len(u) for u, _, _ in fr); F = len(fr); U = np.zeros((F, m)); UM = np.zeros((F, m)); M = np.zeros((F, m), bool)
    for i, (u, um, _) in enumerate(fr): U[i, :len(u)] = u; UM[i, :len(u)] = um; M[i, :len(u)] = True
    return U, UM, M
def ml_batch(U, UM, M, iters=200):
    """hyper._ml applied to every row (padding masked), same arithmetic"""
    F = len(U); a = np.full(F, 0.2); q = np.full(F, 0.8); e = np.maximum(U - UM, 0); n = M.sum(1)
    for _ in range(iters):
        sh = np.where((U > 0) & M, q[:, None] * a[:, None] * np.exp(np.clip((1 - a[:, None]) * e + UM, -60, 60)), 0.0); tau = sh / (sh + 1 - q[:, None])
        a = np.minimum(np.maximum(tau.sum(1) / np.maximum((tau * e).sum(1), 1e-9), 1e-3), 1.0); q = np.minimum(np.maximum(tau.sum(1) / n, 0.02), 0.999)
    return a, q
def moments(a, q, w):
    R = np.column_stack([a, q]); pa, pq, mom = hyper._moments(R, w); return mom, pa, pq
# ---------------------------------------------------------------- 1. reproduction
log('# 1. reproduction (stage A / stage C of chain.estimate re-run in memory on cache fin2 with cfg_final5)')
log('model PARAMS: prior_a %s prior_q %s obj_prior_a %s obj_prior_q %s' % tuple(np.round(np.array(D['model_params'][k], float), 4).tolist() for k in ('prior_a', 'prior_q', 'obj_prior_a', 'obj_prior_q')))
log('re-estimated: prior_a %s prior_q %s obj_prior_a %s obj_prior_q %s' % (np.round(np.array(D['prA']['prior_a'], float), 4).tolist(), np.round(np.array(D['prA']['prior_q'], float), 4).tolist(),
    np.round(np.array(D['prC']['obj_prior_a'], float), 4).tolist(), np.round(np.array(D['prC']['obj_prior_q'], float), 4).tolist()))
obs = {}
for nm, fr in sets.items():
    U, UM, M = pad(fr); n = M.sum(1).astype(float)
    a1 = np.array([hyper._ml(u, um)[0] for u, um, _ in fr]); q1 = np.array([hyper._ml(u, um)[1] for u, um, _ in fr]); a2, q2 = ml_batch(U, UM, M)
    assert np.allclose(a1, a2, atol=1e-9) and np.allclose(q1, q2, atol=1e-9), nm
    mom, pa, pq = moments(a1, q1, n); obs[nm] = dict(a=a1, q=q1, n=n, mom=mom)
    log('%-8s frames %d, mines %d (n per frame min/median/max %d/%d/%d; no candidate %d; u=0 %d): per-frame ML a mean %.4f sd %.4f -> Gamma(%.3f, %.3f); q mean %.4f sd %.4f -> Beta(%.3f, %.3f); share of frames with q at 0.999: %.2f, a at 1e-3 or 1: %d'
        % (nm, len(fr), n.sum(), n.min(), np.median(n), n.max(), sum((~g).sum() for _, _, g in fr), sum((u == 0).sum() for u, _, _ in fr), mom[0], mom[1], pa[0], pa[1], mom[2], mom[3], pq[0], pq[1], (q1 >= 0.999 - 1e-9).mean(), ((a1 <= 1e-3 + 1e-12) | (a1 >= 1)).sum()))
np.savez(OUT + '/perframe.npz', **{nm + '_' + k: obs[nm][k] for nm in obs for k in ('a', 'q', 'n')})
# ---------------------------------------------------------------- pooled ML
def pooled(fr, iters=200):
    u = np.concatenate([x[0] for x in fr]); um = np.concatenate([x[1] for x in fr]); return hyper._ml(u, um, iters)
log('\n# pooled ML (hyper._ml on all mines, each with its own u_min); 200 iterations as in the lab and 20000 as a convergence check')
P0 = {}
for nm, fr in sets.items():
    P0[nm] = pooled(fr); p2 = pooled(fr, 20000); log('%-8s a0 %.4f q0 %.4f   (20000 it: a0 %.4f q0 %.4f)' % (nm, P0[nm][0], P0[nm][1], p2[0], p2[1]))
# ---------------------------------------------------------------- 2. parametric bootstrap
def simulate(fr, a0, q0, rng, way):
    out = []
    for i, (u, um, got) in enumerate(fr):
        a_ = a0[i] if np.ndim(a0) else a0; q_ = q0[i] if np.ndim(q0) else q0
        sh = rng.random(len(u)) < q_; v = np.where(sh, um + rng.exponential(1 / a_, len(u)), 0.0)
        if way == 'bg':     # silent mine: background, 0 w.p. 1 - exp(-um), else um + Exp(1); mines without a candidate stay at 0
            nz = (rng.random(len(u)) < np.exp(-um)) & got; v = np.where(~sh & nz, um + rng.exponential(1.0, len(u)), v)
        out.append((v, um, got))
    return out
def boot(nm, way, B=500, seed=20261129, per_session=False):
    fr = sets[nm]; rng = np.random.default_rng(seed); n = obs[nm]['n']; U, UM, M = pad(fr); R = np.zeros((B, 4))
    if per_session: a0 = np.array([PS[nm][s][0] for s in sess[nm]]); q0 = np.array([PS[nm][s][1] for s in sess[nm]])
    else: a0, q0 = P0[nm]
    for b in range(B):
        sim = simulate(fr, a0, q0, rng, way); Us, _, _ = pad(sim); a, q = ml_batch(Us, UM, M); R[b] = moments(a, q, n)[0]
    return R
# per-session pooled values (needed for the per-session bootstrap)
PS = {nm: {s: pooled([x for x, ss in zip(fr, sess[nm]) if ss == s]) for s in SES} for nm, fr in sets.items()}
log('\n# 2. parametric bootstrap, one (a0, q0) for all frames (pooled ML above); 500 replicates; per-frame _ml then _moments (weights n)')
log('columns: across-frame mean a | sd a | mean q | sd q ; bootstrap = mean [5%, 95%]')
BS = {}
cases = [('visible', 'zero'), ('visible', 'bg'), ('thermal', 'zero'), ('thermal', 'bg'), ('object', 'zero')]
for nm, way in cases:
    R = boot(nm, way); BS[nm + '_' + way] = R; m = obs[nm]['mom']
    log('%-8s silent=%-4s observed  %.4f | %.4f | %.4f | %.4f' % (nm, way, *m))
    log('%-8s %-11s bootstrap ' % ('', '') + ' | '.join('%.4f [%.4f, %.4f]' % (R[:, k].mean(), *np.percentile(R[:, k], [5, 95])) for k in range(4)) +
        '   share of replicates with sd >= observed: a %.3f, q %.3f' % ((R[:, 1] >= m[1]).mean(), (R[:, 3] >= m[3]).mean()))
log('\n# 2b. same, with one (a0, q0) per session (per-session pooled ML, section 4)')
for nm, way in cases:
    R = boot(nm, way, per_session=True); BS[nm + '_' + way + '_ses'] = R; m = obs[nm]['mom']
    log('%-8s silent=%-4s bootstrap ' % (nm, way) + ' | '.join('%.4f [%.4f, %.4f]' % (R[:, k].mean(), *np.percentile(R[:, k], [5, 95])) for k in range(4)) +
        '   share sd >= observed: a %.3f, q %.3f' % ((R[:, 1] >= m[1]).mean(), (R[:, 3] >= m[3]).mean()))
np.savez(OUT + '/boot.npz', **BS)
# ---------------------------------------------------------------- 3. marginal ML of the hierarchical model on a grid
AG = np.exp(np.linspace(np.log(2e-3), 0.0, 320)); QG = 1 / (1 + np.exp(-np.linspace(-7, 7, 161)))
lA = np.log(AG); lQ = np.log(QG); l1Q = np.log1p(-QG)
def frame_ll(fr):
    """per frame log-likelihood on the (a, q) grid of the law the lab's EM maximises:
    u > 0: q a exp(-a (u - um)) + (1 - q) exp(-u) ; u = 0: 1 - q"""
    out = np.zeros((len(fr), len(AG), len(QG)), np.float64)
    for i, (u, um, _) in enumerate(fr):
        n0 = (u == 0).sum(); acc = n0 * l1Q[None, :] + np.zeros((len(AG), 1))
        for uu, mm in zip(u[u > 0], um[u > 0]):
            acc += np.logaddexp(lQ[None, :] + (lA - AG * (uu - mm))[:, None], l1Q[None, :] - uu)
        out[i] = acc
    return out
def _pm(x, x0):
    """point mass at x0, linearly shared between the two neighbouring grid nodes"""
    w = np.zeros(len(x)); j = int(np.clip(np.searchsorted(x, x0) - 1, 0, len(x) - 2)); t = float(np.clip((x0 - x[j]) / (x[j + 1] - x[j]), 0, 1)); w[j] = 1 - t; w[j + 1] = t; return w
def wa_(mu, sd):
    if sd <= 0: return _pm(lA, np.log(mu))
    k = (mu / sd) ** 2; r = mu / sd ** 2; lw = k * np.log(r) - gammaln(k) + (k - 1) * lA - r * AG + lA   # density x da (log grid)
    lw -= lw.max(); w = np.exp(lw); return w / w.sum()
def wq_(m, sd):
    if sd <= 0: return _pm(np.log(QG / (1 - QG)), np.log(m / (1 - m)))
    kap = m * (1 - m) / sd ** 2 - 1
    if kap <= 0: return None
    al = m * kap; be = (1 - m) * kap; lw = (al - 1) * lQ + (be - 1) * l1Q + lQ + l1Q     # density x dq (logit grid)
    lw -= lw.max(); w = np.exp(lw); return w / w.sum()
class Marg:
    def __init__(s, LL): s.mx = LL.max((1, 2)); s.F, s.A, s.Q = LL.shape; s.E = np.exp(LL - s.mx[:, None, None]).reshape(-1, s.Q)
    def ll(s, mu_a, sd_a, mu_q, sd_q):
        wa = wa_(mu_a, sd_a); wq = wq_(mu_q, sd_q)
        if wq is None: return -1e300
        v = (s.E @ wq).reshape(s.F, s.A) @ wa; return float(np.sum(np.log(np.maximum(v, 1e-300)) + s.mx))
    def fit(s, fix_sa=None, fix_sq=None, x0=(0.1, 0.03, 0.8, 0.15), multi=True):
        def unpack(x):
            mu_a = np.exp(x[0]); mu_q = 1 / (1 + np.exp(-x[2]))
            sd_a = fix_sa if fix_sa is not None else np.exp(x[1]); sd_q = fix_sq if fix_sq is not None else np.exp(x[3]) * np.sqrt(mu_q * (1 - mu_q)) / (1 + np.exp(x[3]))
            return mu_a, sd_a, mu_q, sd_q
        f = lambda x: -s.ll(*unpack(x))
        r0 = x0[3] / np.sqrt(x0[2] * (1 - x0[2])); xs = [np.array([np.log(x0[0]), np.log(max(x0[1], 1e-3)), np.log(x0[2] / (1 - x0[2])), np.log(max(r0, 0.05) / (1 - min(r0, 0.95)))])]
        best = None
        for st in (xs + [xs[0] + np.array([0, -1.5, 0, -1.5])] if multi else xs):
            r = minimize(f, st, method='Nelder-Mead', options=dict(xatol=1e-3, fatol=1e-4, maxiter=1500, maxfev=3000))
            if best is None or r.fun < best.fun: best = r
        return unpack(best.x), -best.fun
log('\n# 3. marginal ML of the hierarchical model: a ~ Gamma (mean, sd), q ~ Beta (mean, sd), independent, per-frame likelihood integrated on a grid')
log('grid: a 320 log-spaced points in [2e-3, 1]; q 161 logit-spaced points in [0.0009, 0.9991]; sd = 0 means a point mass (shared linearly between the two neighbouring nodes)')
log('LR = 2 (logL_free - logL_sd=0); boundary null: p ~ 0.5 P(chi2_1 > LR)')
MG = {}
def marg_block(nm, fr, tag):
    LL = frame_ll(fr); mg = Marg(LL); x0 = (obs[nm]['mom'][0], obs[nm]['mom'][1], min(obs[nm]['mom'][2], 0.95), obs[nm]['mom'][3])
    th, lf = mg.fit(x0=x0); th0a, l0a = mg.fit(fix_sa=0.0, x0=x0); th0q, l0q = mg.fit(fix_sq=0.0, x0=x0); th00, l00 = mg.fit(fix_sa=0.0, fix_sq=0.0, x0=x0)
    lr = lambda l0: (2 * (lf - l0), 0.5 * chi2.sf(max(2 * (lf - l0), 0), 1))
    log('%-22s free: a mean %.4f sd %.4f | q mean %.4f sd %.4f | logL %.2f' % (tag, *th, lf))
    log('%-22s sd_a=0: a %.4f, q mean %.4f sd %.4f, LR %.2f (p %.3g) | sd_q=0: a mean %.4f sd %.4f, q %.4f, LR %.2f (p %.3g) | both 0: a %.4f q %.4f, LR %.2f (2 df)'
        % ('', th0a[0], th0a[2], th0a[3], *lr(l0a), th0q[0], th0q[1], th0q[2], *lr(l0q), th00[0], th00[2], 2 * (lf - l00)))
    # profile over sd_a and sd_q
    pa = [];
    for sa in (0.0, 0.005, 0.01, 0.015, 0.02, 0.03, 0.04):
        pa.append((sa, mg.fit(fix_sa=sa, x0=th, multi=False)[1] - lf))
    pq = []
    for sq in (0.0, 0.02, 0.05, 0.08, 0.12, 0.16, 0.2):
        try: pq.append((sq, mg.fit(fix_sq=sq, x0=th, multi=False)[1] - lf))
        except Exception: pass
    log('%-22s profile logL - max, sd_a: %s' % ('', '  '.join('%.3f:%.2f' % p for p in pa)))
    log('%-22s profile logL - max, sd_q: %s' % ('', '  '.join('%.3f:%.2f' % p for p in pq)))
    MG[tag] = dict(free=th, lf=lf, sa0=(th0a, l0a), sq0=(th0q, l0q), both0=(th00, l00), prof_a=pa, prof_q=pq)
    return mg
for nm, fr in sets.items(): marg_block(nm, fr, nm + ' all')
# ---------------------------------------------------------------- 4. per session
log('\n# 4. per session: pooled ML (a0, q0) (hyper._ml, 200 it), frames, mines; per-frame ML moments within the session; marginal ML within the session')
for nm, fr in sets.items():
    for s in SES:
        idx = [i for i, ss in enumerate(sess[nm]) if ss == s]; sub = [fr[i] for i in idx]; n = obs[nm]['n'][idx]
        mom = moments(obs[nm]['a'][idx], obs[nm]['q'][idx], n)[0]; p20k = pooled(sub, 20000)
        log('%-8s %-9s frames %3d mines %4d: pooled a0 %.4f q0 %.4f (20000 it: %.4f %.4f); per-frame ML a mean %.4f sd %.4f, q mean %.4f sd %.4f' % (nm, s, len(sub), n.sum(), *PS[nm][s], *p20k, *mom))
for nm, fr in sets.items():
    for s in SES:
        sub = [x for x, ss in zip(fr, sess[nm]) if ss == s]; marg_block(nm, sub, '%s %s' % (nm, s))
pickle.dump(dict(P0=P0, PS=PS, MG=MG), open(OUT + '/fits.pkl', 'wb'))
open(OUT + '/result_tables.txt', 'w').write('\n'.join(L) + '\n')
