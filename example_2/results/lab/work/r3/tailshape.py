"""R2: the shape of the tail of each list of peaks, per statistic and band (label-free).
Model: the excesses over the tail level t, raised to the power k, are exponential (a Weibull law of the excess);
the m - r largest are censored (type II). Profile log-likelihood of one list:
  l(k) = r ln k - r ln(S_k / r) + (k - 1) sum_{i<=r} ln e_i - r,   S_k = sum_{i<=r} e_i^k + (m - r) e_r^k.
k per statistic and band = maximiser of the sum over the frames' lists (pooled; and with one session left out).
Test of exponentiality of a list: 2 (max_k l - l(1)) against chi2(1) at 5%; the same test of k = pooled value.
  python3 work/r3/tailshape.py CACHE -> work/r3/tables/tailshape_CACHE.txt, work/r3/cache/tailshape_CACHE.pkl"""
import sys, os, pickle, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import lab
cache = sys.argv[1]; C = lab.load_cache(cache); P = lab.params(); names = C['names']; K = len(names); nb = len(P['bands'])
grid = np.arange(0.5, 2.51, 0.01); out = []
def pr(s): print(s); out.append(s)
def prof(x):
    n = len(x)
    if n < 5: return None
    xs = np.sort(x)[::-1]; it = int(np.ceil(max(P['tail_min'], P['tail_frac'] * n))) - 1; it = min(max(it, 1), n - 1); t = xs[it]
    e = (xs[:it] - t)[::-1]; r = int(np.ceil(P['tail_keep'] * it)); e = e[:r]; cen = it - r
    if (e <= 0).sum() > 0.2 * r or e[-1] <= 0: return None
    e0 = e[e > 0]; r0 = len(e0); le = np.log(e0).sum()
    Sk = (e0[None, :] ** grid[:, None]).sum(1) + cen * e0[-1] ** grid
    return r0 * np.log(grid) - r0 * np.log(Sk / r0) + (grid - 1) * le - r0
L = {}                                   # (k, b) -> array frames x grid
for k in range(K):
    for b in range(nb):
        rows = []; fr = []
        for f in lab.FIDS:
            T = C['T'][f]; x = T[(T[:, 3] == k) & (T[:, 4] == b), 5 + k]; p = prof(x)
            if p is not None: rows.append(p); fr.append(f)
        L[(k, b)] = (np.array(rows), fr)
i1 = int(np.argmin(np.abs(grid - 1.0))); shape = np.ones((K, nb)); loso = np.ones((3, K, nb))
pr('statistic band | lists | pooled k | k with morning / noon / afternoon left out | k of single sessions | lists rejecting k = 1 at 5% | rejecting k = pooled | median k of single lists')
for k in range(K):
    for b in range(nb):
        A, fr = L[(k, b)]
        if len(A) == 0: continue
        ses = np.array([lab.SE.index(lab.session(f)) for f in fr]); kp = grid[np.argmax(A.sum(0))]; shape[k, b] = kp
        ko = [grid[np.argmax(A[ses != s].sum(0))] for s in range(3)]; ks = [grid[np.argmax(A[ses == s].sum(0))] if (ses == s).any() else np.nan for s in range(3)]
        for s in range(3): loso[s, k, b] = ko[s]
        mx = A.max(1); ip = int(np.argmax(A.sum(0)))
        pr('%-4s %d | %d | %.2f | %.2f / %.2f / %.2f | %.2f / %.2f / %.2f | %.2f | %.2f | %.2f' % (names[k], b, len(A), kp, *ko, *ks, (2 * (mx - A[:, i1]) > 3.84).mean(), (2 * (mx - A[:, ip]) > 3.84).mean(), np.median(grid[np.argmax(A, 1)])))
pickle.dump(dict(shape=shape, loso=loso, names=names), open(os.path.join(lab.ROOT, 'work', 'r3', 'cache', 'tailshape_%s.pkl' % cache), 'wb'))
open(os.path.join(lab.ROOT, 'work', 'r3', 'tables', 'tailshape_%s.txt' % cache), 'w').write('\n'.join(out) + '\n')

# ---- the same with the mines taken out by the labels and nothing censored (uses the targets and the layouts: kind E)
import labels
def prof_lab(x):
    n = len(x)
    if n < 30: return None
    xs = np.sort(x)[::-1]; it = int(np.ceil(max(P['tail_min'], P['tail_frac'] * n))) - 1; it = min(max(it, 1), n - 1); t = xs[it]
    e = (xs[:it] - t); e0 = e[e > 0]; r0 = len(e0)
    if r0 < 10: return None
    return r0 * np.log(grid) - r0 * np.log((e0[None, :] ** grid[:, None]).sum(1) / r0) + (grid - 1) * np.log(e0).sum() - r0
Tg = lab.targets(); shl = np.ones((K, nb)); lol = np.ones((3, K, nb)); out2 = []
for k in range(K):
    for b in range(nb):
        rows = []; ses = []
        for f in lab.FIDS:
            if not labels.layout('r3').registered(f): continue
            T = C['T'][f]; sel = (T[:, 3] == k) & (T[:, 4] == b); lb, _, _ = labels.point_labels(f, T[sel, 0], T[sel, 1], Tg[f][0], 'r3'); p = prof_lab(T[sel, 5 + k][lb == 0])
            if p is not None: rows.append(p); ses.append(lab.SE.index(lab.session(f)))
        A = np.array(rows); ses = np.array(ses); shl[k, b] = grid[np.argmax(A.sum(0))]
        for s_ in range(3): lol[s_, k, b] = grid[np.argmax(A[ses != s_].sum(0))]
        out2.append('%-4s %d | %d | %.2f | %.2f / %.2f / %.2f' % (names[k], b, len(A), shl[k, b], lol[0, k, b], lol[1, k, b], lol[2, k, b]))
print('non-mine peaks only, nothing censored: statistic band | lists | pooled k | k with morning / noon / afternoon left out'); print('\n'.join(out2))
D = pickle.load(open(os.path.join(lab.ROOT, 'work', 'r3', 'cache', 'tailshape_%s.pkl' % cache), 'rb')); D.update(shape_lab=shl, loso_lab=lol)
pickle.dump(D, open(os.path.join(lab.ROOT, 'work', 'r3', 'cache', 'tailshape_%s.pkl' % cache), 'wb'))
open(os.path.join(lab.ROOT, 'work', 'r3', 'tables', 'tailshape_%s.txt' % cache), 'a').write('non-mine peaks only, nothing censored: statistic band | lists | pooled k | k with morning / noon / afternoon left out\n' + '\n'.join(out2) + '\n')
