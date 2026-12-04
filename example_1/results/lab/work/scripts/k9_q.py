# k9_q.py [grtag=b3] : K9, the null of no change, measured in the reversed direction. From work/r2/k10_<tag>.npy (k10_measure.py): share of
# the prior objects (place inside the recent breast, registered pairs NFA <= 1) with no recent object (S >= -3) at their place, by score class;
# the same forward outside and inside target regions for comparison; and the chance p that a place is occupied by an unrelated object.
import sys, math, numpy as np
tag = sys.argv[1] if len(sys.argv) > 1 else 'b3'
T = np.load(f'work/r2/k10_{tag}.npy'); W, V, DR, OK, Y, X, S, A, NB, PT, INR, CP, INS, NFA = (T[:, i] for i in range(14))
base = (OK == 1) & (INS == 1); CL = ((-3, math.log(7)), (math.log(7), 8), (8, 15), (15, 1e9))
print('score class | reversed: gone/n (q) | forward outside target regions: new/n | forward in target regions: new/n')
for lo, hi in CL:
    c = base & (S >= lo) & (S < hi); f = lambda s: '%4d/%4d (%.3f)' % ((s & (CP < -3)).sum(), s.sum(), (s & (CP < -3)).sum()/max(s.sum(), 1))
    print('  [%5.2f, %g) | %s | %s | %s' % (lo, hi, f(c & (DR == 1)), f(c & (DR == 0) & (INR == 0)), f(c & (DR == 0) & (INR == 1))))
for e in (0.01, 1):
    c = base & (NFA <= e) & (DR == 1); print('  NFA_reg <= %g, reversed, by class: ' % e + ', '.join('%.3f (%d)' % ((c & (S >= lo) & (S < hi) & (CP < -3)).sum()/max((c & (S >= lo) & (S < hi)).sum(), 1), (c & (S >= lo) & (S < hi)).sum()) for lo, hi in CL))
