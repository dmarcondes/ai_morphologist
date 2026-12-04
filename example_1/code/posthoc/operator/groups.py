"""A-contrario groups with a global and a local null.
Points: the n(s) particles of an image with score >= s lying in the zone Z (breast minus the peripheral band), area |Z|.
A disc D(c,r) centred on a point and holding k points is tested against
  global null: the other n(s)-1 points fall independently and uniformly in Z:        P_g = P(Bin(n(s)-1, |D∩Z|/|Z|) >= k-1)
  local null : the other m-1 points of the disc D(c,R) fall uniformly in D(c,R)∩Z:   P_l = P(Bin(m-1, |D(c,r)∩Z|/|D(c,R)∩Z|) >= k-1)
NFA = Ntests(s) * max(P_g, P_l), Ntests(s) = n(s) * #radii * #thresholds (each threshold has n(s) centres and
receives an equal share of the expected number of false alarms).
"""
import numpy as np
from scipy.stats import binom
from scipy.spatial import cKDTree
from scipy import ndimage as ndi

RADII = (1.0, 1.4, 2.0, 2.8, 4.0, 5.6, 8.0)                       # mm, ratio sqrt 2
RLOC = 20.0                                                        # mm
THS = tuple(-3.0+1.5*j for j in range(11))                         # -3 .. 12, step 1.5
KMIN = 3
SUP = 15.0; CLEAR = 10.0                                           # mm


def disc_areas(Z, q, radii):
    """Z: zone mask on a grid of pitch q mm. Returns {r: map of |D(.,r) ∩ Z| in mm2}."""
    out = {}; Zf = Z.astype(np.float32)
    for r in radii:
        n = int(np.ceil(r/q)); y, x = np.mgrid[-n:n+1, -n:n+1]
        ker = ((x*x+y*y)*q*q <= r*r).astype(np.float32)
        out[r] = ndi.convolve(Zf, ker, mode='constant')*(np.pi*r*r/ker.sum())
    return out


def best_discs(P, S, Z, q, areas, local=True):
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


def regions(P, S, Z, q, eps=0.0, local=True, mu_max=1.0):
    """greedy: most significant disc -> region (centroid of its members); remove the points within CLEAR mm of it;
    regions closer than SUP mm to an accepted centroid are not created. Returns dicts cen (mm), lp (log10 NFA), r, s, k,
    mem (indices of the members), mu (expected number of points of the disc under the nulls), cal, mu1 (see members)."""
    out = []; alive = np.ones(len(P), bool)
    if len(P) < KMIN or Z.sum() == 0: return out
    areas = disc_areas(Z, q, tuple(RADII)+(RLOC,))
    while alive.sum() >= KMIN:
        idx = np.nonzero(alive)[0]
        res = best_discs(P[idx], S[idx], Z, q, areas, local=local)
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


# ---------------------------------------------------------------------------------------------------------------------
# POST-HOC ANALYSIS, after the sealed test; not the tested operator. With MERGE = True (the default of this
# copy), regions() is regions_merge(): no clearing radius (CLEAR) and no minimal distance (SUP); the groups detected
# as before are then merged by the a-contrario merging criterion of Cao, Delon, Desolneux, Muse and Sur (JMIV 2007):
# G1 and G2 are merged when NFA(G1 u G2) < NFA(G1, G2), the number of false alarms of the union (one group of a family
# of discs) against that of the pair (two groups occurring together). Global null only: the points of score >= s fall
# independently and uniformly in Z. With MERGE = False this file is the tested groups.py. See ../README.md.
MERGE = True
RADII_EXT = RADII + (11.3, 16.0, 22.6, 32.0, 45.3, 64.0)          # the union may exceed the 8 mm of a single group


def _area_in(Z, q, c, r, minus=None):
    """|D(c,r) cap Z| (mm2), less D(minus) if given; on the grid of Z (pitch q mm)."""
    y0 = max(int((c[0]-r)/q), 0); y1 = min(int((c[0]+r)/q)+2, Z.shape[0]); x0 = max(int((c[1]-r)/q), 0); x1 = min(int((c[1]+r)/q)+2, Z.shape[1])
    if y0 >= y1 or x0 >= x1: return 0.0
    yy, xx = np.mgrid[y0:y1, x0:x1]; yy = (yy+0.5)*q; xx = (xx+0.5)*q
    m = Z[y0:y1, x0:x1] & ((yy-c[0])**2+(xx-c[1])**2 <= r*r)
    if minus is not None:
        m &= (yy-minus[0][0])**2+(xx-minus[0][1])**2 > minus[1]**2
    return float(m.sum())*q*q


def _log_trinom(n, k1, k2, p1, p2):
    """ln P(N1 >= k1, N2 >= k2), (N1, N2, rest) multinomial(n; p1, p2, 1-p1-p2), regions disjoint."""
    from scipy.special import gammaln
    if k1 <= 0 and k2 <= 0: return 0.0
    if n <= 0 or p1 <= 0 or p2 <= 0: return -np.inf
    a = np.arange(max(k1, 0), n+1)
    lpa = binom.logpmf(a, n, p1)
    lq = binom.logsf(k2-1, n-a, min(p2/max(1-p1, 1e-12), 1.0))
    t = lpa+lq
    mx = np.max(t)
    return float(mx+np.log(np.exp(t-mx).sum())) if np.isfinite(mx) else -np.inf


def _disc_of(Pm):
    """centre (centroid) and radius reaching the farthest point, rounded up to RADII_EXT."""
    c = Pm.mean(0); d = float(np.hypot(*(Pm-c).T).max()) if len(Pm) else 0.0
    r = next((x for x in RADII_EXT if x >= d), d)
    return c, r


def _merge_gain(g1, g2, P, S, Z, q, A):
    """ln NFA(union) - ln NFA(pair): negative means merge. Common threshold s = min(s1, s2)."""
    s = min(g1['s'], g2['s']); ok = S >= s; n = int(ok.sum())
    if n < 2: return np.inf, None
    c1, r1 = g1['dc'], g1['dr']; c2, r2 = g2['dc'], g2['dr']
    d1 = np.hypot(*(P-c1).T) <= r1; d2 = (np.hypot(*(P-c2).T) <= r2) & ~d1
    k1 = int((ok & d1).sum()); k2 = int((ok & d2).sum())
    a1 = _area_in(Z, q, c1, r1); a2 = _area_in(Z, q, c2, r2, minus=(c1, r1))
    lp_pair = _log_trinom(n, k1, k2, a1/A, max(a2, 1e-9)/A)
    U = np.r_[P[g1['mem']], P[g2['mem']]]; cu, ru = _disc_of(U)
    ku = int((ok & (np.hypot(*(P-cu).T) <= ru)).sum()); au = _area_in(Z, q, cu, ru)
    lp_union = float(binom.logsf(ku-1, n, min(au/A, 1.0)))
    ln_single = np.log(n*len(RADII)*len(THS)); ln_ext = np.log(n*len(RADII_EXT)*len(THS))
    return (ln_ext+lp_union)-(2*ln_single-np.log(2)+lp_pair), (cu, ru)


def regions_merge(P, S, Z, q, eps=0.0, local=True, mu_max=1.0):
    out = []; alive = np.ones(len(P), bool)
    if len(P) < KMIN or Z.sum() == 0: return out
    areas = disc_areas(Z, q, tuple(RADII)+(RLOC,)); A = Z.sum()*q*q
    while alive.sum() >= KMIN:                                       # detection as before, without CLEAR and SUP
        idx = np.nonzero(alive)[0]
        res = best_discs(P[idx], S[idx], Z, q, areas, local=local)
        j = int(np.argmin(res[:, 0]))
        if not res[j, 0] < eps: break
        lp, r, s, k, mu = res[j]; c = P[idx[j]]
        mem = idx[(np.hypot(*(P[idx]-c).T) <= r) & (S[idx] >= s)]
        cal, mu1 = members(P[idx], S[idx], c, r, s, Z, q, areas, local, mu_max)
        out.append(dict(cen=P[mem].mean(0), lp=float(lp), r=float(r), s=float(s), k=int(k), mem=mem, mu=float(mu),
                        cal=idx[cal], mu1=mu1, dc=c, dr=float(r), parts=1))
        alive[mem] = False
    while len(out) > 1:                                              # agglomerative merging, best gain first
        best = None
        for a in range(len(out)):
            for b in range(a+1, len(out)):
                gain, disc = _merge_gain(out[a], out[b], P, S, Z, q, A)
                if gain < 0 and (best is None or gain < best[0]): best = (gain, a, b, disc)
        if best is None: break
        _, a, b, (cu, ru) = best; g1, g2 = out[a], out[b]
        mem = np.unique(np.r_[g1['mem'], g2['mem']]); cal = np.unique(np.r_[g1['cal'], g2['cal']]).astype(int)
        g = dict(cen=P[mem].mean(0), lp=min(g1['lp'], g2['lp']), r=float(max(g1['r'], g2['r'])), s=min(g1['s'], g2['s']),
                 k=int(len(mem)), mem=mem, mu=max(g1['mu'], g2['mu']), cal=cal, mu1=np.nanmax([g1['mu1'], g2['mu1']]),
                 dc=cu, dr=float(ru), parts=g1['parts']+g2['parts'])
        out = [x for i, x in enumerate(out) if i not in (a, b)]+[g]
    out.sort(key=lambda g: g['lp'])
    return out


_regions_sup = regions


def regions(P, S, Z, q, eps=0.0, local=True, mu_max=1.0):
    if MERGE: return regions_merge(P, S, Z, q, eps=eps, local=local, mu_max=mu_max)
    return _regions_sup(P, S, Z, q, eps=eps, local=local, mu_max=mu_max)
