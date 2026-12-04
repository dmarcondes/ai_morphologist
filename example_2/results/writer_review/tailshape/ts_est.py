"""Labelled tail-shape estimator of lab/work/r3/tailshape.py (lines 44-63, prof_lab), applied to
(a) a lab cache (C['T'][fid]) or (b) a directory of per-frame pickles (d['T']).
usage: python3 -B ts_est.py cache:fin2 | dir:<run dir>   [B=200]
Writes only to writer_review/tailshape/out/."""
import sys, os, pickle, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, 'code'))
import lab, labels
TAIL_MIN, TAIL_FRAC, NB = 40, 0.30, 4          # = PARAMS of lab final, repro model and writer operator
grid = np.arange(0.5, 2.51, 0.01)
USED = dict(V=(1.01, 1.03, 1.04, 1.10), Th=(1.11, 1.08, 1.02, 1.09))   # writer PARAMS['tail_shape']
LAB = dict(V=(1.01, 1.03, 1.04, 1.10), Th=(1.11, 1.07, 1.02, 1.08))
def prof_lab(x):                               # verbatim logic of tailshape.py:46-52
    n = len(x)
    if n < 30: return None
    xs = np.sort(x)[::-1]; it = int(np.ceil(max(TAIL_MIN, TAIL_FRAC * n))) - 1; it = min(max(it, 1), n - 1); t = xs[it]
    e = (xs[:it] - t); e0 = e[e > 0]; r0 = len(e0)
    if r0 < 10: return None
    return r0 * np.log(grid) - r0 * np.log((e0[None, :] ** grid[:, None]).sum(1) / r0) + (grid - 1) * np.log(e0).sum() - r0
src = sys.argv[1]; B = int(sys.argv[2]) if len(sys.argv) > 2 else 200
if src.startswith('cache:'):
    C = lab.load_cache(src[6:]); getT = lambda f: C['T'][f]; names = C['names']
else:
    d = src[4:]; names = None
    def getT(f):
        global names
        D = pickle.load(open(os.path.join(d, f + '.pkl'), 'rb')); names = names or D['names']; return D['T']
Tg = lab.targets(); reg = [f for f in lab.FIDS if labels.layout('r3').registered(f)]
L = {(k, b): {} for k in range(2) for b in range(NB)}
for f in reg:
    T = getT(f)
    for k in range(2):
        for b in range(NB):
            sel = (T[:, 3] == k) & (T[:, 4] == b); lb, _, _ = labels.point_labels(f, T[sel, 0], T[sel, 1], Tg[f][0], 'r3')
            p = prof_lab(T[sel, 5 + k][lb == 0])
            if p is not None: L[(k, b)][f] = p
assert names == ['V', 'Th'], names
rng = np.random.default_rng(20261129); bo = [rng.integers(0, len(reg), len(reg)) for _ in range(B)]
res = {}; lines = ['source %s | registered frames %d | bootstrap over frames B=%d' % (src, len(reg), B),
                   'stat band | lists | k (argmax) | used k | l(argmax)-l(used) | lab-base k | boot sd | boot 2.5-97.5%']
for k in range(2):
    for b in range(NB):
        A = L[(k, b)]; S = np.array([A[f] for f in reg if f in A]).sum(0); ia = int(np.argmax(S)); ka = grid[ia]
        iu = int(np.argmin(np.abs(grid - USED[names[k]][b])))
        Z = np.array([A[f] if f in A else np.zeros_like(grid) for f in reg]); kb = np.array([grid[np.argmax(Z[i].sum(0))] for i in bo])
        res[(names[k], b)] = dict(k=ka, dl=S[ia] - S[iu], n=len(A), sd=kb.std(ddof=1), q=np.percentile(kb, [2.5, 97.5]), prof=S)
        lines.append('%-3s %d | %d | %.2f | %.2f | %.3f | %.2f | %.4f | %.2f-%.2f' % (names[k], b, len(A), ka, USED[names[k]][b], S[ia] - S[iu], LAB[names[k]][b], res[(names[k], b)]['sd'], *res[(names[k], b)]['q']))
print('\n'.join(lines)); tag = src.replace(':', '_').replace('/', '_')[-40:]
os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
open(os.path.join(HERE, 'out', 'ts_%s.txt' % tag), 'w').write('\n'.join(lines) + '\n')
pickle.dump(dict(res=res, grid=grid, reg=reg), open(os.path.join(HERE, 'out', 'ts_%s.pkl' % tag), 'wb'))
