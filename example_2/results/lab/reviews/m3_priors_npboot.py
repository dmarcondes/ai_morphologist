"""Reviewer M round 3: sampling noise of the per-frame ML without assuming the exponential law: resample each frame's
mines with replacement (B=500), re-run the lab's per-frame _ml; noise variance = n-weighted mean of the within-frame
bootstrap variances; between-frame variance estimate = observed weighted variance - noise variance.
Output /tmp/revM3/priors/npboot_tables.txt
  OMP_NUM_THREADS=1 python3 reviews/m3_priors_npboot.py"""
import os, sys, pickle, numpy as np
os.environ['OMP_NUM_THREADS'] = '1'
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.join(ROOT, 'work', 'r3')); import hyper
OUT = '/tmp/revM3/priors'; D = pickle.load(open(OUT + '/data.pkl', 'rb')); L = []
def log(s=''): print(s, flush=True); L.append(s)
SES = ['morning', 'noon', 'afternoon']
sets = {}
for g, nm in ((0, 'visible'), (1, 'thermal')): sets[nm] = [(d['U'][:, g], d['UM'][:, g]) for d in D['cand']]
sets['object'] = [(d['z'], np.zeros(len(d['z']))) for d in D['obj']]
sess = {'visible': [d['s'] for d in D['cand']], 'thermal': [d['s'] for d in D['cand']], 'object': [d['s'] for d in D['obj']]}
def ml_batch(U, UM, iters=200):
    """hyper._ml on every row of (B, n) arrays"""
    B = len(U); a = np.full(B, 0.2); q = np.full(B, 0.8); e = np.maximum(U - UM, 0); n = U.shape[1]
    for _ in range(iters):
        sh = np.where(U > 0, q[:, None] * a[:, None] * np.exp(np.clip((1 - a[:, None]) * e + UM, -60, 60)), 0.0); tau = sh / (sh + 1 - q[:, None])
        a = np.minimum(np.maximum(tau.sum(1) / np.maximum((tau * e).sum(1), 1e-9), 1e-3), 1.0); q = np.minimum(np.maximum(tau.sum(1) / n, 0.02), 0.999)
    return a, q
rng = np.random.default_rng(20261129); B = 500
log('# 2c. nonparametric within-frame bootstrap of the per-frame ML (mines resampled with replacement, B=500)')
log('columns: observed weighted sd | noise sd = sqrt(weighted mean within-frame bootstrap variance) | between sd = sqrt(max(obs var - noise var, 0))')
for nm, fr in sets.items():
    a_obs = np.array([hyper._ml(u, um)[0] for u, um in fr]); q_obs = np.array([hyper._ml(u, um)[1] for u, um in fr]); n = np.array([len(u) for u, _ in fr], float)
    va = np.zeros(len(fr)); vq = np.zeros(len(fr))
    for i, (u, um) in enumerate(fr):
        j = rng.integers(0, len(u), (B, len(u))); a, q = ml_batch(u[j], um[j]); va[i] = a.var(); vq[i] = q.var()
    s = np.array(sess[nm])
    for tag in ['all'] + SES:
        m = np.ones(len(fr), bool) if tag == 'all' else s == tag; w = n[m]
        out = []
        for x, v in ((a_obs[m], va[m]), (q_obs[m], vq[m])):
            mu = np.average(x, weights=w); ov = np.average((x - mu) ** 2, weights=w); nv = np.average(v, weights=w); out += [mu, np.sqrt(ov), np.sqrt(nv), np.sqrt(max(ov - nv, 0))]
        log('%-8s %-9s frames %3d | a: mean %.4f obs sd %.4f noise sd %.4f between sd %.4f | q: mean %.4f obs sd %.4f noise sd %.4f between sd %.4f' % ((nm, tag, m.sum()) + tuple(out)))
open(OUT + '/npboot_tables.txt', 'w').write('\n'.join(L) + '\n')
