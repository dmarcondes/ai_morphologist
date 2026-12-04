"""P1_region_extract: extremal-region (level-set connected component) candidates per frame.
Fixed a priori (no target information used here):
  scalars: Y, ZCA-whitened R,G,B (W0,W1,W2), logY; gaussian sigma 0.7
  polarity bright {f>=t} and dark {f<=t}; 40 levels per polarity at tail quantiles
  q = logspace(log10(0.6), log10(2e-4), 40) of the tail (i.e. from 60% of the pixels down to 0.02%).
  keep: 9 <= area <= pi*35^2, bbox aspect <= 2.5, solidity >= 0.8 (border-touching kept, flagged)
  stability v = (A(looser level) - A(largest child at tighter level)) / A ; stab = 1/(1+v)
  contrast z = polarity*(mean_in - mean_ring)/robust_spread ; ring = 0 < dist <= 0.3*d (1.0x..1.6x diameter)
Output: /tmp/revP/region/cand/<id>.npz with candidate table.
"""
import numpy as np, os, sys, time
from scipy import ndimage as ndi
import numba
from multiprocessing import Pool
L = '/lab'
OUT = '/tmp/revP/region/cand'
NLEV = 40
QT = np.logspace(np.log10(0.6), np.log10(2e-4), NLEV)
AMIN, AMAX = 9, np.pi * 35 ** 2
SCAL = ['Y', 'W0', 'W1', 'W2', 'logY']


def scalars(rgb):
    x = rgb.reshape(-1, 3).astype(np.float64)
    Y = 0.299 * x[:, 0] + 0.587 * x[:, 1] + 0.114 * x[:, 2]
    mu = x.mean(0); C = np.cov((x - mu).T)
    w, V = np.linalg.eigh(C); W = V @ np.diag(1 / np.sqrt(np.maximum(w, 1e-6))) @ V.T
    Wc = (x - mu) @ W
    H, Wd = rgb.shape[:2]
    out = [Y, Wc[:, 0], Wc[:, 1], Wc[:, 2], np.log(Y + 1.0)]
    return [ndi.gaussian_filter(o.reshape(H, Wd), 0.7) for o in out]


@numba.njit(cache=False)
def hull_area(lab, l, y0, y1, x0, x1):
    # convex hull of the pixel squares of component l (row extremes, pixel corners)
    n = 0
    pts = np.empty((4 * (y1 - y0), 2))
    for r in range(y0, y1):
        xl = -1; xr = -1
        for c in range(x0, x1):
            if lab[r, c] == l:
                if xl < 0: xl = c
                xr = c
        if xl >= 0:
            pts[n, 0] = xl - 0.5; pts[n, 1] = r - 0.5; n += 1
            pts[n, 0] = xl - 0.5; pts[n, 1] = r + 0.5; n += 1
            pts[n, 0] = xr + 0.5; pts[n, 1] = r - 0.5; n += 1
            pts[n, 0] = xr + 0.5; pts[n, 1] = r + 0.5; n += 1
    P = pts[:n]
    idx = np.argsort(P[:, 0] * 10000.0 + P[:, 1])
    P = P[idx]
    H = np.empty((2 * n + 1, 2)); k = 0
    for i in range(n):
        while k >= 2 and ((H[k-1,0]-H[k-2,0])*(P[i,1]-H[k-2,1]) - (H[k-1,1]-H[k-2,1])*(P[i,0]-H[k-2,0])) <= 0:
            k -= 1
        H[k] = P[i]; k += 1
    t = k + 1
    for i in range(n - 2, -1, -1):
        while k >= t and ((H[k-1,0]-H[k-2,0])*(P[i,1]-H[k-2,1]) - (H[k-1,1]-H[k-2,1])*(P[i,0]-H[k-2,0])) <= 0:
            k -= 1
        H[k] = P[i]; k += 1
    a = 0.0
    for i in range(k - 1):
        a += H[i, 0] * H[i+1, 1] - H[i+1, 0] * H[i, 1]
    return abs(a) / 2


@numba.njit(cache=False)
def lab_stats(lab, n):
    """area, bbox (y0,x0,y1,x1 exclusive), first pixel (raster) per label"""
    H, W = lab.shape
    A = np.zeros(n + 1, np.int64)
    bb = np.empty((n + 1, 4), np.int64)
    bb[:, 0] = H; bb[:, 1] = W; bb[:, 2] = -1; bb[:, 3] = -1
    fp = -np.ones(n + 1, np.int64)
    for r in range(H):
        for c in range(W):
            l = lab[r, c]
            if l == 0: continue
            A[l] += 1
            if fp[l] < 0: fp[l] = r * W + c
            if r < bb[l, 0]: bb[l, 0] = r
            if c < bb[l, 1]: bb[l, 1] = c
            if r + 1 > bb[l, 2]: bb[l, 2] = r + 1
            if c + 1 > bb[l, 3]: bb[l, 3] = c + 1
    return A, bb, fp


@numba.njit(cache=False)
def comp_measure(lab, l, bb, f, pol, spread, rf):
    """returns cy, cx, solidity, z  (z uses ring 0<dist<=max(rf*d,1))"""
    H, W = lab.shape
    y0, x0, y1, x1 = bb[0], bb[1], bb[2], bb[3]
    a = 0; sy = 0.0; sx = 0.0; sf = 0.0
    for r in range(y0, y1):
        for c in range(x0, x1):
            if lab[r, c] == l:
                a += 1; sy += r; sx += c; sf += f[r, c]
    ha = hull_area(lab, l, y0, y1, x0, x1)
    sol = a / ha
    if sol < 0.8:
        return sy / a, sx / a, sol, 0.0
    d = 2 * np.sqrt(a / np.pi)
    rad = max(rf * d, 1.0); r2 = rad * rad
    m = int(np.ceil(rad))
    Y0 = max(y0 - m, 0); Y1 = min(y1 + m, H); X0 = max(x0 - m, 0); X1 = min(x1 + m, W)
    # boundary pixels of component
    nb = 0
    bp = np.empty((a, 2), np.int64)
    for r in range(y0, y1):
        for c in range(x0, x1):
            if lab[r, c] == l:
                isb = False
                if r == 0 or r == H - 1 or c == 0 or c == W - 1: isb = True
                elif lab[r-1, c] != l or lab[r+1, c] != l or lab[r, c-1] != l or lab[r, c+1] != l: isb = True
                if isb:
                    bp[nb, 0] = r; bp[nb, 1] = c; nb += 1
    sr = 0.0; nr = 0
    for r in range(Y0, Y1):
        for c in range(X0, X1):
            if lab[r, c] == l: continue
            for k in range(nb):
                dy = r - bp[k, 0]; dx = c - bp[k, 1]
                if dy * dy + dx * dx <= r2:
                    sr += f[r, c]; nr += 1
                    break
    if nr == 0:
        return sy / a, sx / a, sol, 0.0
    z = pol * (sf / a - sr / nr) / spread
    return sy / a, sx / a, sol, z


def frame(fid):
    t0 = time.time()
    rgb = np.load(f'{L}/data/{fid}/rgb.npy')
    S = scalars(rgb)
    Hh, Ww = rgb.shape[:2]
    rows = []
    for si, f in enumerate(S):
        med = np.median(f); spread = 1.4826 * np.median(np.abs(f - med)) + 1e-9
        for pol in (1, -1):
            g = f * pol
            levels = np.quantile(g, 1 - QT)          # increasing levels, tighter sets
            labs = []; st = []
            for t in levels:
                lab, n = ndi.label(g >= t)
                labs.append(lab.astype(np.int32)); st.append(lab_stats(labs[-1], n))
            for li in range(NLEV):
                lab = labs[li]; A, bb, fp = st[li]
                cand = np.nonzero((A >= AMIN) & (A <= AMAX))[0]
                cand = cand[cand > 0]
                if len(cand) == 0: continue
                h = bb[cand, 2] - bb[cand, 0]; w = bb[cand, 3] - bb[cand, 1]
                cand = cand[np.maximum(h, w) / np.minimum(h, w) <= 2.5]
                if len(cand) == 0: continue
                Ac0 = A[cand].astype(float)
                if li > 0:
                    par = labs[li - 1].ravel()[fp[cand]]
                    Ap = st[li - 1][0][par].astype(float)
                else:
                    Ap = None
                if li < NLEV - 1:
                    Ac, _, fpc = st[li + 1]
                    ok = fpc > 0
                    ok[0] = False
                    parent_of_child = lab.ravel()[fpc[ok]]
                    childmax = np.zeros(len(A))
                    np.maximum.at(childmax, parent_of_child, Ac[ok])
                    Ach = childmax[cand]
                else:
                    Ach = np.zeros(len(cand))
                v = (Ap - Ach) / Ac0 if Ap is not None else 2 * (Ac0 - Ach) / Ac0
                for k, l in enumerate(cand):
                    cy, cx, sol, z = comp_measure(lab, l, bb[l], f, pol, spread, 0.3)
                    if sol < 0.8: continue
                    b = bb[l]
                    border = int(b[0] == 0 or b[1] == 0 or b[2] == Hh or b[3] == Ww)
                    a = Ac0[k]; d = 2 * np.sqrt(a / np.pi)
                    rows.append((si, pol, li, cy, cx, a, d, sol, 1 / (1 + v[k]), z, border, fp[l],
                                 b[0], b[1], b[2], b[3]))
    R = np.array(rows, float) if rows else np.zeros((0, 16))
    np.savez_compressed(f'{OUT}/{fid}.npz', c=R,
                        cols=np.array('si pol li cy cx area d sol stab z border seed y0 x0 y1 x1'.split()))
    return fid, len(R), time.time() - t0


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    ids = sys.argv[1:] or [f'f{i:04d}' for i in range(1, 218)]
    with Pool(4) as p:
        for r in p.imap_unordered(frame, ids):
            print(*r, flush=True)
