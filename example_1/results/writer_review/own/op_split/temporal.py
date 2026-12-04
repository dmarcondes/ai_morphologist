"""Time: is a group of the recent exam already in the prior exam?

Frame. The two exams of a view are compared in the nipple frame: chest side = the vertical border of the image with
more breast; nipple = apex of the most prominent bulge of the breast silhouette (nipple()); coordinates = (y - y_nipple,
depth from the nipple), in mm.

Registration (register, register_exams). The two exams of a view are registered on their own objects: rotation about the
nipple (|angle| <= A_MAX) and shift (<= T_MAX per coordinate); landmarks = objects thinned to a hard core of 2 RES at
three score levels; a landmark has a counterpart when a prior landmark lies within RES;
NFA_reg = 3 N_T P(Bin(n_r, p) >= m), p = the share of the prior breast covered by the discs of radius RES about the prior
landmarks. NFA_reg is an index, not a proved bound (the report, section on the registration): its false rate is measured.

Where the exams register (NFA_reg <= EPS_GROUP), Pair.unchanged(): a recent group is not an answer when it was there and
shows no more new objects than lost ones (P_e <= ALPHA_E and P_c > 1/2). "It was there" is tested against "the prior
traces are placed independently of the members" by two statistics, each at the level ALPHA_E / 2: the number of distinct
prior traces at the places of the members, and "every member lies inside the extent of a prior body" (Pair.group).
Pair.new_bodies(): under NFA_reg <= EPS_NEW a body >= A_NEW with no trace within T_MAX, not lucent-centred, is new.

Where the exams do not register, the two rules of the nipple frames:
Stability (stable). A recent group is stable when the prior image of the same view holds, within TOL_T of the same place
in the nipple frame, a group at least as significant (score_prior >= score_recent). A stable group is not an answer.
Constellation (old). A recent group of k members is OLD when one shift t, |t| <= TOL_T, sends every member to within RHO
of a different object of the prior image, and this is not chance: with the m prior objects of B = D(centroid, TOL_T +
3 r_g + RHO) (r_g = radius of the group about its centroid) independent and uniform on the breast part of B, of area A,
the expected number of (member, prior object) anchors under which j - 1 other members are matched one-to-one is at most
    NFA_match(j) = k m P(Bin(m - 1, (k - 1) pi RHO^2 / A) >= j - 1)
(the j - 1 matched objects are distinct and lie in the union of k - 1 discs of radius RHO). An old group has not
INCREASED when the mean difference dS of the scores of its members and of their matched prior objects is not
significantly positive: z = dS sqrt(k) / SD_S < Z_INC. An old group that has not increased is not an answer."""
import numpy as np
from scipy.optimize import linear_sum_assignment
from scipy.stats import binom
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import maximum_bipartite_matching

TOL_T = 15.0   # mm: "the same place" in two exams (= groups.SUP, the distance under which two groups are one region)
RHO = 1.0      # mm: deformation of a group between two exams (residual of matched calcifications after the shift)
SD_S = 3.9     # spread of the score difference of one calcification between two exams (1.4826 MAD, work/scripts/time14.py)
Z_INC = 1.645  # one-sided 5 % level of the test of increase


def nipple(M, q, full=False):
    """M: breast mask on a grid of pitch q (mm). The nipple is the apex of the most prominent bulge of the silhouette:
    d(y) = depth of the breast at row y (distance of its farthest point from the chest border), R(y) = the highest level
    from which row y is reached from the first or the last row of the breast without going below it (reconstruction of d
    from its two ends); prominence p(y) = d(y) - R(y). The apex is the centre of the rows within 1 mm of the maximal
    depth of the bulge that holds max p. A silhouette that only deepens towards an end of the image (axilla, a breast
    cut by the field) has no prominence there. Returns the nipple (y, x) in mm, the side (+1 if chest at x = 0), and
    with full=True the prominence (mm) and the rows of the bulge."""
    left = M[:, :3].sum() >= M[:, -3:].sum()
    xs = np.arange(M.shape[1]); depth = (xs+1) if left else (M.shape[1]-xs)
    d = np.where(M, depth[None, :], 0).max(1).astype(float)*q
    rows = np.nonzero(d > 0)[0]
    if len(rows) == 0:
        return (np.zeros(2), 1, 0.0, '') if full else (np.zeros(2), 1)
    y0, y1 = rows[0], rows[-1]+1; dd = d[y0:y1]
    R = np.maximum(np.minimum.accumulate(dd), np.minimum.accumulate(dd[::-1])[::-1])
    p = dd-R; ya = int(np.argmax(p)); prom = float(p[ya])
    if prom <= 0:                                             # no bulge: the deepest row
        ya = int(np.argmax(dd)); lo = hi = ya
    else:                                                     # the bulge: rows around ya with d > R(ya)
        lo = ya
        while lo > 0 and dd[lo-1] > R[ya]: lo -= 1
        hi = ya
        while hi < len(dd)-1 and dd[hi+1] > R[ya]: hi += 1
    seg = np.arange(lo, hi+1); top = seg[dd[seg] >= dd[seg].max()-1.0]
    yn = top.mean()+y0; dn = dd[top].mean()
    xn = (dn-q/2) if left else (M.shape[1]*q-dn+q/2)
    nip = np.array([(yn+0.5)*q, xn]); side = 1 if left else -1
    if full: return nip, side, prom, f'bulge rows {(lo+y0)*q:.0f}-{(hi+y0)*q:.0f} mm of {y0*q:.0f}-{y1*q:.0f}'
    return nip, side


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


def object_points(geo):
    """cells of the breast grid where an object can lie (at least the skin band and one structuring element from the breast
    edge: detect.grains), in the nipple frame (mm), and the area of a cell (mm2)."""
    from detect import MARGIN_MM, W_SE, GRID
    q = geo['q']; nip, side = nipple(geo['d'] > 0, q); yy, xx = np.nonzero(geo['d'] >= MARGIN_MM+W_SE*q/GRID)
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


# ---- registration of the two exams of a view on their common objects (K8) ----
RES = 2.0        # mm: two objects are the same when they fall within RES after the common displacement (residual of matched pairs, k9_measure.py)
T_MAX = 15.0     # mm: largest shift of the nipple frame searched, per coordinate (= TOL_T)
A_MAX = 20       # degrees: largest rotation about the nipple searched (measured: up to 15)
R_LOC = 20.0     # mm: the neighbourhood of the local nulls (= groups.RLOC)


def _rot(P, al):
    c, s = np.cos(al), np.sin(al)
    return np.c_[c*P[:, 0]+s*P[:, 1], -s*P[:, 0]+c*P[:, 1]]


def register(Pr, Pq, area, res=RES):
    """Pr, Pq: landmarks of the recent and of the prior image in their nipple frames (mm), each thinned to a hard core of
    2 res; area: of the prior breast (mm2). Searches the rotation alpha about the nipple (1 degree steps, |alpha| <= A_MAX)
    and the shift t (|t_y|, |t_x| <= T_MAX) under which the largest number m of recent landmarks have a prior landmark within
    res; ties: the smallest total residual. Index of the match: under one displacement, a recent landmark placed uniformly
    in the prior breast has a counterpart with probability p = n_q pi res^2 / area (the discs of radius res about the prior
    landmarks are disjoint), and N_T = (2 T_MAX / res)^2 (2 A_MAX + 1) displacements are counted:
        NFA_reg(m) = N_T P(Bin(n_r, p) >= m).
    Returns dict(m, nfa, alpha, t) (t refined: median displacement of the matched pairs) or None when nothing matches."""
    from scipy import ndimage as ndi
    nr, nq = len(Pr), len(Pq)
    if nr == 0 or nq == 0: return None
    best = None; nb_ = int(2*T_MAX)
    for a in range(-A_MAX, A_MAX+1):
        al = np.deg2rad(a); Q = _rot(Pq, al)
        dy = Pr[:, None, 0]-Q[None, :, 0]; dx = Pr[:, None, 1]-Q[None, :, 1]; ok = (np.abs(dy) < T_MAX) & (np.abs(dx) < T_MAX)
        if not ok.any(): continue
        H = np.zeros((nb_, nb_)); np.add.at(H, (np.floor(dy[ok]+T_MAX).astype(int), np.floor(dx[ok]+T_MAX).astype(int)), 1)
        H = ndi.uniform_filter(H, 3, mode='constant'); k = np.unravel_index(np.argmax(H), H.shape)
        t = np.array([k[0]+0.5-T_MAX, k[1]+0.5-T_MAX]); D = np.hypot(dy-t[0], dx-t[1]); i, j = np.nonzero(D <= res)
        if len(i) == 0: continue
        t = t+np.array([np.median(dy[i, j]-t[0]), np.median(dx[i, j]-t[1])])      # the shift refined on the matched pairs
        d = np.hypot(dy-t[0], dx-t[1]).min(1); m = int((d <= res).sum()); e = float(d[d <= res].sum())
        if best is None or m > best[0] or (m == best[0] and e < best[1]): best = (m, e, a, t)
    if best is None or best[0] == 0: return None
    m, e, a, t = best; al = np.deg2rad(a)
    p = min(1.0, nq*np.pi*res*res/max(area, 1.0)); nt = (2*T_MAX/res)**2*(2*A_MAX+1)
    return dict(m=m, nfa=float(nt*binom.sf(m-1, nr, p)), alpha=al, t=t)


def carry(P, reg):
    """prior points (nipple frame of the prior) -> nipple frame of the recent image under the registration reg."""
    return _rot(np.asarray(P, float).reshape(-1, 2), reg['alpha'])+reg['t']


def breast_area(geo):
    return float((geo['d'] > 0).sum())*geo['q']**2


# ---- the objects of the two exams of a view: places, landmarks, what was there and what is new (K8, K9, K10) ----
LEVELS = (float(np.log(7.0)), 0.0, -1.5)   # scores of the objects used as landmarks: the answers, and two lower levels (NFA multiplied by 3)
S_TRACE = -3.0     # an object of the other exam at the same place, down to the lowest score of the group tests, is a trace of the object
ALPHA_E = 0.01     # level of the test "the group was there" (two statistics, each at ALPHA_E / 2)
A_NEW = 1.0        # mm2: bodies tested as new (false-new rate of the smaller ones measured 2/10 and 2/12 under strict registration, k10_new.py)
FAC = 3.0          # two bodies are of like size when their areas are within this factor (spread of the area of one body between exams, k9_size.py)
EPS_GROUP = 1.0    # NFA of the registration under which the group rule is applied (a false registration leaves a group "new": no answer is lost)
EPS_NEW = 0.01     # ... and under which a body can be called new (a false or loose registration makes false new bodies, k10_new.py)
Q_NEW = 1.5/65     # false-new rate of a body >= A_NEW under strict registration: 1 of 64 (forward outside target regions and reversed), (k + 1/2)/(n + 1)


def places(o, ib, T, geo, px):
    """the place of each object: its seed, or the centre of the extent of its main body (the brightest pixel of a flat
    body moves by its diameter between two exams). Returns dict(c (px), P (nipple frame, mm), rad (mm: radius of the disc
    of the area of the filled extent; 0 without body), A (mm2), lc (lucent-centred))."""
    from body import B
    c = np.asarray(o[:, :2], float).copy(); A = np.zeros(len(o)); lc = np.zeros(len(o), bool); hb = ib >= 0
    if hb.any():
        t = T[ib[hb]]; c[hb] = np.c_[0.5*(t[:, B['ey0']]+t[:, B['ey1']]), 0.5*(t[:, B['ex0']]+t[:, B['ex1']])]
        A[hb] = t[:, B['Aef']]*px*px; lc[hb] = t[:, B['lc']] > 0
    P = points(geo, px, c) if len(o) and (geo['d'] > 0).any() else np.zeros((0, 2))
    return dict(c=c, P=P, rad=np.sqrt(A/np.pi), A=A, lc=lc)


def thin(P, S, d=2*RES):
    """landmarks: by decreasing score an object is kept when no kept object is within d: a cluster is one landmark, and
    a landmark has at most one counterpart within RES."""
    keep = []
    for i in np.argsort(-S, kind='stable'):
        if all((P[i, 0]-P[j, 0])**2+(P[i, 1]-P[j, 1])**2 >= d*d for j in keep): keep.append(i)
    return P[np.array(keep, int)] if keep else P[:0]


def register_exams(Pr, Sr, Pq, Sq, area):
    """registration of smallest NFA over the levels of the landmarks (NFA multiplied by their number), or None."""
    best = None
    for lv in LEVELS:
        a = Sr >= lv; b = Sq >= lv
        if not a.any() or not b.any(): continue
        r = register(thin(Pr[a], Sr[a]), thin(Pq[b], Sq[b]), area)
        if r is None: continue
        r['nfa'] *= len(LEVELS); r['level'] = lv
        if best is None or r['nfa'] < best['nfa']: best = r
    return best


def inside(P, geo):
    """nipple-frame points (mm) of an image: inside its breast?"""
    M = geo['d'] > 0; q = geo['q']; nip, side = nipple(M, q)
    g = np.floor((P*np.array([1.0, side])+nip)/q).astype(int)
    ok = (g[:, 0] >= 0) & (g[:, 0] < M.shape[0]) & (g[:, 1] >= 0) & (g[:, 1] < M.shape[1])
    out = np.zeros(len(P), bool); out[ok] = M[g[ok, 0], g[ok, 1]]
    return out


def occupied(Pa, ra, Pb, rb):
    """per object of a: an object of b is at its place (distance of the places, less the larger radius, within RES)."""
    if len(Pa) == 0 or len(Pb) == 0: return np.zeros(len(Pa), bool)
    D = np.hypot(Pa[:, None, 0]-Pb[None, :, 0], Pa[:, None, 1]-Pb[None, :, 1])-np.maximum(ra[:, None], rb[None, :])
    return (D <= RES).any(1)


def matched(Pa, ra, Pb, rb):
    """per object of a: it has its own object of b (one object is not two). An object of a lying inside the extent of a body
    of b (distance of the places <= r_b) is a part of that body; the others are paired one-to-one (maximum matching) with the
    objects of b at their place (distance of the places, less the larger radius, within RES)."""
    out = np.zeros(len(Pa), bool)
    if len(Pa) == 0 or len(Pb) == 0: return out
    D = np.hypot(Pa[:, None, 0]-Pb[None, :, 0], Pa[:, None, 1]-Pb[None, :, 1])
    out = ((D <= rb[None, :]) & (rb[None, :] > 0)).any(1)
    E = (D-np.maximum(ra[:, None], rb[None, :]) <= RES) & ~out[:, None]
    if E.any():
        m = maximum_bipartite_matching(csr_matrix(E), perm_type='column')
        out = out | (m >= 0)
    return out


def _distinct(Pa, ra, Pb, rb):
    """the largest number of objects of a that can be paired with distinct objects of b at their place (distance of the
    places, less the larger radius, within RES): the size of a maximum matching."""
    if len(Pa) == 0 or len(Pb) == 0: return 0
    D = np.hypot(Pa[:, None, 0]-Pb[None, :, 0], Pa[:, None, 1]-Pb[None, :, 1])
    E = D-np.maximum(ra[:, None], rb[None, :]) <= RES
    if not E.any(): return 0
    return int((maximum_bipartite_matching(csr_matrix(E), perm_type='column') >= 0).sum())


def _esym_min(q, n):
    """min over 1 <= j <= n of e_j(q), capped at 1; e_j = the j-th elementary symmetric polynomial of the q_i."""
    if n < 1: return 1.0
    e = np.zeros(len(q)+1); e[0] = 1.0
    for x in q: e[1:] = e[1:]+e[:-1]*x
    return float(min(1.0, e[1:n+1].min()))


class Pair:
    """the recent (R) and the prior (Q) image of one view under their registration reg: R, Q = dict(P, rad, A, lc, S, geo)."""
    def __init__(self, R, Q, reg):
        self.R, self.Q, self.reg = R, Q, reg
        self.Pq = carry(Q['P'], reg)                                  # prior objects in the recent frame
        self.inR = inside(_rot(R['P']-reg['t'], -reg['alpha']), Q['geo'])   # recent objects whose place is in the prior breast
        self.inQ = inside(self.Pq, R['geo'])
        tq = Q['S'] >= S_TRACE
        self.oldR = occupied(R['P'], R['rad'], self.Pq[tq], Q['rad'][tq])   # the place of the recent object was occupied (new_bodies)
        self.GQ, self.cellQ = object_points(Q['geo'])                 # where a prior trace can lie
        self.areaQ = max(self.cellQ*len(self.GQ), 1.0)

    def group(self, c, r, s):
        """the group of the recent image in the disc D(c, r) (nipple frame of the recent, mm) at the threshold s.
        Its k members are the recent objects of D of score >= s whose place lies in the prior breast; the prior traces are
        the prior objects of score >= S_TRACE.
        was there: against the hypothesis "the prior traces are placed independently of the members, with their own density",
            two statistics, each at the level ALPHA_E / 2.
            (A) nu = the largest number of members that have distinct prior traces at their places (maximum matching). The
                expected number of prior traces at the place of member i is q_i = (pi / area) sum_j (RES + max(r_i, r_j))^2
                (area: where an object can lie; the larger of the value over the prior breast and of the value within
                R_LOC of c), and
                P(nu >= n) <= min_{j <= n} e_j(q) =: P_A.
            (B) every member lies inside the extent of a prior body (within r_j of its centre): the members are parts of
                bodies that were there. A given member does with probability at most the share of the area covered by the
                extents of the prior bodies (the larger of the share in the prior breast and within R_LOC of c) =: P_B.
            P_e = min(1, 2 min(P_A, P_B)).
        changed: a member is OLD when it has its own trace in the prior exam (matched: inside the extent of a prior body,
            or paired one to one), NEW otherwise; the prior objects (score >= s) of D without their own recent trace are GONE.
            Under "nothing changed" the two exams are exchangeable: an object of D without its trace in the other exam is of
            the recent exam with the probability pi measured in the same way on the rest of the pair,
            P_c = P(Bin(n_new + n_gone, pi) >= n_new).
        Returns dict(k, n_old, pe, n_new, n_gone, pi, pc, nu, pa, pb)."""
        R, Q = self.R, self.Q
        dR = np.hypot(R['P'][:, 0]-c[0], R['P'][:, 1]-c[1]) <= r; dQ = np.hypot(self.Pq[:, 0]-c[0], self.Pq[:, 1]-c[1]) <= r
        sR = (R['S'] >= s) & self.inR; sQ = (Q['S'] >= s) & self.inQ
        tr = R['S'] >= S_TRACE; tq = Q['S'] >= S_TRACE
        oldR = np.zeros(len(sR), bool); oldQ = np.zeros(len(sQ), bool)
        for a in (dR & sR, ~dR & sR): oldR[a] = matched(R['P'][a], R['rad'][a], self.Pq[tq], Q['rad'][tq])
        for a in (dQ & sQ, ~dQ & sQ): oldQ[a] = matched(self.Pq[a], Q['rad'][a], R['P'][tr], R['rad'][tr])
        mem = dR & sR; k = int(mem.sum()); n_old = int((mem & oldR).sum()); n_new = k-n_old
        n_gone = int((dQ & sQ & ~oldQ).sum())
        Pt = self.Pq[tq]; rt = Q['rad'][tq]; near = np.hypot(Pt[:, 0]-c[0], Pt[:, 1]-c[1]) <= R_LOC
        cq = _rot(np.asarray(c, float).reshape(1, 2)-self.reg['t'], -self.reg['alpha'])[0]
        a_loc = self.cellQ*(np.hypot(self.GQ[:, 0]-cq[0], self.GQ[:, 1]-cq[1]) <= R_LOC).sum()
        pe, nu, pa, pb = 1.0, 0, 1.0, 1.0
        if k and len(Pt):
            Pm = R['P'][mem]; rm = R['rad'][mem]
            reach = (RES+np.maximum(rm[:, None], rt[None, :]))**2                       # (member, trace)
            q = np.pi*np.maximum(reach.sum(1)/self.areaQ, reach[:, near].sum(1)/a_loc if a_loc > 0 else 0.0)
            nu = _distinct(Pm, rm, Pt, rt); pa = _esym_min(q, nu)
            D = np.hypot(Pm[:, None, 0]-Pt[None, :, 0], Pm[:, None, 1]-Pt[None, :, 1])
            if ((D <= rt[None, :]) & (rt[None, :] > 0)).any(1).all():
                pb = float(min(1.0, np.pi*max((rt**2).sum()/self.areaQ, (rt[near]**2).sum()/a_loc if a_loc > 0 else 0.0)))
            pe = min(1.0, min(10*pa, pb/0.9))      # REVIEWER VARIANT: level 0.001 to A, 0.009 to B (not the writer's rule)
        uR = int((sR & ~dR & ~oldR).sum()); uQ = int((sQ & ~dQ & ~oldQ).sum()); pi = (uR+0.5)/(uR+uQ+1.0)
        pc = float(binom.sf(n_new-1, n_new+n_gone, pi)) if n_new > 0 else 1.0
        return dict(k=k, n_old=n_old, pe=pe, n_new=n_new, n_gone=n_gone, pi=pi, pc=pc, nu=nu, pa=pa, pb=pb)

    def unchanged(self, c, r, s):
        """the group was there (P_e <= ALPHA_E) and shows no more new objects than lost ones (P_c > 1/2: an even-odds
        decision, not a test)."""
        g = self.group(c, r, s)
        return g['pe'] <= ALPHA_E and g['pc'] > 0.5, g

    def new_bodies(self, smin):
        """K10. Recent objects (score >= smin) with a body of A_NEW or more, whose place lies in the prior breast, that are
        new: (i) no trace at their place in the prior exam; (ii) no body of like size within T_MAX in the prior exam, not
        counting those that are at the place of another recent body of their size (one body is not two); and that are not
        lucent-centred (K5: a closed rim around a lucent centre). Returns (indices, number of bodies tested)."""
        R, Q = self.R, self.Q; lf = np.log(FAC)
        test = (R['S'] >= smin) & (R['A'] >= A_NEW) & self.inR
        bq = np.nonzero((Q['S'] >= S_TRACE) & (Q['A'] > 0))[0]; br = (R['S'] >= S_TRACE) & (R['A'] > 0)
        out = []
        for i in np.nonzero(test & ~self.oldR & ~R['lc'])[0]:
            new = True
            for j in bq:
                if abs(np.log(Q['A'][j]/R['A'][i])) > lf or np.hypot(*(self.Pq[j]-R['P'][i])) > T_MAX: continue
                c = br & (np.abs(np.log(np.maximum(R['A'], 1e-9)/Q['A'][j])) <= lf); c[i] = False
                if not occupied(self.Pq[j:j+1], Q['rad'][j:j+1], R['P'][c], R['rad'][c])[0]: new = False; break
            if new: out.append(int(i))
        return out, int(test.sum())
