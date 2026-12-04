"""Breast geometry from the low-resolution mask: chest side, nipple estimate, nipple distance."""
import numpy as np


def nipple(M, q):
    """M: breast mask on a grid of pitch q (mm). Chest side = the vertical image border with more breast pixels.
    Nipple estimate = centre of the mask points farthest from the chest border (within 1 mm of the maximal depth).
    Returns (y, x) in mm and the side (+1 if chest at x=0)."""
    left = M[:, :3].sum() >= M[:, -3:].sum()
    xs = np.arange(M.shape[1]); depth = xs if left else (M.shape[1]-1-xs)
    D = np.where(M, depth[None, :], -1)
    dmax = D.max(); ys, xs_ = np.nonzero(D >= dmax-max(1, int(round(1.0/q))))
    return np.array([(ys.mean()+0.5)*q, (xs_.mean()+0.5)*q]), (1 if left else -1)
