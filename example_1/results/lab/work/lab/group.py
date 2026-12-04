"""A-contrario groups: given the n(s) objects of an image with score >= s, a disc D(c,r) holding k of them has
NFA = Ntests * P(Bin(n(s)-1, |D|/A) >= k-1)   (centre is one of the points)."""
import numpy as np
from scipy.stats import binom
from scipy.spatial import cKDTree

RADII = (2.0, 3.0, 4.5, 7.0, 10.0)        # mm
THS = (-3.0, -2.0, -1.0, 0.0, 1.0, 2.0, 3.0, 4.5, 6.0)

def best_discs(P, S, A, radii=RADII, ths=THS):
    """P (n,2) mm, S scores, A breast area mm2. Returns per centre i: the minimal log10 NFA, r, s, k."""
    n = len(P); res = np.full((n, 4), np.nan); res[:, 0] = 9.0
    if n < 3: return res
    tr = cKDTree(P); ntest = n*len(radii)*len(ths)
    for r in radii:
        nb = tr.query_ball_point(P, r)
        p = min(np.pi*r*r/A, 0.5)
        for s in ths:
            ok = S >= s; ns = int(ok.sum())
            if ns < 3: continue
            for i in np.nonzero(ok)[0]:
                k = int(ok[nb[i]].sum())
                if k < 3: continue
                lp = binom.logsf(k-2, ns-1, p)/np.log(10)+np.log10(ntest)
                if lp < res[i, 0]: res[i] = (lp, r, s, k)
    return res

def regions(P, S, A, eps=0.0, sup=15.0, clear=10.0):
    """greedy: most significant disc -> region (centroid of its members); remove points within `clear` mm of it;
    regions closer than `sup` mm to an accepted centroid are not created."""
    out = []; alive = np.ones(len(P), bool)
    while alive.sum() >= 3:
        idx = np.nonzero(alive)[0]
        res = best_discs(P[idx], S[idx], A)
        j = int(np.argmin(res[:, 0]))
        if not res[j, 0] < eps: break
        lp, r, s, k = res[j]; c = P[idx[j]]
        mem = idx[(np.hypot(*(P[idx]-c).T) <= r) & (S[idx] >= s)]
        cen = P[mem].mean(0)
        if all(np.hypot(*(cen-o['cen'])) > sup for o in out):
            out.append(dict(cen=cen, lp=lp, r=r, s=s, k=int(k), mem=mem))
        alive[idx[np.hypot(*(P[idx]-cen).T) <= max(clear, r)]] = False
        alive[mem] = False
    return out
