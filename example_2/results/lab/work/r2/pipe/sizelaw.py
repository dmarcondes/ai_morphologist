"""C6: the frame's scale and a size law in place of the four free band proportions.

scale of a frame  : k_hat = radius index (grid 2 * 1.25^k) of the upper quartile of the ring radii of the objects the
                    sensors answer in a first fit (the AT bodies are the largest objects and share one size).
size law          : g_j = P(a mine's candidate has radius index k_hat + j), j integer: a dimensionless law of the
                    mines (AT bodies at j ~ 0, AP bodies 0.25-0.7 of them), estimated across the dev frames.
second fit        : the prior probability of candidate i is lambda * g_{k_i - k_hat} / n_{k_i} (n_k = number of the
                    frame's candidates with radius index k); only lambda is free. Over-size objects get g ~ 0.
  python3 work/r2/pipe/sizelaw.py CACHE RUN1 OUT [k=v ...]   (RUN1: first-fit run whose prior is reused)
"""
import sys, os, json, pickle, numpy as np
sys.path.insert(0, 'work/r2/pipe'); import m3
J0 = 12
def kidx(r): return np.rint(np.log(np.asarray(r, float) / 2.0) / np.log(1.25)).astype(int)
def khat(res):
    A = res['L'] >= 0
    if A.sum() < 1: return None
    return int(np.rint(np.quantile(kidx(res['r'][A]).astype(float), 0.75)))
def size_table(res, lab, fids):
    c = np.zeros(2 * J0 + 1)
    for f in fids:
        kh = khat(res[f])
        if kh is None: continue
        j = np.clip(kidx(res[f]['r'][lab[f] == 2]) - kh, -J0, J0); np.add.at(c, j + J0, 1)
    return (c + 0.5) / (c.sum() + 0.5 * len(c)), c
def fit2(O, P, prior, g, res1=None, kh_fn=khat):
    res1 = res1 or m3.fit_cand(O, P, prior, None, 1, True); kh = kh_fn(res1)
    if kh is None: return dict(res1, khat=None)
    T = O['pk']; k = kidx(T[:, 2]); nk = np.bincount(k, minlength=14).astype(float)
    piw = g[np.clip(k - kh, -J0, J0) + J0] / nk[k]; piw = piw / piw.sum()
    U = res1['cand']['U']; band = T[:, 4].astype(int)
    L, par = m3.em_modes(U, band, P, prior, (False,) + (True,) * (U.shape[1] - 1), piw)
    ob, owner, founder = m3.objects_by_score(T[:, :3], L, P.get('link', -2.0), T[:, 3] if P.get('tie_v') else None)
    return dict(y=ob[:, 0], x=ob[:, 1], L=ob[:, 2], R=ob[:, 3], r=T[founder, 2], band=band[founder], U=U[founder], par=par,
                cand=dict(U=U, L=L, owner=owner, founder=founder), khat=kh)
if __name__ == '__main__':
    import run3
    cache, run1, out = sys.argv[1:4]; over = {}
    for a in sys.argv[4:]:
        k, v = a.split('=', 1); over[k] = json.loads(v)
    C = pickle.load(open('work/r2/cache/%s.pkl' % cache, 'rb')); D = pickle.load(open('work/r2/runs/%s/fit.pkl' % run1, 'rb'))
    P = dict(D['P']); P.update(over); prior = pickle.load(open(over.pop('prior', None) or 'work/r2/cache/prior_c6_A.pkl', 'rb'))
    g, c = size_table(D['res'], D['lab'], sorted(D['res']))
    print('size law (targets by radius index relative to the frame scale): ' + '  '.join('%+d: %.3f' % (j - J0, v) for j, v in enumerate(g) if c[j] > 0))
    res = {f: fit2(C['objs'][f], P, prior, g, D['res'][f]) for f in sorted(C['objs'])}
    print('frames without a scale (no answered object): %d' % sum(r['khat'] is None for r in res.values()))
    txt, pred, lab = run3.evaluate(res); print(txt)
    os.makedirs('work/r2/runs/' + out, exist_ok=True); np.savez('work/r2/runs/%s/dev.npz' % out, **pred, **{f + '_thr': np.array(0.0) for f in pred})
    pickle.dump(dict(P=P, res=res, lab=lab, g=g), open('work/r2/runs/%s/fit.pkl' % out, 'wb')); open('work/r2/runs/%s/report.txt' % out, 'w').write(txt + '\n')
