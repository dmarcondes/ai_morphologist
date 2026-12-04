# E_const_sigma.py (evidence referee): sigma_S = 3.9 (report 2.9, time14.py, temporal.SD_S).
# Re-implements time14.py (same PT/GRID as time11.py, temporal.constellation from an identical copy of operators/final) and keeps, for every
# pair (recent particle, prior particle), the triples that produced it. Then: are the 87 pairs one-to-one? sigma after removing duplicates
# (several rules), inside / outside targets, about the median and about 0, bootstrap over women. Reads only; prints.
import sys, pickle, numpy as np
from collections import defaultdict
from scipy.spatial import cKDTree
from scipy.optimize import linear_sum_assignment
LAB = '/lab'
sys.path.insert(0, '/tmp/reviewE/constants/run/work/lab'); sys.path.insert(0, '/tmp/reviewE/constants/run/operators/final')
from geom import nipple
import temporal
SA = pickle.load(open(f'{LAB}/work/gr7_SA_KsigD.pkl', 'rb')); W = [f'w{i:02d}' for i in range(1, 39)]; LN12 = float(np.log(12))
PT = {}; GRID = {}
for w in W:
    for im in ('CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior'):
        z = np.load(f'{LAB}/work/gr7/{w}_{im}.npz'); o = z['o']; S, al = SA[(w, im)]; q = float(z['q']); px = float(z['px']); off = z['off'].astype(float)
        nip, side = nipple(z['d'] > 0, q); g = al & (S >= -3)
        PT[(w, im)] = (((o[g][:, :2]-off+0.5)*px-nip)*np.array([1, side]), S[g], o[g][:, 8], o[g][:, :2])
        yy, xx = np.nonzero(z['d'] > 0); GRID[(w, im)] = (((np.c_[yy, xx]+0.5)*q-nip)*np.array([1, side]), q*q)


def pairs(P, Q, tol=15.0, rho=1.0):   # = time14.pairs
    best = None
    for i in range(len(P)):
        for q in np.nonzero(np.hypot(*(Q-P[i]).T) <= tol)[0]:
            D = np.hypot(P[:, None, 0]+(Q[q, 0]-P[i, 0])-Q[None, :, 0], P[:, None, 1]+(Q[q, 1]-P[i, 1])-Q[None, :, 1])
            cost = np.where(D <= rho, D, 1e3); rr, cc = linear_sum_assignment(cost); ok = cost[rr, cc] < 1e3
            if ok.sum() == len(P) and (best is None or cost[rr, cc].sum() < best[0]): best = (cost[rr, cc].sum(), rr, cc)
    return best


allp = {}; src = defaultdict(list)
for w in W:
    for v in ('CC', 'MLO'):
        tg = np.load(f'{LAB}/data/{w}/{v}_recent_target.npz')['region_mask'] > 0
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
                _, rr, cc = pairs(Xa[idx], Xb)
                for r_, c_ in zip(rr, cc):
                    ir, ip = (idx[r_], c_) if sgn == 1 else (c_, idx[r_])
                    yr = PT[(w, v+'_recent')][3][ir]; inT = bool(tg[int(round(yr[0])), int(round(yr[1]))])
                    allp[(w, v, int(ir), int(ip))] = (PT[(w, v+'_recent')][1][ir], PT[(w, v+'_prior')][1][ip], inT)
                    src[(w, v, int(ir), int(ip))].append((a, tri))
K = sorted(allp); d = np.array([allp[k][0]-allp[k][1] for k in K]); inT = np.array([allp[k][2] for k in K]); wk = np.array([k[0] for k in K])


def mad(x): return 1.4826*np.median(np.abs(x-np.median(x)))


def summ(nm, sel):
    x = d[sel]
    if len(x) == 0: print(f'  {nm}: none'); return
    print(f'  {nm:46s}: n {len(x):3d} median {np.median(x):5.2f} | 1.4826 MAD about median {mad(x):5.2f} | 1.4826 median|x| {1.4826*np.median(np.abs(x)):5.2f} | sd {x.std(ddof=1):5.2f}')


print('pairs', len(K), '(time14.txt: 87, MAD 3.91)')
summ('all (time14)', np.ones(len(K), bool)); summ('inside targets', inT); summ('outside targets', ~inT)
rec = defaultdict(list); pri = defaultdict(list)
for n, k in enumerate(K): rec[(k[0], k[1], k[2])].append(n); pri[(k[0], k[1], k[3])].append(n)
nrec = np.array([len(rec[(k[0], k[1], k[2])]) for k in K]); npri = np.array([len(pri[(k[0], k[1], k[3])]) for k in K])
print(f'distinct recent particles {len(rec)}, distinct prior particles {len(pri)}; pairs whose recent particle is in >1 pair: {(nrec > 1).sum()},'
      f' whose prior particle is in >1 pair: {(npri > 1).sum()}; one-to-one pairs (both unique): {((nrec == 1) & (npri == 1)).sum()}')
print('recent particles used in several pairs:')
for kk, lst in rec.items():
    if len(lst) > 1: print('  ', kk[0], kk[1], 'recent S %.1f' % allp[K[lst[0]]][0], '-> prior S', [round(float(allp[K[n]][1]), 1) for n in lst])
print('prior particles used in several pairs:')
for kk, lst in pri.items():
    if len(lst) > 1: print('  ', kk[0], kk[1], 'prior S %.1f' % allp[K[lst[0]]][1], '<- recent S', [round(float(allp[K[n]][0]), 1) for n in lst])
u = (nrec == 1) & (npri == 1)
print('after removing duplicates:')
summ('strict one-to-one (drop every ambiguous pair)', u); summ('  inside targets', u & inT); summ('  outside targets', u & ~inT)
# one-to-one: maximum-cardinality matching per (w, v) on the candidate pairs, ties broken by number of supporting triples
keep = np.zeros(len(K), bool)
for wv in sorted({(k[0], k[1]) for k in K}):
    ns = [n for n, k in enumerate(K) if (k[0], k[1]) == wv]; R_ = sorted({K[n][2] for n in ns}); P_ = sorted({K[n][3] for n in ns})
    C = np.full((len(R_), len(P_)), 1e3)
    for n in ns: C[R_.index(K[n][2]), P_.index(K[n][3])] = -len(src[K[n]])
    rr, cc = linear_sum_assignment(C)
    for r_, c_ in zip(rr, cc):
        if C[r_, c_] < 1e3: keep[[n for n in ns if K[n][2] == R_[r_] and K[n][3] == P_[c_]][0]] = True
summ('max one-to-one matching (most-supported pairs)', keep); summ('  inside targets', keep & inT); summ('  outside targets', keep & ~inT)
# one value per recent particle: median of its differences
gr = np.array([np.median(d[lst]) for lst in rec.values()]); gin = np.array([inT[lst[0]] for lst in rec.values()])
print(f'  one per recent particle (median of its pairs)      : n {len(gr)} median {np.median(gr):.2f} | MAD {mad(gr):.2f} | inside {mad(gr[gin]):.2f} (n {gin.sum()}) outside {mad(gr[~gin]):.2f} (n {(~gin).sum()})')
print('pairs per woman:', {w: int((wk == w).sum()) for w in sorted(set(wk))})
rng = np.random.default_rng(3); ws_all = sorted(set(wk)); bb = []; bu = []
for r in range(2000):
    ws = rng.choice(ws_all, len(ws_all)); x = np.concatenate([d[wk == w] for w in ws]); bb.append(mad(x))
    xu = np.concatenate([d[(wk == w) & keep] for w in ws]); bu.append(mad(xu))
print(f'bootstrap over the {len(ws_all)} women contributing pairs: MAD all pairs 90 %% [{np.percentile(bb, 5):.2f}, {np.percentile(bb, 95):.2f}];'
      f' one-to-one 90 %% [{np.percentile(bu, 5):.2f}, {np.percentile(bu, 95):.2f}]')
