# k10_grown.py [grtag=b3] : K10, "new OR grown" measured before any rule, from the table of k10_new.py (work/r2/k10_new_<tag>.npy).
# A body is NEW when nothing is at its place in the other exam and no free body of like size (factor FAC) lies within T_MAX; it is GROWN
# when its place is occupied but the other exam has no free body of like size within T_MAX (what stands at its place is not of its size).
# Forward = recent bodies (new / grown); reversed = prior bodies (gone / shrunk): the null of no change, measured.
import sys, numpy as np
tag = sys.argv[1] if len(sys.argv) > 1 else 'b3'; T = np.load(f'work/r2/k10_new_{tag}.npy'); TM = 15.0
occ = T[:, 10] == 1; nolike = T[:, 13] > TM; new = ~occ & nolike; grown = occ & nolike
print('bodies (answers) whose place is inside the other breast, registered pairs; n | new | grown   (forward outside target regions; forward in target regions; reversed)')
for lo, hi in ((0.3, 1), (1, 3), (3, 99), (1, 99)):
    for e0, e1 in ((0, 0.01), (0.01, 1)):
        c = (T[:, 6] >= lo) & (T[:, 6] < hi) & (T[:, 3] > e0) & (T[:, 3] <= e1)
        s = ['%3d | %2d | %2d' % (a.sum(), (a & new).sum(), (a & grown).sum()) for a in (c & (T[:, 2] == 0) & (T[:, 8] == 0), c & (T[:, 2] == 0) & (T[:, 8] == 1), c & (T[:, 2] == 1))]
        print('  area %4.1f-%4.1f NFA_reg (%g, %g] : %s ; %s ; %s' % (lo, hi, e0, e1, *s))
print('GROWN / SHRUNK bodies of 1 mm2 or more:')
for r in T[grown & (T[:, 6] >= 1)][np.argsort(-T[grown & (T[:, 6] >= 1), 6])]:
    print('  w%02d %-3s %-6s (%4d,%4d) area %5.2f S %5.1f bodies %d paint %d in target region %d NFA_reg %.1e nearest free like body %.1f mm' % (r[0], 'MLO' if r[1] else 'CC', 'prior' if r[2] else 'recent', r[4], r[5], r[6], r[7], r[12], r[9], r[8], r[3], r[13]))
