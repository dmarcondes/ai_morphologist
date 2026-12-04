# time14.py : the score of one calcification in two exams -> work/time14.txt.
# Identified calcifications: triples of individually significant particles (S >= ln 12, a particle and its two nearest such neighbours
# within 8 mm) of one exam, all three matched one-to-one in the other exam by temporal.constellation with NFA_match <= 1.
# Both directions (source = recent, source = prior). Prints, per woman and view, the pair differences S_recent - S_prior, and the pooled
# distribution: median, quartiles, 1.4826 MAD; separately for triples inside target regions (recent frame) and elsewhere.
import sys, io, contextlib, numpy as np
from scipy.spatial import cKDTree
from scipy.optimize import linear_sum_assignment
sys.path.insert(0, '/lab_writer/writer/work/lab_estimates/scripts'); sys.path.insert(0, '/lab_writer/writer/work/lab_estimates/scripts'); sys.path.insert(0, '/lab_writer/lab/operators/final')
sys.argv = sys.argv[:1]
with contextlib.redirect_stdout(io.StringIO()):
    import time11 as T
import temporal
PT = T.PT; GRID = T.GRID; W = T.W; LN12 = float(np.log(12))


def pairs(P, SP, Q, SQ, tol=15.0, rho=1.0):
    best = None
    for i in range(len(P)):
        for q in np.nonzero(np.hypot(*(Q-P[i]).T) <= tol)[0]:
            D = np.hypot(P[:, None, 0]+(Q[q, 0]-P[i, 0])-Q[None, :, 0], P[:, None, 1]+(Q[q, 1]-P[i, 1])-Q[None, :, 1])
            cost = np.where(D <= rho, D, 1e3); rr, cc = linear_sum_assignment(cost); ok = cost[rr, cc] < 1e3
            if ok.sum() == len(P) and (best is None or cost[rr, cc].sum() < best[0]): best = (cost[rr, cc].sum(), rr, cc)
    return best


allp = {}
for w in W:
    for v in ('CC', 'MLO'):
        tg = np.load(f'/lab_writer/data/{w}/{v}_recent_target.npz')['region_mask'] > 0
        for a, b, sgn in ((v+'_recent', v+'_prior', 1), (v+'_prior', v+'_recent', -1)):
            Xa, Sa, _, ya = PT[(w, a)]; Xb, Sb, _, yb = PT[(w, b)]; G, cell = GRID[(w, b)]
            st = np.nonzero(Sa >= LN12)[0]
            if len(st) < 3 or len(Xb) < 3: continue
            tr = cKDTree(Xa[st]); seen = set()
            for i in st:
                d, nb = tr.query(Xa[i], k=3)
                if d[2] > 8.0: continue
                tri = tuple(sorted(st[nb]))
                if tri in seen: continue
                seen.add(tri); idx = list(tri)
                j, nfa, dS = temporal.constellation(Xa[idx], Sa[idx], Xb, Sb, G, cell)
                if not (j == 3 and nfa <= 1): continue
                _, rr, cc = pairs(Xa[idx], Sa[idx], Xb, Sb)
                for r_, c_ in zip(rr, cc):
                    ir, ip = (idx[r_], c_) if sgn == 1 else (c_, idx[r_])
                    yr = PT[(w, v+'_recent')][3][ir]; inT = bool(tg[int(round(yr[0])), int(round(yr[1]))])
                    allp[(w, v, int(ir), int(ip))] = (PT[(w, v+'_recent')][1][ir], PT[(w, v+'_prior')][1][ip], inT)
K = sorted(allp); d = np.array([allp[k][0]-allp[k][1] for k in K]); inT = np.array([allp[k][2] for k in K])
for w in W:
    for v in ('CC', 'MLO'):
        s = [f'{allp[k][0]:.1f}/{allp[k][1]:.1f}{"T" if allp[k][2] else ""}' for k in K if k[0] == w and k[1] == v]
        if s: print(w, v, 'recent/prior:', ' '.join(s))
for name, s in (('all', np.ones(len(d), bool)), ('inside target regions', inT), ('elsewhere', ~inT)):
    x = d[s]
    if len(x): print(f'{name}: pairs {len(x)} | S_recent - S_prior: median {np.median(x):.2f} quartiles {np.percentile(x, 25):.2f} {np.percentile(x, 75):.2f}'
                     f' | 1.4826 MAD about the median {1.4826*np.median(np.abs(x-np.median(x))):.2f} | 1.4826 median|x| {1.4826*np.median(np.abs(x)):.2f}')
