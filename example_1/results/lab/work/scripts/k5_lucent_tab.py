# k5_lucent_tab.py [grtag=b3] : table of the lucent-centred form (k5_lucent.py) over the objects with a body of 0.5 mm2 or more.
import sys, numpy as np
tag = sys.argv[1] if len(sys.argv) > 1 else 'b3'; IM = ['CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior']; rows = []
for i in range(1, 39):
    t = np.load(f'work/r2/k5_lucent_{tag}/w{i:02d}.npy')
    if len(t): rows.append(np.c_[np.full(len(t), i), t])
T = np.concatenate(rows); W, K, Y, X, A, S, NB, PT, INR, RHO, PHI, L1, SOL, CONC, L2 = T.T
print('objects with a body >= 0.5 mm2: %d; lucent-centred L1 (centroid in the hollow, rho <= 1/2): %d; L2 (centroid in a hole of the half-height set): %d; both %d' % (len(T), L1.sum(), L2.sum(), (L1*L2).sum()))
for nm, c in (('0.5-1 mm2', A < 1), ('1-3', (A >= 1) & (A < 3)), ('>= 3', A >= 3)): print('  %-9s n %3d  L1 %2d  L2 %2d' % (nm, c.sum(), (c & (L1 == 1)).sum(), (c & (L2 == 1)).sum()))
print('  in target regions: n %d, L1 %d, L2 %d' % ((INR == 1).sum(), ((INR == 1) & (L1 == 1)).sum(), ((INR == 1) & (L2 == 1)).sum()))
print('solidity of the extent, quantiles 5/25/50/75/95: ' + ' '.join('%.2f' % q for q in np.quantile(SOL, [.05, .25, .5, .75, .95])) + ' | L1 objects: ' + ' '.join('%.2f' % s for s in np.sort(SOL[L1 == 1])))
print('L1 or L2 objects:')
for r in T[(L1 == 1) | (L2 == 1)]:
    print('  w%02d %-10s (%4d,%4d) A %5.2f S %5.1f bodies %d paint %2d inreg %d rho %5.2f phi %.2f L1 %d L2 %d solidity %.2f concavity %.1f px' % (r[0], IM[int(r[1])], r[2], r[3], r[4], r[5], r[6], r[7], r[8], r[9], r[10], r[11], r[14], r[12], r[13]))
