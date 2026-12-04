"""E1 repro: margin diagnostics on organiser outputs (distance of answer points to boxes, score near threshold)."""
import numpy as np, importlib.util
LAB = '/lab'
spec = importlib.util.spec_from_file_location('e1c', f'{LAB}/reviews/E1_repro_compare.py')
src = open(f'{LAB}/reviews/E1_repro_compare.py').read().split("spec = importlib")[0]; ns = {}; exec(src, ns)
dist_box = ns['dist_box']
inside = edge = corner = multi = 0; dmin_fa = []; near_thr = []; scores_ans = []
for n in range(1, 218):
    i = f'f{n:04d}'
    o = np.load(f'{LAB}/organiser_runs/round_1/outputs/{i}.npz'); M = o['mines']; thr = float(o['threshold'])
    b = np.load(f'{LAB}/data/{i}/frame_target.npz', allow_pickle=True)['boxes'].astype(float).reshape(-1, 4)
    A = M[M[:, 2] >= thr]; scores_ans += list(A[:, 2]); near_thr += list(M[np.abs(M[:, 2] - thr) < 0.5, 2])
    for y, x, s in A:
        if len(b) == 0: dmin_fa.append(np.inf); continue
        d = dist_box(y, x, b); k = (d <= 2).sum()
        multi += k > 1
        dsq = np.maximum(np.maximum(b[:, 0] - y, y - b[:, 2]), np.maximum(b[:, 1] - x, x - b[:, 3]))  # Chebyshev
        if d.min() == 0: inside += 1
        elif d.min() <= 2: edge += 1
        elif dsq.min() <= 2: corner += 1   # within square tol but not Euclidean
        else: dmin_fa.append(d.min())
dmin_fa = np.array(dmin_fa); near_thr = np.array(near_thr)
print(f'answer points: {len(scores_ans)}; inside box {inside}; 0<d<=2 {edge}; square-only zone {corner}; outside {len(dmin_fa)}')
print('answer points that could match >1 box:', multi)
print('unmatched-candidate distances to nearest box: <=3:', (dmin_fa <= 3).sum(), '<=5:', (dmin_fa <= 5).sum(), 'no box in frame:', np.isinf(dmin_fa).sum())
print('rows with |score-thr|<0.5: above', (near_thr >= 0).sum(), 'below', (near_thr < 0).sum(), '; |score|<0.01:', (np.abs(near_thr) < 0.01).sum(), 'min answer score', min(scores_ans))
