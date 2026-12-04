# k10_resid.py [grtag=b3] [eps=0.1] : after the registration of an image pair (work/r2/k10_reg_<tag>.pkl, NFA <= eps), the distance from each
# answer (S >= ln 7) of one exam to the nearest object (S >= LV) of the other, against the chance expectation 1 - exp(-n pi d^2 / area)
# (n objects of the other exam at that level). Painted and unpainted answers apart; both directions pooled; answers in target regions left out.
import sys, math, pickle, numpy as np
sys.path.insert(0, 'work/scripts')
from objlib import *
tag = sys.argv[1] if len(sys.argv) > 1 else 'b3'; eps = float(sys.argv[2]) if len(sys.argv) > 2 else 0.1; LV = -1.5
REG = pickle.load(open(f'work/r2/k10_reg_{tag}.pkl', 'rb')); DS = (0.5, 1, 1.5, 2, 3, 4, 5, 7.5, 10)
rows = []
for (w, v), r in REG.items():
    if r['nfa'] > eps: continue
    L = load(tag, w); R = L[v+'_recent']; Q = L[v+'_prior']; Pq = temporal.carry(Q['P'], r)
    for (a, Pa, b, Pb, im) in ((R, R['P'], Q, Pq, v+'_prior'), (Q, Pq, R, R['P'], v+'_recent')):
        sa = (a['S'] >= math.log(7)) & ~a['inreg']; sb = b['S'] >= LV
        if not sa.any() or not sb.any(): continue
        Dm = np.hypot(Pa[sa][:, None, 0]-Pb[sb][None, :, 0], Pa[sa][:, None, 1]-Pb[sb][None, :, 1]).min(1)
        dens = sb.sum()/temporal.breast_area(L[im]['geo'])
        for i, d in enumerate(Dm): rows.append((d, dens, a['paint'][sa][i], a['A'][sa][i], a['S'][sa][i]))
T = np.array(rows)
print(f'pairs with NFA <= {eps:g}: answers outside target regions, both directions: {len(T)}; counterpart = nearest object with S >= {LV:g}')
for nm, s in (('painted', T[:, 2] == 1), ('unpainted (image painted)', T[:, 2] == 0), ('painted, S >= 8', (T[:, 2] == 1) & (T[:, 4] >= 8)), ('unpainted, S >= 8', (T[:, 2] == 0) & (T[:, 4] >= 8)), ('body >= 1 mm2', T[:, 3] >= 1)):
    print(f'  {nm}: n {int(s.sum())}')
    print('    d mm   : ' + ' '.join('%5g' % d for d in DS))
    print('    found  : ' + ' '.join('%5.2f' % (T[s, 0] <= d).mean() for d in DS))
    print('    chance : ' + ' '.join('%5.2f' % (1-np.exp(-T[s, 1]*math.pi*d*d)).mean() for d in DS))
