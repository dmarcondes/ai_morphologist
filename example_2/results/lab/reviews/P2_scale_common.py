"""P2_scale_common.py: frame scale R_est (target-free, from the lab's answered objects) and R_true (from boxes; comparison only)."""
import numpy as np, pickle
FULLP = 'work/r2/runs/final_r2/full.pkl'
def r_est(o):
    a = o['L'] >= 0; r = o['r'][a]
    if len(r) >= 3: return float(np.percentile(r, 75))
    if len(r) >= 1: return float(np.median(r))
    return None
def r_true(fid):
    t = np.load(f'data/{fid}/frame_target.npz', allow_pickle=True); b = t['boxes']; cl = np.array([str(c) for c in t['classes']])
    if len(b) == 0: return None
    sz = np.sqrt((b[:, 2] - b[:, 0] + 1) * (b[:, 3] - b[:, 1] + 1)); at = np.array([c.startswith('at') for c in cl])
    if at.any(): return float((np.median(sz[at]) - 4) / 2)
    return float((np.median(sz) - 4) / 2 / 0.45)
def sess_of(fid):
    n = int(fid[1:]); return 0 if n <= 75 else (1 if n <= 158 else 2)
