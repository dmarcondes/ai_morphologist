"""Candidate extraction v2 (uses det1 maps). u = t - rho*max(B,0)."""
import numpy as np
from scipy import ndimage as ndi
from det1 import breast_mask, octave_maps

RHO = 1.5
def candidates(a, n_oct=3, K=32, u_min=3.0, rho=RHO, return_maps=False, mode='mean'):
    a = a.astype(np.float32)
    m = breast_mask(a)
    oc = octave_maps(a, m, n_oct=n_oct, K=K, mode=mode)
    dist = ndi.distance_transform_edt(m[::4, ::4])*4
    rows = []
    for k, o in enumerate(oc):
        z = o['z']; t = o['t']; f = o['f']
        B = z - t
        u = t - rho*np.maximum(B, 0)
        o['u'] = u
        mx = (u == ndi.maximum_filter(u, 5)) & (u > u_min)
        py, px = np.nonzero(mx)
        if len(py) == 0: continue
        # support: CC of u > max(2, u_peak/2) -> approximate by label of u>2 then per-peak half-height refinement
        lab, n = ndi.label(u > 2.0)
        for y, x in zip(py, px):
            pk = u[y, x]
            y0, y1, x0, x1 = max(0, y-12), y+13, max(0, x-12), x+13
            sub = u[y0:y1, x0:x1] > max(2.0, pk/2)
            l2, _ = ndi.label(sub)
            s = l2 == l2[y-y0, x-x0]
            ys, xs = np.nonzero(s)
            area = len(ys)
            if area > 1:
                cyy = ys.mean(); cxx = xs.mean()
                syy = ((ys-cyy)**2).mean()+1/12; sxx = ((xs-cxx)**2).mean()+1/12; sxy = ((ys-cyy)*(xs-cxx)).mean()
                tr = syy+sxx; det = syy*sxx-sxy**2; d = np.sqrt(max(tr*tr/4-det, 0))
                l1 = tr/2+d; l2v = max(tr/2-d, 1e-6); elong = np.sqrt(l1/l2v); major = 4*np.sqrt(l1)
            else:
                elong = 1.0; major = 1.0
            Y = y*f+(f-1)/2; X = x*f+(f-1)/2
            yy = min(int(Y), a.shape[0]-1); xx = min(int(X), a.shape[1]-1)
            rows.append((Y, X, k, pk, t[y, x], z[y, x], B[y, x], area*f*f, elong, major*f, dist[yy//4, xx//4], a[yy, xx]))
    c = np.array(rows, np.float32).reshape(-1, 12)
    # cross-octave non-maximum suppression
    if len(c):
        order = np.argsort(-c[:, 3]); keep = []
        from scipy.spatial import cKDTree
        tree = cKDTree(c[:, :2]); dead = np.zeros(len(c), bool)
        for i in order:
            if dead[i]: continue
            keep.append(i)
            fi = 2**c[i, 2]
            for j in tree.query_ball_point(c[i, :2], 2.5*4):
                if j != i and not dead[j]:
                    fj = 2**c[j, 2]
                    if np.hypot(*(c[i, :2]-c[j, :2])) <= 2.5*max(fi, fj): dead[j] = True
        c = c[keep]
    if return_maps: return c, m, oc
    return c, m
COLS = ['y', 'x', 'oct', 'u', 't', 'z', 'B', 'area', 'elong', 'major', 'dskin', 'gray']
