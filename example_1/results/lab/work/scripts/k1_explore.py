# k1_explore.py w im [dmin] : chains from the brightest pixel of each painted stroke of diameter >= dmin (mm): the profile of the sharpness.
import sys, numpy as np
sys.path.insert(0, 'work/scripts')
from k1_lib import *
w, im = sys.argv[1:3]; dmin = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0
P = prep(w, im); J = P['J']; oy0, ox0 = P['off']
sl, dia, inreg, cen = strokes(w, im)
ch = Chain(J.shape)
for s in np.nonzero(dia >= dmin)[0]:
    ys, xs = np.nonzero(sl == s+1); ys = ys-oy0; xs = xs-ox0
    ok = (ys >= 0) & (xs >= 0) & (ys < J.shape[0]) & (xs < J.shape[1]); ys = ys[ok]; xs = xs[ok]
    i = np.argmax(J[ys, xs]); n, m = ch.run(J, ys[i], xs[i])
    g = ch.rg[:m-1]; j = int(np.argmax(g[1:]))+1
    print(f'{w} {im} stroke {s} dia {dia[s]:.2f} mm ({len(ys)} px) inreg {int(inreg[s])} seed ({ys[i]+oy0},{xs[i]+ox0}) J {J[ys[i], xs[i]]:.1f} | G* {g[j]:.2f} at ring {j} area {ch.ra[j]}-{ch.ra[j+1]} level {ch.rt[j]:.1f}-{ch.rt[j+1]:.1f}')
    print('   A:', ' '.join('%d' % v for v in ch.ra[:m][:40]))
    print('   t:', ' '.join('%.1f' % v for v in ch.rt[:m][:40]))
    print('   G:', ' '.join('%.2f' % v for v in g[:40]))
