"""A-contrario groups with a global and a local null.
Points: the n(s) grains of an image with score >= s lying in the zone Z (breast minus the peripheral band), area |Z|.
A disc D(c,r) centred on a point and holding k points is tested against
  global null: the other n(s)-1 points fall independently and uniformly in Z:        P_g = P(Bin(n(s)-1, |D∩Z|/|Z|) >= k-1)
  local null : the other m-1 points of the disc D(c,R) fall uniformly in D(c,R)∩Z:   P_l = P(Bin(m-1, |D(c,r)∩Z|/|D(c,R)∩Z|) >= k-1)
NFA = Ntests(s) * max(P_g, P_l), Ntests(s) = n(s) * #radii * #thresholds (each threshold has n(s) centres and
receives an equal share of the expected number of false alarms)."""
import numpy as np
from scipy.stats import binom
from scipy.spatial import cKDTree
from scipy import ndimage as ndi

RADII = (2.0, 3.0, 4.5, 7.0, 10.0)        # mm
RLOC = 20.0                                 # mm
THS = (-3.0, -2.0, -1.0, 0.0, 1.0, 2.0, 3.0, 4.5, 6.0)


def disc_areas(Z, q, radii):
    """Z: zone mask on a grid of pitch q mm. Returns {r: map of |D(.,r) ∩ Z| in mm2}."""
    out = {}; Zf = Z.astype(np.float32)
    for r in radii:
        n = int(np.ceil(r/q)); y, x = np.mgrid[-n:n+1, -n:n+1]
        ker = ((x*x+y*y)*q*q <= r*r).astype(np.float32)
        out[r] = ndi.convolve(Zf, ker, mode='constant')*q*q*(np.pi*r*r/(ker.sum()*q*q))
    return out


def best_discs(P, S, Z, q, radii=None, ths=None, rloc=RLOC, areas=None, local=True):
    """P (n,2) mm, S scores; returns per centre: min log10 NFA, r, s, k."""
    radii = radii or RADII; ths = ths or THS
    n = len(P); res = np.full((n, 4), np.nan); res[:, 0] = 9.0
    if n < 3: return res
    areas = areas or disc_areas(Z, q, tuple(radii)+(rloc,))
    A = Z.sum()*q*q
    iy = np.clip((P[:, 0]/q).astype(int), 0, Z.shape[0]-1); ix = np.clip((P[:, 1]/q).astype(int), 0, Z.shape[1]-1)
    tr = cKDTree(P); l10 = np.log(10)
    nbR = tr.query_ball_point(P, rloc); aR = np.maximum(areas[rloc][iy, ix], 1.0)
    for r in radii:
        nb = tr.query_ball_point(P, r); ar = np.maximum(areas[r][iy, ix], 1.0)
        pg = np.minimum(ar/A, 0.5); pl = np.minimum(ar/aR, 1.0)
        for s in ths:
            ok = S >= s; ns = int(ok.sum())
            if ns < 3: continue
            for i in np.nonzero(ok)[0]:
                k = int(ok[nb[i]].sum())
                if k < 3: continue
                lp = binom.logsf(k-2, ns-1, pg[i])
                if local:
                    m = int(ok[nbR[i]].sum())
                    lp = max(lp, binom.logsf(k-2, m-1, pl[i]))
                lp = lp/l10+np.log10(ns*len(radii)*len(ths))
                if lp < res[i, 0]: res[i] = (lp, r, s, k)
    return res


def regions(P, S, Z, q, eps=0.0, sup=15.0, clear=10.0, local=True):
    """greedy: most significant disc -> region (centroid of its members); remove points within `clear` mm of it;
    regions closer than `sup` mm to an accepted centroid are not created."""
    out = []; alive = np.ones(len(P), bool); areas = disc_areas(Z, q, tuple(RADII)+(RLOC,))
    while alive.sum() >= 3:
        idx = np.nonzero(alive)[0]
        res = best_discs(P[idx], S[idx], Z, q, areas=areas, local=local)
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
