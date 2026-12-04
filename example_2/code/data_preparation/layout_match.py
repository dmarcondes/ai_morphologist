#!/usr/bin/env python3
"""Organiser: match the labelled mine layouts of two frames (no image used, only the boxes).

Each frame is a constellation of labelled points: box centres with their class and size. Two frames of the same field
are related, for a drone looking down, by a similarity (scale from the height, rotation from the heading, shift).
match(A, B) searches it by RANSAC: two neighbouring boxes of A and two of B with the same classes give a candidate
similarity, kept only if its scale agrees with the ratio of box sizes; the similarity with most inliers (a box of A
mapped within TOL box-sizes of a free box of B of the same class, one-to-one) wins. Returns the similarity, the inlier
pairs and their residuals."""
import numpy as np
from numba import njit

CLS = {"ap_plastic": 0, "ap_metal": 1, "at_plastic": 2, "at_metal": 3}
TOL = 0.5          # inlier: within TOL x (box size in B) of a box of B of the same class
K_NEAR = 4         # hypotheses from each box and its K_NEAR nearest boxes


def frame_points(boxes, classes):
    b = np.asarray(boxes, float).reshape(-1, 4)
    c = np.array([CLS[str(k)] for k in np.asarray(classes).reshape(-1)], np.int64)
    ctr = np.stack([(b[:, 0] + b[:, 2]) / 2, (b[:, 1] + b[:, 3]) / 2], 1)
    size = np.sqrt((b[:, 2] - b[:, 0] + 1) * (b[:, 3] - b[:, 1] + 1))
    return ctr, c, size


@njit(cache=True)
def _near_pairs(P, k):
    n = P.shape[0]; out = []
    for i in range(n):
        d = np.empty(n)
        for j in range(n): d[j] = (P[i, 0] - P[j, 0]) ** 2 + (P[i, 1] - P[j, 1]) ** 2
        o = np.argsort(d)
        for t in range(1, min(k + 1, n)): out.append((i, o[t]))
    return out


@njit(cache=True)
def _score(PA, cA, PB, cB, sB, s, ca, sa, ty, tx, tol):
    """inliers of the similarity y' = s*(R p) + t, greedy one-to-one by distance."""
    n, m = PA.shape[0], PB.shape[0]
    used = np.zeros(m, np.bool_); cnt = 0; err = 0.0
    for i in range(n):
        y = s * (ca * PA[i, 0] - sa * PA[i, 1]) + ty; x = s * (sa * PA[i, 0] + ca * PA[i, 1]) + tx
        best = -1; bd = 1e18
        for j in range(m):
            if used[j] or cB[j] != cA[i]: continue
            d = np.sqrt((y - PB[j, 0]) ** 2 + (x - PB[j, 1]) ** 2)
            if d < tol * sB[j] and d < bd: bd = d; best = j
        if best >= 0: used[best] = True; cnt += 1; err += bd / sB[best]
    return cnt, err


@njit(cache=True)
def _ransac(PA, cA, PB, cB, sB, pa, pb, s0, slack, tol):
    bc, be = 0, 1e18; bp = np.zeros(4)
    for h in range(len(pa)):
        i, j = pa[h]
        dA = np.sqrt((PA[j, 0] - PA[i, 0]) ** 2 + (PA[j, 1] - PA[i, 1]) ** 2)
        if dA < 1e-6: continue
        aA = np.arctan2(PA[j, 0] - PA[i, 0], PA[j, 1] - PA[i, 1])
        for g in range(len(pb)):
            k, l = pb[g]
            if cA[i] != cB[k] or cA[j] != cB[l]: continue
            dB = np.sqrt((PB[l, 0] - PB[k, 0]) ** 2 + (PB[l, 1] - PB[k, 1]) ** 2)
            s = dB / dA
            if abs(np.log(s / s0)) > slack: continue
            th = np.arctan2(PB[l, 0] - PB[k, 0], PB[l, 1] - PB[k, 1]) - aA
            # rotation in (y, x): y' = ca*y - sa*x ... written so that the angle measured as atan2(dy, dx) adds th
            ca, sa = np.cos(th), -np.sin(th)
            ty = PB[k, 0] - s * (ca * PA[i, 0] - sa * PA[i, 1]); tx = PB[k, 1] - s * (sa * PA[i, 0] + ca * PA[i, 1])
            c, e = _score(PA, cA, PB, cB, sB, s, ca, sa, ty, tx, tol)
            if c > bc or (c == bc and e < be): bc, be = c, e; bp[0] = s; bp[1] = th; bp[2] = ty; bp[3] = tx
    return bc, be, bp


def match(A, B, slack=0.35):
    """A, B: (ctr, cls, size). Returns (inliers, mean residual in box sizes, (s, theta, ty, tx))."""
    PA, cA, sA = A; PB, cB, sB = B
    if len(PA) < 2 or len(PB) < 2: return 0, None, None
    s0 = np.median(sB) / np.median(sA)
    pa = _near_pairs(PA, K_NEAR); pb = _near_pairs(PB, K_NEAR)
    c, e, p = _ransac(PA, cA, PB, cB, sB, pa, pb, s0, slack, TOL)
    return int(c), (e / c if c else None), tuple(p)


def apply(p, P):
    s, th, ty, tx = p; ca, sa = np.cos(th), -np.sin(th)
    P = np.asarray(P, float)
    return np.stack([s * (ca * P[:, 0] - sa * P[:, 1]) + ty, s * (sa * P[:, 0] + ca * P[:, 1]) + tx], 1)
