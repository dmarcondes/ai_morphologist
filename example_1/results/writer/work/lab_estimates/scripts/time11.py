# time11.py [rho] : constellation test of stability on the cached pipeline -> stdout (work/time11.txt).
# Model: a calcification present in the prior exam is in the recent exam at the same place of the breast; between the exams a group is
# displaced as a whole by the positioning (up to TOL_T = 15 mm in the nipple frame) and deformed a little (relative positions kept to rho mm).
# (1) rho from the images: for strong particles (S >= 6) i of a recent image and q of its prior within 15 mm, the shift t = q - i is applied to
#     the other strong recent particles i' within 8 mm of i; residual = distance from i' + t to the nearest other strong prior particle.
#     True correspondences pile up near 0; chance grows like the area. Prints the excess over the chance level (estimated on 2-3 mm).
# (2) for every recent group (score >= 0) with members P_1..P_k: over the shifts t = q - P_i (q = prior particle of score >= -3 within 15 mm),
#     j(t) = 1 + number of other members with a prior particle within rho of P_i' + t;  NFA_match(j) = k m P(Bin(k-1, p) >= j-1),
#     m = prior particles within 15 mm + r of the group, p = (m-1) pi rho^2 / area of that disc inside the breast.
#     Prints per group: k, best j, NFA_match, and whether it is a target; then the error counts of the final rule with
#     "stable when all the k members are matched and NFA_match <= 1" added to the score rule.
import sys, pickle, numpy as np
from scipy.stats import binom
from scipy.spatial import cKDTree
sys.path.insert(0, '/lab_writer/writer/work/lab_estimates/scripts'); sys.path.insert(0, '/lab_writer/writer/work/lab_estimates/scripts'); sys.path.insert(0, '/lab_writer/lab/operators/final')
rho = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0
sys.argv = sys.argv[:1]
from evalreg import evaluate, targets
from detect import C
import tv8
W = tv8.W; R = tv8.R; SA = pickle.load(open('/lab_writer/lab/work/gr7_SA_KsigD.pkl', 'rb')); TOL = 15.0
PT = {}; GRID = {}
for w in W:
    for im in tv8.IM:
        z = np.load(f'/lab_writer/lab/work/gr7/{w}_{im}.npz'); o = z['o']; S, al = SA[(w, im)]; nip, side, px, off, _ = tv8.F[(w, im)]
        g = al & (S >= -3)
        X = ((o[g][:, :2]-off+0.5)*px-nip)*np.array([1, side])
        PT[(w, im)] = (X, S[g], o[g][:, C['dskin']], o[g][:, :2])
        q = float(z['q']); yy, xx = np.nonzero(z['d'] > 0); GRID[(w, im)] = (((np.c_[yy, xx]+0.5)*q-nip)*np.array([1, side]), q*q)

# (1) rho
res = []
for w in W:
    for v in ('CC', 'MLO'):
        Xr, Sr, _, _ = PT[(w, v+'_recent')]; Xp, Sp, _, _ = PT[(w, v+'_prior')]
        Xr = Xr[Sr >= 6]; Xp = Xp[Sp >= 6]
        if len(Xr) < 2 or len(Xp) < 2: continue
        tp = cKDTree(Xp); tr = cKDTree(Xr)
        for i, qs in enumerate(tp.query_ball_point(Xr, TOL)):
            nb = [j for j in tr.query_ball_point(Xr[i], 8.0) if j != i]
            if not nb: continue
            for q in qs:
                t = Xp[q]-Xr[i]; d, idx = tp.query(Xr[nb]+t, k=2)
                res += list(np.where(idx[:, 0] == q, d[:, 1], d[:, 0]))
res = np.array(res); edges = np.arange(0, 3.01, 0.25); h = np.histogram(res, edges)[0]; ar = np.pi*(edges[1:]**2-edges[:-1]**2)
base = h[edges[:-1] >= 2].sum()/ar[edges[:-1] >= 2].sum(); ex = h-base*ar
print('(1) residuals of the other strong particles after the shift: n', len(res))
print('    bin (mm)      ', ' '.join(f'{a:5.2f}' for a in edges[1:]))
print('    count         ', ' '.join(f'{x:5d}' for x in h))
print('    chance        ', ' '.join(f'{x:5.0f}' for x in base*ar))
cum = np.cumsum(np.where(edges[1:] <= 2, ex, 0)); print('    excess, cumulative fraction', ' '.join(f'{x:5.2f}' for x in cum/cum[-1]))


# (2) constellation test
def members(w, im, r):
    X, S, dsk, yx = PT[(w, im)]; ok = np.nonzero((S >= r[4]) & (dsk >= 6))[0]
    d = np.hypot(yx[ok, 0]-r[0], yx[ok, 1]-r[1])*tv8.F[(w, im)][2]
    best = None
    for c in ok[d <= r[3]+1e-6]:                                   # the disc centre is a member within r of the centroid
        mem = ok[np.hypot(*(X[ok]-X[c]).T) <= r[3]]
        e = np.hypot(*(yx[mem].mean(0)-np.array(r[:2])))
        if best is None or e < best[0]: best = (e, mem)
    return best[1] if best is not None and best[0] < 1.0 else None


def match(w, v, r, rho):
    mem = members(w, v+'_recent', r)
    if mem is None: return None
    P = PT[(w, v+'_recent')][0][mem]; Q = PT[(w, v+'_prior')][0]; k = len(P)
    if len(Q) == 0: return k, 0, 9.0, 0
    tq = cKDTree(Q); cen = P.mean(0); rad = TOL+r[3]
    m = len(tq.query_ball_point(cen, rad)); G, a = GRID[(w, v+'_prior')]; area = max(a*(np.hypot(*(G-cen).T) <= rad).sum(), 1.0)
    p = min(1.0, max(m-1, 0)*np.pi*rho*rho/area); best = 0
    for i in range(k):
        for q in tq.query_ball_point(P[i], TOL):
            t = Q[q]-P[i]; d, idx = tq.query(np.delete(P, i, 0)+t, k=2) if len(Q) > 1 else (np.full((k-1, 2), 9.0), np.zeros((k-1, 2), int))
            dd = np.where(idx[:, 0] == q, d[:, 1], d[:, 0]); best = max(best, 1+int((dd <= rho).sum()))
    nfa = k*m*binom.sf(best-2, k-1, p) if best >= 1 else 9.0
    return k, best, float(nfa), m


print(f'(2) constellation test, rho = {rho} mm: recent groups (single-view score >= 0)')
OLD = {}
for w in W:
    for v in ('CC', 'MLO'):
        n, dts = targets(w, v+'_recent')
        for r in R[(w, v+'_recent')]:
            mt = match(w, v, r, rho)
            if mt is None: print('  ', w, v, 'members not recovered', np.round(r[2], 2)); continue
            k, j, nfa, m = mt; ist = any(dts[i][int(round(r[0])), int(round(r[1]))] <= 2 for i in range(n))
            old = (j == k) and nfa <= 1; OLD[(w, v, round(r[0], 1), round(r[1], 1))] = old
            if r[2] >= 0.3 or old:
                print(f'   {w} {v:3s} {"TARGET" if ist else "false "} score {r[2]:5.2f} k {k:2d} s {r[4]:4.1f} | prior particles near {m:3d} | matched {j:2d} | NFA_match {nfa:8.2g} {"| OLD" if old else ""}')


def answers(use):
    ans = {}
    for w in W:
        keep = {v: [r for r in tv8.unstable(w, v, 15) if not (use and OLD.get((w, v, round(r[0], 1), round(r[1], 1)), False))] for v in ('CC', 'MLO')}
        rec, _ = tv8.select(w, 'recent', 20, 0.5, 0.5, A=keep['CC'], B=keep['MLO'])
        for v in ('CC', 'MLO'): ans[(w, v+'_recent')] = [(r[0], r[1], r[2]) for r in rec[v]]
    return ans


for use in (False, True):
    e = evaluate(answers(use), W)
    print(f'constellation rule {"on " if use else "off"}: missed {e["regions_missed"]} false {e["regions_false"]} women missed {len(e["women_missed"])} {e["women_missed"]}'
          f' false women {len(e["women_false"])} {e["women_false"]}')
