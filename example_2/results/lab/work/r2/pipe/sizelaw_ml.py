"""C6, second estimator of the frame's scale: maximum likelihood under the size law itself. For every radius index k
the mixture is fitted with the prior of candidate i equal to lambda * g_{k_i - k} / n_{k_i}; the scale is the k with
the largest log-likelihood of the frame's candidates. g is the law of a mine's candidate radius relative to the AT
body size of its frame (from the AT boxes of the dev frames).
  python3 work/r2/pipe/sizelaw_ml.py CACHE RUN1 OUT [held-out-session]"""
import sys, os, pickle, numpy as np
sys.path.insert(0, 'work/r2/pipe'); import m3, run3, sizelaw as sl
def ktrue(f):
    t = np.load('data/%s/frame_target.npz' % f, allow_pickle=True); b = t['boxes'].astype(float); at = np.array([str(x).startswith('at') for x in t['classes']])
    if not at.any(): return None
    return int(sl.kidx(max((np.median(np.sqrt((b[at, 2] - b[at, 0]) * (b[at, 3] - b[at, 1]))) - 4) / 2, 2.0)))
def g_true(res, lab, fids):
    c = np.zeros(2 * sl.J0 + 1)
    for f in fids:
        kt = ktrue(f)
        if kt is None: continue
        j = np.clip(sl.kidx(res[f]['r'][lab[f] == 2]) - kt, -sl.J0, sl.J0); np.add.at(c, j + sl.J0, 1)
    return (c + 0.5) / (c.sum() + 0.5 * len(c))
def fit_ml(O, P, prior, g, res1, ks=range(2, 13)):
    T = O['pk']; k = sl.kidx(T[:, 2]); nk = np.bincount(k, minlength=14).astype(float); U = res1['cand']['U']; band = T[:, 4].astype(int)
    best = None; prof = []
    for kh in ks:
        piw = g[np.clip(k - kh, -sl.J0, sl.J0) + sl.J0] / nk[k]; piw = piw / piw.sum()
        L, par = m3.em_modes(U, band, P, prior, (False,) + (True,) * (U.shape[1] - 1), piw)
        pr = np.clip(par['lam'] * piw, 1e-6, 0.3); ll = L - np.log(pr / (1 - pr)); ell = float(np.logaddexp(np.log(1 - pr), np.log(pr) + ll).sum())
        prof.append(ell)
        if best is None or ell > best[0]: best = (ell, kh, L, par)
    ell, kh, L, par = best
    ob, owner, founder = m3.objects_by_score(T[:, :3], L, P.get('link', -2.0), T[:, 3] if P.get('tie_v') else None)
    return dict(y=ob[:, 0], x=ob[:, 1], L=ob[:, 2], R=ob[:, 3], r=T[founder, 2], band=band[founder], U=U[founder], par=par,
                cand=dict(U=U, L=L, owner=owner, founder=founder), khat=kh, profile=np.array(prof))
if __name__ == '__main__':
    cache, run1, out = sys.argv[1:4]
    C = pickle.load(open('work/r2/cache/%s.pkl' % cache, 'rb')); D = pickle.load(open('work/r2/runs/%s/fit.pkl' % run1, 'rb')); P = dict(D['P'])
    prior = pickle.load(open('work/r2/cache/prior_c6_A.pkl', 'rb')); fids = sorted(C['objs'])
    g = g_true(D['res'], D['lab'], fids)
    import multiprocessing as mp
    def _job(f): return f, fit_ml(C['objs'][f], P, prior, g, D['res'][f])
    globals()['_job'] = _job
    with mp.get_context('fork').Pool(4) as p: res = dict(p.map(_job, fids, chunksize=4))
    d = np.array([res[f]['khat'] - ktrue(f) for f in fids if ktrue(f) is not None])
    print('k_ml - k_true: ' + '  '.join('%+d: %.2f' % (v, (d == v).mean()) for v in range(-4, 5)) + '   |d|<=1: %.2f' % (np.abs(d) <= 1).mean())
    for s in ('morning', 'noon', 'afternoon'):
        ds = np.array([res[f]['khat'] - ktrue(f) for f in fids if ktrue(f) is not None and run3.session(f) == s]); print('   %s: exact %.2f, within one step %.2f' % (s, (ds == 0).mean(), (np.abs(ds) <= 1).mean()))
    txt, pred, lab = run3.evaluate(res); print(txt)
    os.makedirs('work/r2/runs/' + out, exist_ok=True); np.savez('work/r2/runs/%s/dev.npz' % out, **pred, **{f + '_thr': np.array(0.0) for f in pred})
    pickle.dump(dict(P=P, res=res, lab=lab, g=g), open('work/r2/runs/%s/fit.pkl' % out, 'wb')); open('work/r2/runs/%s/report.txt' % out, 'w').write(txt + '\n')
