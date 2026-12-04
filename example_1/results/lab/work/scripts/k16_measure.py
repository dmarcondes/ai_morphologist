# k16_measure.py [grtag=b3] : K16, measurement before any rule. Every group found by the single-image test (groups.regions, NFA < 1) in the
# 152 images, with its class (T: centroid in a target region; P: half or more of its members on paint; U: fewer; images without any paint: N)
# and four statistics:
#   nn    median distance (mm) of a member to its nearest member
#   mark  null on marks (random labelling): of the M objects of every score (floor S >= -4 of the table) in D(c, R), m have score >= s; the
#         disc D of the group holds j objects of every score, k of them >= s: P_mark = P(Hypergeometric(M-1, m-1, j-1) >= k-1)
#   tree  tightness: the members linked at distance rho form a connected set of k points; expected number of connected k-sets under a uniform
#         null of density lam (the larger of the image's and of D(c, R)'s): NFA_tree = n k^(k-2)/k! (lam pi rho^2)^(k-1), best over rho and
#         over the connected subsets of the members (x number of rho and thresholds)
#   c2    over-dispersion of the image's own counts at (r, s), the group's surroundings (max(CLEAR, r)) left out: sum (k_i - 1)/sum e_i - 1
# -> stdout (work/r2/k16_measure_<tag>.txt), work/r2/k16_<tag>.npy
import sys, math, numpy as np
sys.path.insert(0, 'work/scripts')
from objlib import *
import groups
from scipy.stats import hypergeom
from scipy.spatial import cKDTree
from scipy.sparse.csgraph import connected_components
from scipy.sparse import csr_matrix
tag = sys.argv[1] if len(sys.argv) > 1 else 'b3'
RHOS = (0.5, 0.7, 1.0, 1.4, 2.0, 2.8); R = groups.RLOC; rows = []
HAS = {w: any((np.load(f'data/{w}/{im}_target.npz')['region_mask'] > 0).any() for im in IM[:2]) for w in WOMEN}


def tree(P, lam, n):
    """best log10 NFA of a connected subset: components of the graph of links <= rho, every rho."""
    best = (9.0, 0, 0.0)
    if len(P) < 3: return best
    D = np.hypot(P[:, None, 0]-P[None, :, 0], P[:, None, 1]-P[None, :, 1])
    for rho in RHOS:
        nc, lab = connected_components(csr_matrix(D <= rho), directed=False)
        for c in range(nc):
            k = int((lab == c).sum())
            if k < 3: continue
            l = math.log10(n)+((k-2)*math.log(k)-math.lgamma(k+1))/math.log(10)+(k-1)*math.log10(lam*math.pi*rho*rho)+math.log10(len(RHOS)*len(groups.THS))
            if l < best[0]: best = (l, k, rho)
    return best


print('image | centre | class | score k r s mu | nn mm | marks j of disc, M, m | log10 P_mark | tree: log10 NFA, k, rho | c2 image')
for w in WOMEN:
    L = load(tag, w, target=True)
    for im in IM:
        d = L[im]; o, S, geo, px = d['o'], d['S'], d['geo'], d['px']
        zone = o[:, C['dskin']] >= 6.0; g = (S >= -3.0) & zone; gi = np.nonzero(g)[0]
        Z = geo['d'] >= 6.0; q = geo['q']; off = np.array(geo['off'], float)
        Pall = (o[:, :2]-off+0.5)*px; P = Pall[g]
        rg = groups.regions(P, S[g], Z, q, local=True, mu_max=1.0)
        if not rg: continue
        areas = groups.disc_areas(Z, q, tuple(groups.RADII)+(R,)); A = Z.sum()*q*q
        for r in rg:
            mem = gi[r['mem']]; cen = r['cen']; s = r['s']; rr = r['r']
            pm = Pall[mem]; dm = np.hypot(pm[:, None, 0]-pm[None, :, 0], pm[:, None, 1]-pm[None, :, 1]); np.fill_diagonal(dm, np.inf)
            nn = float(np.median(dm.min(1)))
            rad = float(np.hypot(*(pm-cen).T).max())+1e-6
            dz = np.hypot(*(Pall-cen).T); inD = (dz <= rad) & zone; inR = (dz <= R) & zone
            j = int(inD.sum()); k = int((inD & (S >= s)).sum()); M = int(inR.sum()); m = int((inR & (S >= s)).sum())
            lpm = hypergeom.logsf(k-2, M-1, m-1, j-1)/math.log(10)
            iy = int(np.clip(cen[0]/q, 0, Z.shape[0]-1)); ix = int(np.clip(cen[1]/q, 0, Z.shape[1]-1)); aR = max(areas[R][iy, ix], 1.0)
            ns = int((g & (S >= s)).sum()); lam = max(ns/A, m/aR)
            tr = tree(pm, lam, ns)
            # the image's own over-dispersion at (r, s), the group's surroundings left out
            ok = g & (S >= s) & (dz > max(groups.CLEAR, rr)); Pk = Pall[ok]; c2 = np.nan
            if len(Pk) >= 5:
                t = cKDTree(Pk); kk = np.array([len(x)-1 for x in t.query_ball_point(Pk, rr)]); mR = np.array([len(x)-1 for x in t.query_ball_point(Pk, R)])
                yy = np.clip((Pk[:, 0]/q).astype(int), 0, Z.shape[0]-1); xx = np.clip((Pk[:, 1]/q).astype(int), 0, Z.shape[1]-1)
                e = mR*np.minimum(areas[rr][yy, xx]/np.maximum(areas[R][yy, xx], 1.0), 1.0)
                if e.sum() > 0: c2 = kk.sum()/e.sum()-1
            cy = cen[0]/px-0.5+off[0]; cx = cen[1]/px-0.5+off[1]
            tgm = np.load(f'data/{w}/{im}_target.npz'); inreg = bool(tgm['region_mask'][int(np.clip(cy, 0, tgm['region_mask'].shape[0]-1)), int(np.clip(cx, 0, tgm['region_mask'].shape[1]-1))] > 0)
            fp = (d['paint'][mem] == 1).mean()
            cl = 'T' if inreg else ('N' if (d['paint'] < 0).all() else ('P' if fp >= 0.5 else 'U'))
            rows.append((int(w[1:]), IM.index(im), cy, cx, 'TPUN'.index(cl), -r['lp'], r['k'], rr, s, r['mu'], nn, j, M, m, lpm, tr[0], tr[1], tr[2], c2, HAS[w], fp))
            print('%s %-10s | (%4d,%4d) | %s | %6.2f %2d %3.1f %5.1f %5.2f | %4.2f | %3d %3d %3d | %7.2f | %6.2f %2d %3.1f | %5.2f' % (w, im, cy, cx, cl, -r['lp'], r['k'], rr, s, r['mu'], nn, j, M, m, lpm, tr[0], tr[1], tr[2], c2), flush=True)
np.save(f'work/r2/k16_{tag}.npy', np.array(rows, float))
