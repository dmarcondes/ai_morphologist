"""A-contrario groups with a global and a local null.
Points: the n(s) particles of an image with score >= s lying in the zone Z (breast minus the peripheral band), area |Z|.
A disc D(c,r) centred on a point and holding k points is tested against
  global null: the other n(s)-1 points fall independently and uniformly in Z:        P_g = P(Bin(n(s)-1, |D∩Z|/|Z|) >= k-1)
  local null : the other m-1 points of the disc D(c,R) fall uniformly in D(c,R)∩Z:   P_l = P(Bin(m-1, |D(c,r)∩Z|/|D(c,R)∩Z|) >= k-1)
NFA = Ntests(s) * max(P_g, P_l), Ntests(s) = n(s) * #radii * #thresholds (each threshold has n(s) centres and
receives an equal share of the expected number of false alarms).

Clustered local null (null='cox'). Tissue grains are not uniform inside D(c,R): their intensity is modulated by the
tissue. With rho = (mean intensity in D(c,r)) / (mean intensity in D(c,R)) ~ Gamma of mean 1 and squared coefficient of
variation c2(r), a disc centred on a grain sees the size-biased rho (Gamma, shape 1/c2 + 1, mean 1 + c2), and its number of
other grains is negative binomial with shape 1/c2 + 1 and mean e (1 + c2), e = (m-1) |D(c,r)∩Z| / |D(c,R)∩Z|.
c2(r) is the excess of the local K-function of the grains of the prior images (work/scripts/disp2.py), a parameter
of normal tissue; c2 = 0 gives back the binomial."""
import numpy as np
from scipy.stats import binom, nbinom
from scipy.spatial import cKDTree
from scipy import ndimage as ndi

RADII = (1.0, 1.4, 2.0, 2.8, 4.0, 5.6, 8.0)                       # mm, ratio sqrt 2
RLOC = 20.0                                                        # mm
THS = tuple(-3.0+1.5*j for j in range(11))                         # -3 .. 12, step 1.5
KMIN = 3
SUP = 15.0; CLEAR = 10.0                                           # mm
# c2(r): median over the 76 prior images of sum_i (k_i - 1) / sum_i e_i - 1 at s = -3 (work/disp2.txt), floored at 0
C2 = {1.0: 0.0, 1.4: 0.0, 2.0: 0.14, 2.8: 0.31, 4.0: 0.31, 5.6: 0.27, 8.0: 0.19}


def disc_areas(Z, q, radii):
    """Z: zone mask on a grid of pitch q mm. Returns {r: map of |D(.,r) ∩ Z| in mm2}."""
    out = {}; Zf = Z.astype(np.float32)
    for r in radii:
        n = int(np.ceil(r/q)); y, x = np.mgrid[-n:n+1, -n:n+1]
        ker = ((x*x+y*y)*q*q <= r*r).astype(np.float32)
        out[r] = ndi.convolve(Zf, ker, mode='constant')*(np.pi*r*r/ker.sum())
    return out


def best_discs(P, S, Z, q, areas, local=True, null='bin'):
    """P (n,2) mm, S scores; returns per centre: min log10 NFA, r, s, k, and mu = expected number of points of the
    disc under the nulls (the larger of the two expectations)."""
    radii = RADII; ths = THS
    n = len(P); res = np.full((n, 5), np.nan); res[:, 0] = 9.0
    if n < KMIN: return res
    A = Z.sum()*q*q
    iy = np.clip((P[:, 0]/q).astype(int), 0, Z.shape[0]-1); ix = np.clip((P[:, 1]/q).astype(int), 0, Z.shape[1]-1)
    tr = cKDTree(P); l10 = np.log(10)
    nbR = tr.query_ball_point(P, RLOC); aR = np.maximum(areas[RLOC][iy, ix], 1.0)
    oks = [S >= s for s in ths]
    for r in radii:
        nb = tr.query_ball_point(P, r); ar = np.maximum(areas[r][iy, ix], 1.0)
        pg = np.minimum(ar/A, 0.5); pl = np.minimum(ar/aR, 1.0)
        for s, ok in zip(ths, oks):
            ns = int(ok.sum())
            if ns < KMIN: continue
            for i in np.nonzero(ok)[0]:
                k = int(ok[nb[i]].sum())
                if k < KMIN: continue
                lp = binom.logsf(k-2, ns-1, pg[i]); mu = (ns-1)*pg[i]
                if local:
                    m = int(ok[nbR[i]].sum())
                    c2 = C2[r] if null == 'cox' else 0.0
                    if c2 > 0:
                        e = (m-1)*pl[i]*(1+c2); a = 1/c2+1
                        lp = max(lp, nbinom.logsf(k-2, a, a/(a+e)) if e > 0 else -np.inf)
                    else:
                        lp = max(lp, binom.logsf(k-2, m-1, pl[i]))
                    mu = max(mu, (m-1)*pl[i])
                lp = lp/l10+np.log10(ns*len(radii)*len(ths))
                if lp < res[i, 0]: res[i] = (lp, r, s, k, mu)
    return res


def members(P, S, c, r, s, Z, q, areas, local, mu_max):
    """the calcifications of an accepted disc D = D(c,r): its points of score >= t, t = the lowest threshold (>= s) at
    which at most mu_max background points are expected in D. The group being accepted, the background of D is estimated
    outside D: mu(t) = max(n_out(t) |D∩Z| / |Z minus D|, m_out(t) |D∩Z| / |(D(c,R) minus D)∩Z|), n_out and m_out = number
    of points of score >= t in Z minus D and in D(c,R) minus D. Returns (indices, mu(t)); no index when no t qualifies."""
    iy = int(np.clip(c[0]/q, 0, Z.shape[0]-1)); ix = int(np.clip(c[1]/q, 0, Z.shape[1]-1))
    ar = max(areas[r][iy, ix], 1.0); A = Z.sum()*q*q; aR = max(areas[RLOC][iy, ix], 1.0)
    d = np.hypot(*(P-c).T)
    for t in THS:
        if t < s: continue
        ok = S >= t; k = (ok & (d <= r)).sum(); mu = (ok.sum()-k)*ar/max(A-ar, ar)
        if local: mu = max(mu, ((ok & (d <= RLOC)).sum()-k)*ar/max(aR-ar, ar))
        if mu <= mu_max: return np.nonzero(ok & (d <= r))[0], float(mu)
    return np.zeros(0, int), np.nan


def regions(P, S, Z, q, eps=0.0, local=True, null='bin', mu_max=1.0):
    """greedy: most significant disc -> region (centroid of its members); remove the points within CLEAR mm of it;
    regions closer than SUP mm to an accepted centroid are not created. Returns dicts cen (mm), lp (log10 NFA), r, s, k,
    mem (indices of the members), mu (expected number of points of the disc under the nulls), cal, mu1 (see members)."""
    out = []; alive = np.ones(len(P), bool)
    if len(P) < KMIN or Z.sum() == 0: return out
    areas = disc_areas(Z, q, tuple(RADII)+(RLOC,))
    while alive.sum() >= KMIN:
        idx = np.nonzero(alive)[0]
        res = best_discs(P[idx], S[idx], Z, q, areas, local=local, null=null)
        j = int(np.argmin(res[:, 0]))
        if not res[j, 0] < eps: break
        lp, r, s, k, mu = res[j]; c = P[idx[j]]
        mem = idx[(np.hypot(*(P[idx]-c).T) <= r) & (S[idx] >= s)]
        cen = P[mem].mean(0)
        if all(np.hypot(*(cen-o['cen'])) > SUP for o in out):
            cal, mu1 = members(P[idx], S[idx], c, r, s, Z, q, areas, local, mu_max)
            out.append(dict(cen=cen, lp=float(lp), r=float(r), s=float(s), k=int(k), mem=mem, mu=float(mu), cal=idx[cal], mu1=mu1))
        alive[idx[np.hypot(*(P[idx]-cen).T) <= max(CLEAR, r)]] = False
        alive[mem] = False
    return out
