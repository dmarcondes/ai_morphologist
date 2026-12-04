"""Reviewer E3 helper: how the staging run of ladder step 10 (cfg_final5 on fin2_minefree, /tmp/revE3/minefree/ladder_minefree.pkl)
differs from the delivered operator's stored harness run (work/r2/runs/final_r3/minefree.npz), answers at threshold 0.
  python3 -B reviews/E3_minefree_check.py"""
import pickle, numpy as np
ROOT = '/lab'
A = pickle.load(open('/tmp/revE3/minefree/ladder_minefree.pkl', 'rb'))['10 R8 removed (= final)']['ans']; z = np.load(ROOT + '/work/r2/runs/final_r3/minefree.npz')
nd = 0; nsame_pos = 0; worst = 0.0; ncount = 0
for f in sorted(A):
    B = np.asarray(z[f], float).reshape(-1, 3); B = B[B[:, 2] >= 0]
    a = A[f][np.lexsort((A[f][:, 1], A[f][:, 0]))]; b = B[np.lexsort((B[:, 1], B[:, 0]))]
    if a.shape != b.shape: ncount += 1; nd += 1; continue
    if a.size == 0: continue
    d = np.abs(a - b)
    if d.max() >= 1e-4:
        nd += 1; nsame_pos += d[:, :2].max() < 1e-9; worst = max(worst, d[:, 2].max())
print('frames with different answers %d; with a different number of answers %d; same positions, scores differ %d; largest score difference %.4f' % (nd, ncount, nsame_pos, worst))
