# k5_list.py [grtag=b2] [amin=0.5] : K5, the hollow of the objects with a body of filled extent >= amin mm2: rho (centre over weakest rim, above
# the base), phi (hollow area at half depth / area), number of bodies; shells by the thin-wall rule (rho <= 1/2 and phi >= 0.36). -> stdout,
# work/r2/k5_list_<tag>.npy (w, image, y, x, A, nb, rho, phi, S, paint, inreg)
import sys, numpy as np
sys.path.insert(0, 'work/scripts')
from objlib import *
tag = sys.argv[1] if len(sys.argv) > 1 else 'b2'; amin = float(sys.argv[2]) if len(sys.argv) > 2 else 0.5
rows = []
for w in WOMEN:
    L = load(tag, w)
    for k, im in enumerate(IM):
        d = L[im]
        for i in np.nonzero(d['A'] >= amin)[0]:
            rows.append([int(w[1:]), k, d['o'][i, 0], d['o'][i, 1], d['A'][i], d['nb'][i], d['rho'][i], d['phi'][i], d['S'][i], d['paint'][i], d['inreg'][i]])
R = np.array(rows); np.save(f'work/r2/k5_list_{tag}.npy', R)
sh = (R[:, 6] <= 0.5) & (R[:, 7] >= 0.36)
print('objects with a body >= %.1f mm2: %d (recent %d, prior %d); several bodies: %d; shells (rho <= 0.5, phi >= 0.36): %d' % (amin, len(R), (R[:, 1] < 2).sum(), (R[:, 1] >= 2).sum(), (R[:, 5] > 1).sum(), sh.sum()))
print('rho quantiles 10/25/50/75/90: ' + ' '.join('%.2f' % v for v in np.quantile(R[:, 6], [.1, .25, .5, .75, .9])) + ' | phi: ' + ' '.join('%.2f' % v for v in np.quantile(R[:, 7], [.1, .25, .5, .75, .9])))
print('table rho x phi (counts):'); pb = [0, 0.1, 0.2, 0.36, 0.6, 1.01]; rb = [-9, 0.25, 0.5, 0.75, 0.999, 9]
print('            phi<0.1  0.1-0.2  0.2-0.36  0.36-0.6  >=0.6')
for a in range(5): print('  rho %5.2f-%5.2f ' % (max(rb[a], 0), min(rb[a+1], 1)) + ' '.join('%7d' % ((R[:, 6] >= rb[a]) & (R[:, 6] < rb[a+1]) & (R[:, 7] >= pb[b]) & (R[:, 7] < pb[b+1])).sum() for b in range(5)))
print('objects of several bodies or with phi >= 0.2:')
for r in R[(R[:, 5] > 1) | (R[:, 7] >= 0.2)]:
    print('  w%02d %-10s (%4.0f,%4.0f) A %.2f mm2 bodies %d rho %.2f phi %.2f S %.1f paint %d inreg %d %s' % (r[0], IM[int(r[1])], r[2], r[3], r[4], r[5], r[6], r[7], r[8], r[9], r[10], 'SHELL' if (r[6] <= 0.5 and r[7] >= 0.36) else ''))
