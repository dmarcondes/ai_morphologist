"""Candidate extraction v3: boundary fix + physical measurements (contrast in fine-noise units, half-max diameter)."""
import numpy as np
from scipy import ndimage as ndi
from det1 import breast_mask, level_sigma, flank_offsets, flank_bg, down2

RHO = 1.5
COLS = ['y', 'x', 'oct', 'u', 't', 'z', 'B', 'C', 'c', 'dhalf', 'elong', 'dskin', 'gray', 'sig0', 'ahalf', 'sharp']

def _annulus(r_in, r_out):
    yy, xx = np.mgrid[-r_out:r_out+1, -r_out:r_out+1]; r = np.hypot(yy, xx)
    return (r >= r_in) & (r <= r_out)
ANN = _annulus(7, 10)

def candidates(a, n_oct=3, K=32, u_min=3.5, rho=RHO, erode_mm=2.0, px=0.07):
    a = a.astype(np.float32)
    m = breast_mask(a)
    dist = ndi.distance_transform_edt(m[::4, ::4])*4
    offs = flank_offsets(K, 4, 9)
    rows = []
    cur = a; mk = m.copy(); sig0_curve = None
    for k in range(n_oct):
        f = 2**k
        mm = ndi.binary_erosion(mk, iterations=max(2, int(round(erode_mm/px/f))))
        lev = ndi.gaussian_filter(cur, 8)
        S = ndi.gaussian_filter(cur, 1.0)
        Hb = S - ndi.gaussian_filter(cur, 2.0)
        sm, cen, sg = level_sigma(Hb, lev, mm)
        if k == 0: sig0_curve = (cen, sg)
        z = Hb/sm
        B = flank_bg(z, offs)
        t = z - B
        u = t - rho*np.maximum(B, 0)
        u[~mm] = 0
        mx = (u == ndi.maximum_filter(u, 5)) & (u > u_min)
        py, px_ = np.nonzero(mx)
        gy, gx = np.gradient(S)
        gm = np.hypot(gy, gx)
        H, W = S.shape; R = 10
        for y, x in zip(py, px_):
            if y < R or x < R or y >= H-R or x >= W-R: continue
            win = z[y-R:y+R+1, x-R:x+R+1]
            C = Hb[y, x]
            if C <= 0: continue
            half = win > z[y, x]/2
            l2, _ = ndi.label(half)
            lab0 = l2[R, R]
            if lab0 == 0:
                sub = l2[R-1:R+2, R-1:R+2]; lab0 = sub.max()
            s = (l2 == lab0) if lab0 > 0 else np.zeros_like(half)
            ys, xs = np.nonzero(s); area = len(ys)
            touches = area > 0 and (ys.min() == 0 or xs.min() == 0 or ys.max() == 2*R or xs.max() == 2*R)
            if area > 1:
                cyy = ys.mean(); cxx = xs.mean()
                syy = ((ys-cyy)**2).mean()+1/12; sxx = ((xs-cxx)**2).mean()+1/12; sxy = ((ys-cyy)*(xs-cxx)).mean()
                tr = syy+sxx; det = syy*sxx-sxy**2; d = np.sqrt(max(tr*tr/4-det, 0))
                elong = np.sqrt((tr/2+d)/max(tr/2-d, 1e-6))
            else:
                elong = 1.0
            if touches: elong = max(elong, 9.0)
            # sharpness: mean gradient magnitude on the half-max boundary, relative to contrast (per octave pixel)
            edge = s & ~ndi.binary_erosion(s)
            sharp = gm[y-R:y+R+1, x-R:x+R+1][edge].mean()/C if edge.any() else 0.0
            Y = y*f+(f-1)/2; X = x*f+(f-1)/2
            yy = min(int(Y), a.shape[0]-1); xx = min(int(X), a.shape[1]-1)
            g = lev[y, x]
            s0 = float(np.interp(g, sig0_curve[0], sig0_curve[1]))
            dh = 2*np.sqrt(area/np.pi)*f*px
            rows.append((Y, X, k, u[y, x], t[y, x], z[y, x], B[y, x], C, C/s0, dh, elong, dist[yy//4, xx//4]*px, g, s0, area*f*f, sharp/f))
        cur = down2(cur); mk = down2(mk.astype(np.float32)) > 0.99
    c = np.array(rows, np.float32).reshape(-1, len(COLS))
    if len(c):
        from scipy.spatial import cKDTree
        order = np.argsort(-c[:, 3]); keep = []
        tree = cKDTree(c[:, :2]); dead = np.zeros(len(c), bool)
        for i in order:
            if dead[i]: continue
            keep.append(i); fi = 2**c[i, 2]
            for j in tree.query_ball_point(c[i, :2], 10.0):
                if j != i and not dead[j]:
                    if np.hypot(*(c[i, :2]-c[j, :2])) <= 2.5*max(fi, 2**c[j, 2]): dead[j] = True
        c = c[keep]
    return c, m
