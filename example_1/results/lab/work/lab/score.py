"""A-contrario score of grains: per image, per cell (octave, L) an exponential tail of T_L estimated from the image itself.
NFA_cell(v) = N exp(-(v-t0)/b): N = number of grains of the cell with T_L >= t0, b = median excess / ln 2."""
import numpy as np
from scipy.spatial import cKDTree
TL = ('T8', 'T15', 'T30')
T0 = 4.0

def tail_fit(v, t0=T0):
    e = v[v >= t0]-t0
    if len(e) < 30: return max(len(e), 1), np.nan
    return len(e), max(np.median(e)/np.log(2), 0.25)

def score(o, C, cells=None, n_oct=4):
    cells = cells or TL
    s = np.full((len(o), len(cells)), -np.inf); fits = {}
    for k in range(n_oct):
        ok = o[:, C['oct']] == k
        for j, L in enumerate(cells):
            v = o[ok, C[L]]
            N, b = tail_fit(v)
            if np.isnan(b): b = fits[(k-1, L)][1]*1.25 if k > 0 else 0.6     # too few grains at this octave: scale from the finer octave
            fits[(k, L)] = (N, b)
            s[ok, j] = (v-T0)/b-np.log(N)
    return s.max(1), s, fits

def merge_octaves(o, S, rad=4.0):
    """among grains of different octaves closer than rad*2^oct px keep the one with the highest S."""
    order = np.argsort(-S)
    y, x, f = o[:, 0], o[:, 1], 2.0**o[:, 2]
    tr = cKDTree(np.c_[y, x]); alive = np.ones(len(o), bool); rmax = rad*f.max() if len(o) else 0
    for i in order:
        if not alive[i]: continue
        for j in tr.query_ball_point([y[i], x[i]], rmax):
            if j != i and alive[j] and o[j, 2] != o[i, 2] and np.hypot(y[i]-y[j], x[i]-x[j]) <= rad*max(f[i], f[j]):
                alive[j] = False
    return alive
