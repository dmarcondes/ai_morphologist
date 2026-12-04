# k10_tab.py [grtag=b3] : from work/r2/k10_<tag>.npy (k10_measure.py): share of answers without a counterpart by registration strength,
# paint status, direction and score.
import sys, math, numpy as np
tag = sys.argv[1] if len(sys.argv) > 1 else 'b3'
T = np.load(f'work/r2/k10_{tag}.npy'); W, V, DR, OK, Y, X, S, A, NB, PT, INR, CP, INS, NFA = (T[:, i] for i in range(14))
ans = (S >= math.log(7)) & (INS == 1)
def sh(sel, lvl=-3.0):
    n = int(sel.sum()); k = int((sel & (CP < lvl)).sum()); return '%3d/%3d (%.2f)' % (k, n, k/max(n, 1))
print('share of answers without a counterpart (S >= -3 within 2 mm), by NFA of the registration')
print('  NFA | forward: painted, outside regions | forward: unpainted (image painted) | forward: image unpainted | forward: in target regions | reversed: painted | reversed: unpainted | reversed: image unpainted')
for lo, hi in ((0, 1e-3), (1e-3, 1e-1), (1e-1, 1), (1, 1e9)):
    r = ans & (NFA > lo) & (NFA <= hi); f = r & (DR == 0); b = r & (DR == 1)
    print('  (%g, %g] | %s | %s | %s | %s | %s | %s | %s' % (lo, hi, sh(f & (PT == 1) & (INR == 0)), sh(f & (PT == 0) & (INR == 0)), sh(f & (PT == -1)), sh(f & (INR == 1)), sh(b & (PT == 1)), sh(b & (PT == 0)), sh(b & (PT == -1))))
print('by score of the answer (registrations with NFA <= 0.1), outside target regions, both directions')
r = ans & (NFA <= 0.1) & (INR == 0)
for lo, hi in ((1.9, 4), (4, 8), (8, 15), (15, 1e9)):
    c = r & (S >= lo) & (S < hi); print('  S in [%g, %g): fine %s | body < 1 mm2 %s | body >= 1 mm2 %s' % (lo, hi, sh(c & (A == 0)), sh(c & (A > 0) & (A < 1)), sh(c & (A >= 1))))
print('counterpart level: share without a counterpart at S >= level (NFA <= 0.1, outside target regions): ' + ', '.join('%g: %s' % (l, sh(r, l)) for l in (-4, -3, -1.5, 0, math.log(7))))
