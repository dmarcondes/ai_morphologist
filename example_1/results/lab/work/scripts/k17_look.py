# k17_look.py [grtag=b3] : K17, measurement. Elongation of the bodies (major/minor axis of the filled extent, table columns major, minor in px)
# by class: inside target regions (recent), painted outside target regions, unpainted; and the members (S >= -3, within 8 mm) of the places
# named in the commitment. -> stdout
import sys, math, numpy as np
sys.path.insert(0, 'work/scripts')
from objlib import *
tag = sys.argv[1] if len(sys.argv) > 1 else 'b3'; rows = []
PL = {('w23', 'CC_recent'): [(2462, 1164)], ('w12', 'CC_recent'): [(3320, 2846)], ('w12', 'CC_prior'): [(3256, 2832)], ('w36', 'CC_prior'): [(2296, 805), (1728, 944)], ('w28', 'CC_recent'): [(2186, 100)],
      ('w15', 'MLO_recent'): [(1767, 2263)], ('w03', 'CC_recent'): [(1222, 286)], ('w02', 'CC_recent'): [(1548, 583)], ('w23', 'MLO_recent'): [(1804, 2142)], ('w23', 'CC_recent2'): [(1357, 2462)]}
for w in WOMEN:
    L = load(tag, w)
    for im in IM:
        d = L[im]; hb = np.nonzero((d['ib'] >= 0) & (d['S'] >= -3))[0]; t = d['T'][d['ib'][hb]]; px = d['px']
        for i, tt in zip(hb, t):
            rows.append((int(w[1:]), IM.index(im), d['o'][i, 0], d['o'][i, 1], d['S'][i], d['A'][i], tt[B['major']]*px, tt[B['minor']]*px, d['paint'][i], d['inreg'][i]))
        for key in ((w, im), (w, im+'2')):
            for (y, x) in PL.get(key, []):
                print(w, im, (y, x))
                for i in np.nonzero((np.hypot(d['o'][:, 0]-y, d['o'][:, 1]-x)*px <= 8) & (d['S'] >= -3))[0]:
                    tt = d['T'][d['ib'][i]] if d['ib'][i] >= 0 else None
                    print('    (%4d,%4d) S %5.1f A %5.2f %s paint %d' % (d['o'][i, 0], d['o'][i, 1], d['S'][i], d['A'][i], '' if tt is None else 'major %.2f minor %.2f mm ratio %.1f' % (tt[B['major']]*px, tt[B['minor']]*px, tt[B['major']]/max(tt[B['minor']], 1e-9)), d['paint'][i]))
X = np.array(rows, float); np.save(f'work/r2/k17_{tag}.npy', X); e = X[:, 6]/np.maximum(X[:, 7], 1e-9)
print('\nbodies (S >= -3): n | elongation q50 q75 q90 q95 | share with elongation >= 2.5, >= 3, >= 4 | of those >= 3: minor axis q50 (mm)')
for nm, s in (('recent, in target regions', (X[:, 1] < 2) & (X[:, 9] == 1)), ('recent, painted, outside target regions', (X[:, 1] < 2) & (X[:, 9] == 0) & (X[:, 8] == 1)), ('recent, unpainted', (X[:, 1] < 2) & (X[:, 8] <= 0)),
              ('prior, painted', (X[:, 1] >= 2) & (X[:, 8] == 1)), ('prior, unpainted', (X[:, 1] >= 2) & (X[:, 8] <= 0))):
    for lo, hi in ((0, 0.3), (0.3, 99)):
        a = s & (X[:, 5] >= lo) & (X[:, 5] < hi)
        if a.sum() < 5: continue
        print('  %-40s area %g-%g: %4d | %.1f %.1f %.1f %.1f | %.2f %.2f %.2f | %.2f' % (nm, lo, hi, a.sum(), *np.quantile(e[a], [.5, .75, .9, .95]), (e[a] >= 2.5).mean(), (e[a] >= 3).mean(), (e[a] >= 4).mean(), np.median(X[a & (e >= 3), 7]) if (a & (e >= 3)).any() else np.nan))
