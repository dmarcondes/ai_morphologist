"""Reviewer M, round 3: the object mixture (operators/final/model.py object_posterior) -- passes, starts, strata, null.
  python3 reviews/m3_obj.py prep     -> /tmp/revM3/obj/prep.pkl  (steps 3-5 per frame: objects, M, owner counts, labels)
  python3 reviews/m3_obj.py passes   -> /tmp/revM3/obj/passes.pkl
  python3 reviews/m3_obj.py starts   -> /tmp/revM3/obj/starts.pkl
Analysis/tables: reviews/m3_obj_tables.py. The lab's model is imported, never edited."""
import os, sys, pickle
for k in ['OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS']: os.environ[k] = '1'
import numpy as np
ROOT = '/lab'; sys.path.insert(0, ROOT + '/reviews')
import m3_lib as L3
M = L3.M; P = M.PARAMS
OUT = '/tmp/revM3/obj'; os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, ROOT + '/work/r3'); import labels

def sig(L): return 1 / (1 + np.exp(-np.clip(L, -50, 50)))

def prep_frame(f):
    T = M.order_table(L3.cache()[f].copy(), ['V', 'Th'], P); band = T[:, 4].astype(int)
    U, _ = M.evidences(T, ['V', 'Th'], P); Lc, par = M.mixture(U, band, P)
    ob, dec, owner = M.objects(T[:, :3], Lc, P['link'], T[:, 3])
    y = T[dec, 0]; x = T[dec, 1]; r = T[dec, 2]; nown = np.bincount(owner, minlength=len(ob))
    B, cl = L3.targets(f); code, _, _ = labels.point_labels(f, y, x, B, 'r3')
    return f, dict(Mstat=ob[:, 2].copy(), y=y, x=x, r=r, nown=nown, fband=T[dec, 4].astype(int), fstat=T[dec, 3].astype(int), code=code)

# ---- the object fit with a free start, and its objective J
def fit(z, m, start=(0.3, 0.8, 10.0)):
    sh, rt = P['obj_prior_a']; qa, qb = P['obj_prior_q']; ms, mr = P['mines']
    a, q, pm = start; pi = pm / max(m, 1); rho = np.zeros(m); mu = pm
    for it in range(200):
        shown = q * a * np.exp(np.clip((1 - a) * z, -60, 60)); tot = shown + (1 - q)
        new = 1 / (1 + (1 - pi) / pi / np.maximum(tot, 1e-300)); w = new * shown / tot
        a = min(max((w.sum() + sh - 1) / max((w * z).sum() + rt, 1e-9), 1e-3), 1.0)
        q = min(max((w.sum() + qa - 1) / (new.sum() + qa + qb - 2), 0.02), 0.999)
        mu = max(new.sum() + ms - 1, 1e-3) / (1 + mr); pi = float(np.clip(mu / max(m, 1), 1e-6, 0.5))
        d = np.abs(new - rho).max(); rho = new
        if d < P['tol'] and it > 5: break
    shown = q * a * np.exp(np.clip((1 - a) * z, -60, 60))
    Lo = np.log(shown + (1 - q)) + np.log(pi / (1 - pi))
    return Lo, dict(a=a, q=q, mu=float(mu), pi=pi, iters=it + 1, J=Jobj(z, a, q, pi * m, m))

def Jobj(z, a, q, mu, m):
    sh, rt = P['obj_prior_a']; qa, qb = P['obj_prior_q']; ms, mr = P['mines']; pi = mu / m
    LR = (1 - q) + q * a * np.exp(np.clip((1 - a) * z, -60, 60))
    return float(np.log(1 - pi + pi * LR).sum() + (sh - 1) * np.log(a) - rt * a + (qa - 1) * np.log(q) + (qb - 1) * np.log(1 - q)
                 + (ms - 1) * np.log(max(mu, 1e-12)) - mr * mu)

def zlaw(Mst, L=None):
    if L is None: return M.apply_law(M.fit_law(Mst, P), Mst)
    return M.apply_law(M.fit_law_w(Mst, 1 - sig(L), P), Mst)

def final(d, Lo):
    Lf, d0, P1 = M.spacing(d['y'], d['x'], Lo, d['r'], (512, 640), P['spacing']); return Lf

def passes_frame(args):
    f, d = args; Mst = d['Mstat']; m = len(Mst); PS = [0, 1, 2, 3, 4, 6, 8, 12]
    if m < 5:
        Lo = np.full(m, -20.0); Lf = final(d, Lo); return f, dict(Lo={p: Lo for p in range(13)}, Lf={p: Lf for p in PS}, z={p: np.zeros(m) for p in range(13)}, par={})
    Lo = {}; z = {}; par = {}
    z[0] = zlaw(Mst); Lo[0], par[0] = fit(z[0], m)
    for p in range(1, 13):
        z[p] = zlaw(Mst, Lo[p - 1]); Lo[p], par[p] = fit(z[p], m)
    return f, dict(Lo=Lo, z=z, par=par, Lf={p: final(d, Lo[p]) for p in PS})

STARTS = [(a, q, pm) for a in (0.05, 0.1, 0.3, 0.6) for q in (0.5, 0.8, 0.95) for pm in (1, 3, 10, 30)]
def distinct(ends):
    """ends: list of (Lo, par); returns groups of indices with all |dL| <= 0.05 to the group's first"""
    reps = []
    for i, (Lo, pr) in enumerate(ends):
        for g in reps:
            if np.abs(ends[g[0]][0] - Lo).max() <= 0.05: g.append(i); break
        else: reps.append([i])
    return reps

def starts_frame(args):
    f, d = args; Mst = d['Mstat']; m = len(Mst)
    if m < 5: return f, None
    z0 = zlaw(Mst); E0 = [fit(z0, m, s) for s in STARTS]; g0 = distinct(E0)
    Ld0, _ = fit(z0, m); z1 = zlaw(Mst, Ld0); E1 = [fit(z1, m, s) for s in STARTS]; g1 = distinct(E1)   # pass 1 on the delivered first fit
    b0 = int(np.argmax([e[1]['J'] for e in E0])); zb = zlaw(Mst, E0[b0][0]); Eb = [fit(zb, m, s) for s in STARTS]; bb = int(np.argmax([e[1]['J'] for e in Eb]))
    Lbest_firstonly = fit(zb, m)[0]                        # best first fit, second fit from the delivered start
    def summ(E, g): return [dict(members=gg, J=E[gg[0]][1]['J'], nans=int((E[gg[0]][0] >= 0).sum()), par={k: E[gg[0]][1][k] for k in ('a', 'q', 'mu')}) for gg in g]
    di = STARTS.index((0.3, 0.8, 10))
    return f, dict(first=summ(E0, g0), second=summ(E1, g1), deliv=di,
                   Lf_best=final(d, Eb[bb][0]), Lo_best=Eb[bb][0], Lf_best1=final(d, Lbest_firstonly), Lo_best1=Lbest_firstonly)

if __name__ == '__main__':
    import multiprocessing as mp
    if sys.argv[1] == 'prep':
        with mp.get_context('fork').Pool(3) as p: R = dict(p.map(prep_frame, L3.FIDS, chunksize=4))
        pickle.dump(R, open(OUT + '/prep.pkl', 'wb')); print('prep', len(R))
    else:
        R = pickle.load(open(OUT + '/prep.pkl', 'rb')); fn = dict(passes=passes_frame, starts=starts_frame)[sys.argv[1]]
        L3.cache()
        with mp.get_context('fork').Pool(3) as p: S = dict(p.map(fn, [(f, R[f]) for f in L3.FIDS], chunksize=2))
        pickle.dump(S, open(OUT + '/%s.pkl' % sys.argv[1], 'wb')); print(sys.argv[1], len(S))
