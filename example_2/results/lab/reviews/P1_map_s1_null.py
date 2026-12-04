"""Stage 1d: null / positive controls for session-to-session map registration (tol 0.35 AT, scale 0.67..1.5).
null: map A vs a random uniform point set with B's extent and count; positive: map B vs itself, randomly rotated,
0.15 AT noise, 30% sites dropped."""
import pickle, numpy as np
from P1_map_lib import ransac_sim, SESS
M = pickle.load(open('/tmp/revP/map/maps.pkl', 'rb')); S = pickle.load(open('/tmp/revP/map/stats.pkl', 'rb'))['site_rows']
rng = np.random.default_rng(0)
def sites(s):
    return np.array([x['x'] + 1j * x['y'] for x in S if x['sess'] == s and x['n_frames'] >= 2])
for a, b in [('morning', 'noon'), ('morning', 'afternoon'), ('noon', 'afternoon')]:
    A, B = sites(a), sites(b)
    real = ransac_sim(A, B, 0.35, 1 / 1.5, 1.5, min_pair=0.5)
    nul = []; pos = []
    for t in range(20):
        Rr = (rng.uniform(B.real.min(), B.real.max(), len(B)) + 1j * rng.uniform(B.imag.min(), B.imag.max(), len(B)))
        nul.append(ransac_sim(A, Rr, 0.35, 1 / 1.5, 1.5, min_pair=0.5)['n'])
        keep = rng.random(len(B)) > 0.3
        Bp = (B[keep] + 0.15 * (rng.normal(size=keep.sum()) + 1j * rng.normal(size=keep.sum()))) * np.exp(1j * rng.uniform(0, 6.28)) + 3
        pos.append(ransac_sim(B, Bp, 0.35, 1 / 1.5, 1.5, min_pair=0.5)['n'] / keep.sum())
    print(f'{a}->{b}: real inliers {real["n"]}/{min(len(A),len(B))} (second {real["second"]}); null (random sets) inliers median {np.median(nul)} range {min(nul)}-{max(nul)}; '
          f'positive control recovers {np.mean(pos):.2f} of kept sites')
