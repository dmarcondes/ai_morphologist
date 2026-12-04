"""misc checks: e_ring1 vs e_sp in frames without anchor growth; lane count by 1-D k-means + BIC on PCA perp coord"""
import sys; sys.path.insert(0, '/lab/reviews')
from P2_pattern_lib import *
import pickle, glob
R = pickle.load(open('/tmp/p2/pattern/part2.pkl', 'rb')); F, Lb = load_lab()
d_ng, d_g, nf = [], [], [0, 0]
for f, r in R.items():
    if r is None: continue
    grew = np.any((F[f]['L'] >= 0) != (F[f]['L_sensor'] >= 0))
    d = np.abs(r['e_sp'] - r['e_ring1']); (d_g if grew else d_ng).append(d); nf[int(grew)] += 1
for name, d in (('no growth', d_ng), ('growth', d_g)):
    d = np.concatenate(d); print(f'{name}: frames {nf[name=="growth"]}, objects {len(d)}, max|e_sp-e_ring1| {d.max():.2e}, share<1e-4 {np.mean(d<1e-4):.4f}')
def kmeans1(q, k):
    c = np.quantile(q, (np.arange(k) + 0.5) / k)
    for _ in range(100):
        lab = np.argmin(np.abs(q[:, None] - c[None]), 1)
        c2 = np.array([q[lab == i].mean() if np.any(lab == i) else c[i] for i in range(k)])
        if np.allclose(c, c2): break
        c = c2
    rss = ((q - c[lab]) ** 2).sum(); return rss, np.sort(c)
out = {}
for p in sorted(glob.glob(ROOT + '/data/f*/frame_target.npz')):
    fid = os.path.basename(os.path.dirname(p)); b, c = load_target(fid)
    if len(b) < 8: continue
    C = np.column_stack([(b[:, 0] + b[:, 2]) / 2, (b[:, 1] + b[:, 3]) / 2])
    d = np.sqrt(((C[:, None] - C[None]) ** 2).sum(-1)); np.fill_diagonal(d, np.inf); d0 = np.median(d.min(1))
    mu = C.mean(0); w, U = np.linalg.eigh(np.cov((C - mu).T)); q = (C - mu) @ U[:, 0] / d0; n = len(q)
    best = None
    for k in (1, 2, 3, 4):
        rss, cen = kmeans1(q, k); bic = n * np.log(max(rss, 1e-9) / n) + 2 * k * np.log(n)  # k means + shared var, 2 per extra lane (mean+weight)
        if best is None or bic < best[0]: best = (bic, k, cen)
    out.setdefault(session(fid), []).append((best[1], np.diff(best[2]), np.sqrt(kmeans1(q, best[1])[0] / n)))
for s, v in out.items():
    ks = [x[0] for x in v]; gaps = np.concatenate([x[1] for x in v if len(x[1])]) if any(len(x[1]) for x in v) else np.array([])
    print(f'{s}: frames {len(v)}; lanes chosen (k=1..4): {np.bincount(ks, minlength=5)[1:].tolist()}; lane spacing (d0) quantiles 10/50/90 {np.round(np.percentile(gaps,[10,50,90]),2) if len(gaps) else "-"}; within-lane sd (d0) median {np.median([x[2] for x in v]):.2f}')
