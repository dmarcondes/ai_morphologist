"""C6, upper bound: the size law with the frame's scale read from the AT boxes (not available to an operator):
k_true = radius index of (median sqrt(h w) of the frame's AT boxes - 4 px) / 2. If this gives no gain, no estimate of
the scale will. python3 work/r2/pipe/sizelaw_oracle.py CACHE RUN1 OUT"""
import sys, os, pickle, numpy as np
sys.path.insert(0, 'work/r2/pipe'); import m3, run3, sizelaw as sl
cache, run1, out = sys.argv[1:4]
C = pickle.load(open('work/r2/cache/%s.pkl' % cache, 'rb')); D = pickle.load(open('work/r2/runs/%s/fit.pkl' % run1, 'rb')); P = dict(D['P'])
prior = pickle.load(open('work/r2/cache/prior_c6_A.pkl', 'rb'))
def ktrue(f):
    t = np.load('data/%s/frame_target.npz' % f, allow_pickle=True); b = t['boxes'].astype(float); c = np.array([str(x) for x in t['classes']])
    at = np.array(['AT' in x.upper() or x.lower().startswith('at') for x in c])
    if not at.any(): return None
    s = np.median(np.sqrt((b[at, 2] - b[at, 0]) * (b[at, 3] - b[at, 1]))); return int(sl.kidx(max((s - 4) / 2, 2.0)))
KT = {f: ktrue(f) for f in D['res']}; print('frames with AT boxes:', sum(v is not None for v in KT.values()))
agree = [abs(KT[f] - sl.khat(D['res'][f])) for f in KT if KT[f] is not None and sl.khat(D['res'][f]) is not None]
print('|k_hat - k_true|: 0 in %.2f, <=1 in %.2f of frames' % (np.mean(np.array(agree) == 0), np.mean(np.array(agree) <= 1)))
c = np.zeros(2 * sl.J0 + 1)
for f in D['res']:
    if KT[f] is None: continue
    j = np.clip(sl.kidx(D['res'][f]['r'][D['lab'][f] == 2]) - KT[f], -sl.J0, sl.J0); np.add.at(c, j + sl.J0, 1)
g = (c + 0.5) / (c.sum() + 0.5 * len(c))
print('size law with the true scale: ' + '  '.join('%+d: %.3f' % (j - sl.J0, v) for j, v in enumerate(g) if c[j] > 0))
res = {f: sl.fit2(C['objs'][f], P, prior, g, D['res'][f], kh_fn=(lambda r, f=f: KT[f])) for f in sorted(C['objs'])}
txt, pred, lab = run3.evaluate(res); print('\n'.join(txt.split('\n')[:4]))
os.makedirs('work/r2/runs/' + out, exist_ok=True); pickle.dump(dict(P=P, res=res, lab=lab, g=g), open('work/r2/runs/%s/fit.pkl' % out, 'wb'))
