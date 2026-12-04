"""independent recomputation of the headline E_true[ln p_lat(s=0.20)/p_ringB] over all held-out boxes:
lat normaliser = exact erf integral of each Gaussian over the frame minus the exact sum over 1-px core pixels;
ring normaliser on a 1-px grid with its own rho histogram (bin 0.02). No shared code with P2_pattern_lib."""
import numpy as np, glob, os
from scipy.special import erf
ROOT = '/lab'; H, W = 512, 640
yy, xx = np.mgrid[0:H, 0:W]; PY = yy.ravel() + 0.0; PX = xx.ravel() + 0.0
def ln_lat_over_ring(A, x, s=0.20, m=-0.15, sg=0.27):
    D = np.sqrt(((A[:, None] - A[None]) ** 2).sum(-1)); np.fill_diagonal(D, np.inf); d0 = np.median(D.min(1))
    # nearest-anchor distance on the 1-px grid (chunked)
    rho = np.full(PY.size, np.inf)
    for a in A: rho = np.minimum(rho, np.hypot(PY - a[0], PX - a[1]))
    rho /= d0; out = rho >= 0.45; Aout = out.sum()
    rx = np.hypot(*(A - x).T).min() / d0
    if rx < 0.45: return None
    # ring
    edges = np.arange(0, rho.max() + 0.04, 0.02); h, _ = np.histogram(rho, edges); fb = (h + 1e-3) / h.sum() / 0.02
    f = lambda r: np.exp(-0.5 * ((np.log(r) - m) / sg) ** 2) / (r * sg * np.sqrt(2 * np.pi))
    idx = np.minimum((rho / 0.02).astype(int), len(fb) - 1)
    Zr = (f(np.maximum(rho, 1e-9)) / fb[idx] * out).sum()
    pr = f(rx) / fb[min(int(rx / 0.02), len(fb) - 1)] / Zr
    # lattice sites
    S = []
    for i in range(len(A)):
        for k in range(len(A)):
            if i != k and D[i, k] <= 1.6 * d0:
                for j in range(len(A)):
                    p = A[j] + (A[k] - A[i])
                    if np.hypot(*(A - p).T).min() > 0.3 * d0: S.append(p)
    S = np.array(S); sig = s * d0
    Ifr = 0.25 * (erf((H - 0.5 - S[:, 0]) / (sig * np.sqrt(2))) - erf((-0.5 - S[:, 0]) / (sig * np.sqrt(2)))) * \
          (erf((W - 0.5 - S[:, 1]) / (sig * np.sqrt(2))) - erf((-0.5 - S[:, 1]) / (sig * np.sqrt(2))))
    cy, cx = PY[~out], PX[~out]; Icore = 0.0
    for p in S: Icore += np.exp(-0.5 * ((cy - p[0]) ** 2 + (cx - p[1]) ** 2) / sig ** 2).sum() / (2 * np.pi * sig ** 2)
    Zl = Ifr.sum() - Icore
    pl = np.exp(-0.5 * ((S - x) ** 2).sum(1) / sig ** 2).sum() / (2 * np.pi * sig ** 2) / Zl
    return np.log(pl / pr), np.log(pr * Aout), np.log(pl * Aout)
vals = []
for p in sorted(glob.glob(ROOT + '/data/f*/frame_target.npz')):
    b = np.load(p, allow_pickle=True)['boxes'].astype(float)
    if len(b) < 6: continue
    C = np.column_stack([(b[:, 0] + b[:, 2]) / 2, (b[:, 1] + b[:, 3]) / 2])
    for j in range(len(C)):
        r = ln_lat_over_ring(np.delete(C, j, 0), C[j])
        if r is not None: vals.append(r)
v = np.array(vals); v = v[np.all(np.isfinite(v), 1)]
print(f'n={len(v)}  E[ln p_lat0.20/p_ringB]={v[:,0].mean():.3f} median={np.median(v[:,0]):.3f} share>0={np.mean(v[:,0]>0):.3f}  '
      f'E[ln p_ringB/p_unif]={v[:,1].mean():.3f}  E[ln p_lat0.20/p_unif]={v[:,2].mean():.3f}')
