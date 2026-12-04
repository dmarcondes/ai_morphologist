"""Reviewer M, round 3: how much of the candidate level matters. Variants of infer() from the cached candidate tables.
  python3 reviews/m3_cand_run.py V0 [V1 ...]  -> /tmp/revM3/cand/<V>.pkl  {fid: dict(y, x, L, L_sensor)}
V0 delivered; V1 a, q, shares, lambda fixed at prior means (no fit); V2 a, q fixed, lambda and shares by EM;
V3 flat priors on a, q; V4 Lc = U_V + U_Th; V4b Lc = (1-a_V)U_V + (1-a_Th)U_Th; V5 k = 1; V5b k = 1.10;
V6 no level 2 (U = level-1 evidences). Nothing else changes."""
import os, sys, pickle
for k in ['OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS']: os.environ[k] = '1'
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, m3_lib as L
M = L.M; OUT = '/tmp/revM3/cand'; os.makedirs(OUT, exist_ok=True)
NAMES = ['V', 'Th']

def prior_means(P):
    a = np.array([sh / rt for sh, rt in P['prior_a']]); q = np.array([qa / (qa + qb) for qa, qb in P['prior_q']]); return a, q

def em_fixed(U, band, P, fit_lam, start_pi=0.01):
    """the model's em() with a and q fixed at their prior means (thermal q the same in all bands); fit_lam False:
    band shares equal, lambda = c * 11.5, log-odds from the em formula once; True: EM on lambda and shares only."""
    n, G = U.shape; nb = len(P['bands']); c = float(P['unit_c']); ms, mr = P['mines']
    a0, q0 = prior_means(P); a = a0.copy(); q = np.tile(q0, (nb, 1))
    nband = np.array([(band == b).sum() for b in range(nb)]); um = np.zeros((nb, G))
    for b in range(nb):
        if nband[b]: um[b] = -np.log(np.maximum((U[band == b] > 0).mean(0), 1e-6))
    E = np.maximum(U - um[band], 0.0)
    qq = q[band]; shown = np.where(U > 0, qq * a * np.exp(np.clip((1 - a) * E + um[band], -60, 60)), 0.0); tot = shown + np.maximum(1 - qq, 1e-9)
    ll = np.log(tot).sum(1)
    if not fit_lam:
        lam = c * 11.5; pi = np.clip(lam / nb / np.maximum(nband, 1), 1e-6, 0.3); pr = pi[band]
        return ll + np.log(pr / (1 - pr)), dict(lam=lam, pi=pi)
    pi = np.full(nb, start_pi); rho = np.zeros(n)
    for it in range(int(P['max_iter'])):
        pr = pi[band]; new = 1 / (1 + (1 - pr) / pr * np.exp(-np.clip(ll, -60, 60)))
        Rb = np.array([new[band == b].sum() for b in range(nb)]); R = Rb.sum()
        lam = max(R + c * (ms - 1), 1e-3) / (1 + mr); sm = P['band_smooth'] * c
        pi = np.clip(lam * (Rb + sm) / (R + nb * sm) / np.maximum(nband, 1), 1e-6, 0.3)
        d = np.abs(new - rho).max(); rho = new
        if d < P['tol'] and it > 5: break
    pr = pi[band]; J = float(np.logaddexp(np.log(1 - pr), np.log(pr) + ll).sum()) / c
    mu = lam / c; J += (ms - 1) * np.log(max(mu, 1e-9)) - mr * mu
    J += P['band_smooth'] * float(np.log(np.maximum(pi * np.maximum(nband, 1) / max(lam, 1e-9), 1e-12)).sum())
    return ll + np.log(pr / (1 - pr)), dict(lam=float(lam), pi=pi.copy(), J=J)

def evidences_l1(T, names, P):
    """level 1 only: U[:, g] = level-1 evidence of the sensor's statistic (0 stays 0)"""
    U = np.zeros((len(T), len(P['sensors'])))
    for inb, u in M._level1(T, names, P):
        for gi, sens in enumerate(P['sensors']): U[inb, gi] = u[:, [names.index(nm) for nm in sens]].max(1)
    return U

def infer(T, names, shape, P, var):
    T = M.order_table(T, names, P); band = T[:, 4].astype(int)
    U = evidences_l1(T, names, P) if var == 'V6' else M.evidences(T, names, P)[0]
    link = P['link']
    if var in ('V0', 'V3', 'V5', 'V5b', 'V6'): Lc, par = M.mixture(U, band, P)
    elif var == 'V1': Lc, par = em_fixed(U, band, P, False)
    elif var == 'V2':
        L1, p1 = em_fixed(U, band, P, True, 0.01); L2, p2 = em_fixed(U, band, P, True, 1e-3)
        Lc, par = (L2, p2) if p2['J'] > p1['J'] + 1e-6 else (L1, p1)
    elif var in ('V4', 'V4b'):
        Ld, _ = M.mixture(U, band, P); nab = int((Ld >= P['link']).sum())
        w = np.ones(2) if var == 'V4' else 1 - prior_means(P)[0]
        Lc = U @ w; s = np.sort(Lc)[::-1]
        link = float(s[nab - 1]) if nab > 0 else float(s[0]) + 1.0; par = dict(link=link, nab=nab)
    ob, decider, owner = M.objects(T[:, :3], Lc, link, T[:, 3])
    Lo, opar = M.object_posterior(ob[:, 2], P)
    y = T[decider, 0]; x = T[decider, 1]; r = T[decider, 2]
    Lf, d0, P1 = M.spacing(y, x, Lo, r, shape, P['spacing'])
    o = np.argsort(-Lf)
    return dict(y=y[o], x=x[o], L=Lf[o], L_sensor=Lo[o], par=par)

def params(var):
    if var == 'V3': return L.params(prior_a=((1.0, 0.0), (1.0, 0.0)), prior_q=((1.0, 1.0), (1.0, 1.0)))
    if var == 'V5': return L.params(tail_shape=dict(V=(1.0,) * 4, Th=(1.0,) * 4))
    if var == 'V5b': return L.params(tail_shape=dict(V=(1.10,) * 4, Th=(1.10,) * 4))
    return L.params()

if __name__ == '__main__':
    C = L.cache()
    for var in sys.argv[1:]:
        P = params(var); res = {}
        with np.errstate(all='ignore'):
            for f in L.FIDS: res[f] = infer(C[f].copy(), NAMES, (512, 640), P, var)
        bad = sum(int(~np.isfinite(r['L']).all()) for r in res.values())
        pickle.dump(res, open('%s/%s.pkl' % (OUT, var), 'wb')); print(var, 'done; frames with non-finite L:', bad, flush=True)
