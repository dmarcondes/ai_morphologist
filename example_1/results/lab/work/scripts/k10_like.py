# k10_like.py [grtag=b3] [amin=1.0] [fac=3] : K10/K12, bodies and their like in the other exam. For every answer (S >= ln 7) with a body of
# area >= amin mm2, in both directions: distance (nipple frames as they are, and under the registration when NFA <= 1) to the nearest body of
# the other exam whose area is within a factor fac. -> stdout (table by distance; list of the bodies without a like within 15 mm)
import sys, math, pickle, numpy as np
sys.path.insert(0, 'work/scripts')
from objlib import *
tag = sys.argv[1] if len(sys.argv) > 1 else 'b3'; amin = float(sys.argv[2]) if len(sys.argv) > 2 else 1.0; fac = float(sys.argv[3]) if len(sys.argv) > 3 else 3.0
REG = pickle.load(open(f'work/r2/k10_reg_{tag}.pkl', 'rb')); rows = []; dens = []
for w in WOMEN:
    L = load(tag, w)
    for v in ('CC', 'MLO'):
        R = L[v+'_recent']; Q = L[v+'_prior']; r = REG[(w, v)]; ok = r['nfa'] <= 1.0
        Pq = temporal.carry(Q['P'], r) if ok else Q['P']
        for dr, (a, Pa, Pa0, b, Pb, Pb0) in enumerate(((R, R['P'], R['P'], Q, Pq, Q['P']), (Q, Pq, Q['P'], R, R['P'], R['P']))):
            dens.append(((b['A'] >= amin/fac) & (b['S'] >= -3)).sum()/temporal.breast_area(b['geo']))
            for i in np.nonzero((a['S'] >= math.log(7)) & (a['A'] >= amin))[0]:
                like = (b['A'] > 0) & (np.abs(np.log(np.maximum(b['A'], 1e-9)/a['A'][i])) <= math.log(fac)) & (b['S'] >= -3)
                d0 = np.hypot(*(Pb0[like]-Pa0[i]).T).min() if like.any() else np.inf
                d1 = np.hypot(*(Pb[like]-Pa[i]).T).min() if (like.any() and ok) else np.inf
                rows.append((int(w[1:]), v == 'MLO', dr, ok, a['o'][i, 0], a['o'][i, 1], a['A'][i], a['S'][i], a['inreg'][i], a['paint'][i], d0, d1, a['nb'][i]))
T = np.array(rows, float); np.save(f'work/r2/k10_like_{tag}.npy', T); DS = (1, 2, 3, 5, 7.5, 10, 15, 20, 30)
print(f'bodies of {amin:g} mm2 or more (answers): {len(T)}; like = a body of the other exam with area within a factor {fac:g}; mean density of like-sized bodies {np.mean(dens)*1e4:.2f} per 100 cm2')
print('  distance to the nearest like body <= d mm :   ' + ' '.join('%5g' % d for d in DS))
for nm, s, c in (('nipple frames, forward, outside target regions', (T[:, 2] == 0) & (T[:, 8] == 0), 10), ('nipple frames, reversed', T[:, 2] == 1, 10), ('nipple frames, forward, in target regions', (T[:, 2] == 0) & (T[:, 8] == 1), 10),
                 ('registered, forward, outside target regions', (T[:, 2] == 0) & (T[:, 8] == 0) & (T[:, 3] == 1), 11), ('registered, reversed', (T[:, 2] == 1) & (T[:, 3] == 1), 11)):
    print('  %-48s n %3d: ' % (nm, s.sum()) + ' '.join('%5.2f' % (T[s, c] <= d).mean() for d in DS))
print('  chance (Poisson, mean density)                        : ' + ' '.join('%5.2f' % (1-math.exp(-np.mean(dens)*math.pi*d*d)) for d in DS))
print('bodies without a like within 15 mm (nipple frames):')
for r in T[np.argsort(-T[:, 6])]:
    if r[10] > 15: print('  w%02d %-3s %-6s (%4d,%4d) area %5.2f S %5.1f bodies %d paint %d in target region %d | nearest like: frames %5.1f mm, registered %5.1f mm' % (r[0], 'MLO' if r[1] else 'CC', 'prior' if r[2] else 'recent', r[4], r[5], r[6], r[7], r[12], r[9], r[8], r[10], r[11]))
