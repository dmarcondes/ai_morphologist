"""R5 diagnostic: the largest whitened deviation |Y| of a frame under the delivered whitening (D), A1 (saturated pixels
out of the moments) and B3 (robust covariance), the Winsorisation levels of B1 / B2, and the sd of the weakest colour
direction, per set (every 7th frame, medians over frames).  -> work/r3/tables/colour3_deviation.txt"""
import os, sys, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); import lab
C3 = lab.load_module(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'colour3.py'), 'r5c3d')
VS = lab.load_module(os.path.join(lab.ROOT, 'work', 'r3', 'tests', 'vis_sets.py'), 'r5vsd')
def nrm(Y): return np.sqrt((Y.astype(np.float64) ** 2).sum(2))
out = ['set: medians over frames FIDS[::7] (%d frames) of: max|Y| D, max|Y| A1, max|Y| B3, L_B1, L_B2, sd of weakest colour direction (grey levels), share at rails %%' % len(lab.FIDS[::7])]
for s in VS.SETS:
    R = []
    for f in lab.FIDS[::7]:
        y = VS.make(s, f)[0]; Y = C3.M.whiten(y); sat = C3.saturated(y)
        ev = np.linalg.eigvalsh(np.cov(np.asarray(y, np.float64).reshape(-1, 3)[::9].T))
        R.append([nrm(Y).max(), nrm(C3.whiten_excl(y, sat)).max(), nrm(C3.whiten_robust(y)).max(), C3.level_b1(Y), C3.level_b2(Y), np.sqrt(ev[0]), 100 * sat.mean()])
    m = np.median(np.array(R), 0); out.append('%-12s ' % s + ' '.join('%.2f' % v for v in m)); print(out[-1], flush=True)
open(os.path.join(lab.ROOT, 'work', 'r3', 'tables', 'colour3_deviation.txt'), 'w').write('\n'.join(out) + '\n')
