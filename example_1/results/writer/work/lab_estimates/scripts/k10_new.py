# k10_new.py [grtag=b3] [fac=3] : K10, the single new body, false-alarm rate before any rule. In registered pairs (k10_reg_<tag>.pkl), for every
# answer (S >= ln 7) with a body whose place is inside the other breast, both directions:
#   (i)  no object (S >= -3) of the other exam at its place (distance of the places less the larger radius <= RES);
#   (ii) no body of like size (area within a factor fac, S >= -3) of the other exam within T_MAX;
#   (ii') one body is not two (K11): the same, not counting the like bodies of the other exam that are at the place of ANOTHER body of like
#         size of this exam (they are that body).
# NEW = (i) and (ii); NEW' = (i) and (ii'). Forward = recent body new; reversed = prior body gone (the null of no change, measured).
import sys, math, pickle, numpy as np
sys.path.insert(0, '/lab_writer/writer/work/lab_estimates/scripts')
from objlib import *
tag = sys.argv[1] if len(sys.argv) > 1 else 'b3'; fac = float(sys.argv[2]) if len(sys.argv) > 2 else 3.0; RES = temporal.RES; TM = temporal.T_MAX
REG = pickle.load(open(f'/lab_writer/lab/work/r2/k10_reg_{tag}.pkl', 'rb')); rows = []


def inside(P, d):
    geo = d['geo']; M = geo['d'] > 0; q = geo['q']; nip, side = temporal.nipple(M, q)
    g = np.floor((P*np.array([1.0, side])+nip)/q).astype(int); ok = (g[:, 0] >= 0) & (g[:, 0] < M.shape[0]) & (g[:, 1] >= 0) & (g[:, 1] < M.shape[1])
    out = np.zeros(len(P), bool); out[ok] = M[g[ok, 0], g[ok, 1]]; return out


for w in WOMEN:
    L = load(tag, w)
    for v in ('CC', 'MLO'):
        r = REG[(w, v)]
        if r['nfa'] > 1: continue
        R = L[v+'_recent']; Q = L[v+'_prior']; Pq = temporal.carry(Q['P'], r); Pr_q = temporal._rot(R['P']-r['t'], -r['alpha'])
        for dr, (a, Pa, ins, b, Pb) in enumerate(((R, R['P'], inside(Pr_q, Q), Q, Pq), (Q, Pq, inside(Pq, R), R, R['P']))):
            sb = b['S'] >= -3
            for i in np.nonzero((a['S'] >= math.log(7)) & (a['A'] > 0) & ins)[0]:
                d = np.hypot(*(Pb[sb]-Pa[i]).T); occ = (d-np.maximum(b['rad'][sb], a['rad'][i]) <= RES).any()
                like = (b['A'][sb] > 0) & (np.abs(np.log(np.maximum(b['A'][sb], 1e-9)/a['A'][i])) <= math.log(fac))
                dl = d[like].min() if like.any() else np.inf
                free = like.copy()                                  # like bodies of b not claimed by another like body of a
                sa = (a['S'] >= -3) & (a['A'] > 0); sa[i] = False
                for j in np.nonzero(like)[0]:
                    Aj = b['A'][sb][j]; c = sa & (np.abs(np.log(np.maximum(a['A'], 1e-9)/Aj)) <= math.log(fac))
                    if c.any() and (np.hypot(*(Pa[c]-Pb[sb][j]).T)-np.maximum(a['rad'][c], b['rad'][sb][j]) <= RES).any(): free[j] = False
                dl2 = d[free].min() if free.any() else np.inf
                rows.append((int(w[1:]), v == 'MLO', dr, r['nfa'], a['o'][i, 0], a['o'][i, 1], a['A'][i], a['S'][i], a['inreg'][i], a['paint'][i], occ, dl, a['nb'][i], dl2))
T = np.array(rows, float); np.save(f'/lab_writer/writer/work/lab_estimates/k10_new_{tag}.npy', T)
new = (T[:, 10] == 0) & (T[:, 11] > TM)
print(f'registered pairs: answers with a body, place inside the other breast: {len(T)}. NEW = nothing at its place and no like body (factor {fac:g}) within {TM:g} mm')
print('  area mm2 | NFA_reg | forward outside target regions: new/n | forward in target regions | reversed (gone/n)')
for lo, hi in ((0, 0.3), (0.3, 1), (1, 3), (3, 99)):
    for e0, e1 in ((0, 0.01), (0.01, 1)):
        c = (T[:, 6] >= lo) & (T[:, 6] < hi) & (T[:, 3] > e0) & (T[:, 3] <= e1); f = c & (T[:, 2] == 0)
        print('  %4.1f-%4.1f | (%g, %g] | %3d/%3d | %3d/%3d | %3d/%3d' % (lo, hi, e0, e1, (new & f & (T[:, 8] == 0)).sum(), (f & (T[:, 8] == 0)).sum(), (new & f & (T[:, 8] == 1)).sum(), (f & (T[:, 8] == 1)).sum(), (new & c & (T[:, 2] == 1)).sum(), (c & (T[:, 2] == 1)).sum()))
new0 = new; new = (T[:, 10] == 0) & (T[:, 13] > TM)
print("NEW' (one body is not two):")
for lo, hi in ((0, 0.3), (0.3, 1), (1, 3), (3, 99)):
    for e0, e1 in ((0, 0.01), (0.01, 1)):
        c = (T[:, 6] >= lo) & (T[:, 6] < hi) & (T[:, 3] > e0) & (T[:, 3] <= e1); f = c & (T[:, 2] == 0)
        print('  %4.1f-%4.1f | (%g, %g] | %3d/%3d | %3d/%3d | %3d/%3d' % (lo, hi, e0, e1, (new & f & (T[:, 8] == 0)).sum(), (f & (T[:, 8] == 0)).sum(), (new & f & (T[:, 8] == 1)).sum(), (f & (T[:, 8] == 1)).sum(), (new & c & (T[:, 2] == 1)).sum(), (c & (T[:, 2] == 1)).sum()))
print("NEW' or GONE' bodies of 0.3 mm2 or more (* = not NEW without the one-to-one clause):")
for r in T[new & (T[:, 6] >= 0.3)][np.argsort(-T[new & (T[:, 6] >= 0.3), 6])]:
    print('  w%02d %-3s %-6s (%4d,%4d) area %5.2f S %5.1f bodies %d paint %d in target region %d NFA_reg %.1e nearest like %.1f mm, free %.1f' % (r[0], 'MLO' if r[1] else 'CC', 'prior' if r[2] else 'recent', r[4], r[5], r[6], r[7], r[12], r[9], r[8], r[3], r[11], r[13])+(' *' if r[11] <= TM else ''))
