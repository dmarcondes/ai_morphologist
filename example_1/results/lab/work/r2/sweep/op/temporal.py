"""Time: is a group of the recent exam already in the prior exam?

Frame. The two exams of a view are compared in the nipple frame: chest side = the vertical border of the image with
more breast; nipple = centre of the breast points farthest from the chest border (within 1 mm of the maximal depth);
coordinates = (y - y_nipple, depth from the nipple), in mm. Measured on stable calcium (work/scripts/time8.py) the frame
carries a point from one exam to the other with a median error of about 6 mm, 84 % within 15 mm.

Stability. The prior exam was read as normal or benign: every group it holds is benign. A recent group is stable when
the prior image of the same view holds, within TOL_T of the same place, a group at least as significant (score_prior >=
score_recent): nothing has been added to it since an exam in which it was not suspicious. A stable group is not an
answer. New and increasing groups (no prior group there, or a less significant one) are kept.

Constellation. Between two exams a group is displaced as a whole by the positioning (by at most TOL_T in the nipple
frame) and deformed a little by the compression (relative positions kept to RHO). A recent group of k members is OLD
when one shift t, |t| <= TOL_T, sends every member to within RHO of a different particle of the prior image, and this is
not chance: with the m prior particles of B = D(centroid, TOL_T + 3 r_g + RHO) (r_g = radius of the group about its
centroid) independent and uniform on the breast part of B, of area A, the expected number of (member, prior particle)
anchors under which j - 1 other members are matched one-to-one is at most
    NFA_match(j) = k m P(Bin(m - 1, (k - 1) pi RHO^2 / A) >= j - 1)
(the j - 1 matched particles are distinct and lie in the union of k - 1 discs of radius RHO). An old group has not
INCREASED when the mean difference dS of the scores of its members and of their matched prior particles is not
significantly positive: z = dS sqrt(k) / SD_S < Z_INC, SD_S = spread of the score of one calcification between two
exams (work/scripts/time14.py, from the images). An old group that has not increased is stable: not an answer."""
import numpy as np
from scipy.optimize import linear_sum_assignment
from scipy.stats import binom

TOL_T = 15.0   # mm: "the same place" in two exams (= groups.SUP, the distance under which two groups are one region)
RHO = 1.0      # mm: deformation of a group between two exams (residual of matched calcifications after the shift)
SD_S = 3.9     # spread of the score difference of one calcification between two exams (1.4826 MAD, work/scripts/time14.py)
Z_INC = 1.645  # one-sided 5 % level of the test of increase


def nipple(M, q):
    """M: breast mask on a grid of pitch q (mm). Returns the nipple estimate (y, x) in mm and the side (+1 if chest at x=0)."""
    left = M[:, :3].sum() >= M[:, -3:].sum()
    xs = np.arange(M.shape[1]); depth = xs if left else (M.shape[1]-1-xs)
    D = np.where(M, depth[None, :], -1)
    dmax = D.max(); ys, xs_ = np.nonzero(D >= dmax-max(1, int(round(1.0/q))))
    return np.array([(ys.mean()+0.5)*q, (xs_.mean()+0.5)*q]), (1 if left else -1)


def frame(geo, px):
    """function (cy, cx) in pixels of the image -> nipple-frame coordinates (mm)."""
    M = geo['d'] > 0
    if not M.any(): return None
    nip, side = nipple(M, geo['q']); off = np.array(geo['off'], float)
    return lambda cy, cx: ((np.array([cy, cx])-off+0.5)*px-nip)*np.array([1.0, side])


def points(geo, px, YX):
    """(n, 2) pixel coordinates of the image -> nipple-frame coordinates (mm)."""
    nip, side = nipple(geo['d'] > 0, geo['q'])
    return ((np.asarray(YX, float).reshape(-1, 2)-np.array(geo['off'], float)+0.5)*px-nip)*np.array([1.0, side])


def stable(reg, f_recent, prior_regs, f_prior, tol=TOL_T):
    """True when a prior region within tol (nipple frame) scores at least as much as the recent region reg."""
    if f_recent is None or f_prior is None: return False
    p = f_recent(reg['cy'], reg['cx'])
    return any(q['score'] >= reg['score'] and np.hypot(*(p-f_prior(q['cy'], q['cx']))) <= tol for q in prior_regs)


def breast_points(geo):
    """cells of the breast grid in the nipple frame (mm), and the area of a cell (mm2)."""
    M = geo['d'] > 0; q = geo['q']; nip, side = nipple(M, q); yy, xx = np.nonzero(M)
    return ((np.c_[yy, xx]+0.5)*q-nip)*np.array([1.0, side]), q*q


def constellation(P, SP, Q, SQ, G, cell, tol=TOL_T, rho=RHO):
    """P (k, 2), SP: members of a recent group and their scores; Q (m, 2), SQ: particles of the prior image; G, cell:
    breast_points of the prior image; all in nipple frames (mm). Returns (j, NFA_match(j), dS): the largest number of
    members matched one-to-one under one shift, its NFA, and the mean score difference (recent - prior) of the matched
    pairs of the best such shift (smallest total residual)."""
    k = len(P); c = P.mean(0); rg = float(np.hypot(*(P-c).T).max()); R = tol+3*rg+rho
    near = np.hypot(*(Q-c).T) <= R if len(Q) else np.zeros(0, bool)
    Q = Q[near]; SQ = SQ[near]; m = len(Q)
    if m == 0 or k == 0: return 0, np.inf, 0.0
    A = max(cell*(np.hypot(*(G-c).T) <= R).sum(), np.pi*rho*rho)
    best = (0, np.inf, 0.0)
    for i in range(k):
        for q in np.nonzero(np.hypot(*(Q-P[i]).T) <= tol)[0]:
            D = np.hypot(P[:, None, 0]+(Q[q, 0]-P[i, 0])-Q[None, :, 0], P[:, None, 1]+(Q[q, 1]-P[i, 1])-Q[None, :, 1])
            cost = np.where(D <= rho, D, 1e3); rr, cc = linear_sum_assignment(cost); ok = cost[rr, cc] < 1e3
            j = int(ok.sum()); e = float(cost[rr, cc][ok].sum())
            if j > best[0] or (j == best[0] and e < best[1]): best = (j, e, float((SP[rr[ok]]-SQ[cc[ok]]).mean()))
    j = best[0]
    if j == 0: return 0, np.inf, 0.0
    nfa = k*m*binom.sf(j-2, m-1, min(1.0, (k-1)*np.pi*rho*rho/A)) if m > 1 else (k*m if j <= 1 else 0.0)
    return j, float(nfa), best[2]


def old(P, SP, Q, SQ, G, cell):
    """True when the group is in the prior exam (all members matched, NFA_match <= 1) and has not increased."""
    k = len(P)
    if k == 0: return False
    j, nfa, dS = constellation(P, SP, Q, SQ, G, cell)
    return j == k and nfa <= 1.0 and dS*np.sqrt(k)/SD_S < Z_INC
