"""Two views: a group of calcium is a 3-D object and is seen in both views of an exam at about the same distance from
the nipple; a chance group of one projection is not (work/scripts/tv7.py: the nipple distances of the two projections of
a target differ by 8.6 mm in median, 82 % within 20 mm).

Null: the two views are independent. A = a group of one view with NFA_A <= 1, B = a group of the other view with
NFA_B <= 1, their nipple distances differing by at most TOL_V; tau = NFA_A NFA_B. Under the null the expected number of
pairs of tests (one per view, each of NFA <= 1, in the band, product of the NFAs <= tau) is at most
    NFA_pair = f tau (1 - ln tau),
f = fraction of the tests of the other image lying in the band = fraction of its zone with |nipple distance - x| <= TOL_V
(the larger of the two fractions, one per direction, is used). The factor (1 - ln tau) is the price of using the
product of two p-values as a statistic (Fisher): P(U <= 1/N, V <= 1/M, UV <= tau/(NM)) = tau (1 - ln tau) / (NM)."""
import numpy as np
from temporal import nipple

TOL_V = 20.0   # mm: tolerance on the difference of nipple distances between the two views


def geometry(geo, px, d_zone):
    """nipple (mm, grid frame), and the sorted nipple distances of the zone cells."""
    M = geo['d'] > 0
    if not M.any(): return None
    q = geo['q']; nip, _ = nipple(M, q)
    yy, xx = np.indices(M.shape); dn = np.hypot((yy+0.5)*q-nip[0], (xx+0.5)*q-nip[1])[geo['d'] >= d_zone]
    return dict(nip=nip, dn=np.sort(dn), off=np.array(geo['off'], float), px=px)


def nipple_distance(g, cy, cx):
    return float(np.hypot(*((np.array([cy, cx])-g['off']+0.5)*g['px']-g['nip'])))


def band(g, x, tol=TOL_V):
    dn = g['dn']
    return max((np.searchsorted(dn, x+tol)-np.searchsorted(dn, x-tol))/max(len(dn), 1), 1e-3)


DA_MAX = 0.78
Q_LIKE = 0.35


def pairs(regsA, gA, regsB, gB, tol=TOL_V):
    """list of (i, j, -log10 NFA_pair) over the pairs of regions whose nipple distances differ by at most tol."""
    out = []
    if gA is None or gB is None: return out
    xa = [nipple_distance(gA, r['cy'], r['cx']) for r in regsA]; xb = [nipple_distance(gB, r['cy'], r['cx']) for r in regsB]
    for i, a in enumerate(regsA):
        for j, b in enumerate(regsB):
            if abs(xa[i]-xb[j]) > tol: continue
            if abs(np.log((a['area']+0.1)/(b['area']+0.1))) > DA_MAX: continue    # K12: like with like (total area of the members' bodies)
            f = Q_LIKE*max(band(gB, xa[i], tol), band(gA, xb[j], tol))
            ab = max(a['score'], 0.0)+max(b['score'], 0.0)
            out.append((i, j, ab-np.log10(f)-np.log10(1+ab*np.log(10))))
    return out
