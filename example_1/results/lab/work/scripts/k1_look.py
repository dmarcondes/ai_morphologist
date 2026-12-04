# k1_look.py : from work/r2/k1_stat: (a) per painted stroke of the design material (priors; recent strokes outside target regions), the sharpest body
# attached to it, by stroke diameter; (b) the sharpness G* of bodies away from paint, by area and by octave of the grain. -> stdout
import sys, numpy as np
sys.path.insert(0, 'work/scripts')
from k1_lib import *
COLS = ['y', 'x', 'oct', 'W', 'S', 'sy', 'sx', 'tpk', 'G', 'j', 'A', 'Af', 'L', 'h', 'tlo', 'thi', 'ext', 'cy', 'cx', 'key', 'stroke', 'sdia', 'inreg', 'sat', 'n', 'ja', 'jb']
C = {c: i for i, c in enumerate(COLS)}
rows = []; null = []; UNP = ['w04', 'w06', 'w13', 'w29']
for w in WOMEN:
    Z = np.load(f'work/r2/k1_stat/{w}.npz')
    for im in IM:
        T = Z[im]; sl, dia, inreg, cen = strokes(w, im)
        for s in range(len(dia)):
            if inreg[s] and 'recent' in im: continue
            b = T[T[:, C['stroke']] == s+1]
            if len(b): r = b[np.argmax(b[:, C['G']])]; rows.append([dia[s], r[C['G']], r[C['Af']], r[C['h']], r[C['ext']], r[C['oct']], r[C['W']], r[C['sat']], len(b)])
            else: rows.append([dia[s], 0, 0, 0, 0, -1, 0, 0, 0])
        b = T[T[:, C['stroke']] == 0]; null.append(np.column_stack([b[:, [C['G'], C['Af'], C['oct'], C['h'], C['W']]], np.full(len(b), w in UNP)]))
R = np.array(rows); N = np.concatenate(null)
print('design strokes', len(R))
print('diameter class | n | no grain body | G* q10 q25 q50 q75 q90 (those with a body) | frac G*>=4, 5, 6, 8 (of all)')
for lo, hi in [(0, 0.2), (0.2, 0.3), (0.3, 0.5), (0.5, 0.7), (0.7, 1.0), (1.0, 1.5), (1.5, 2.5), (2.5, 99)]:
    s = (R[:, 0] >= lo) & (R[:, 0] < hi); g = R[s, 1]; gg = g[g > 0]
    print('%.1f-%.1f | %4d | %4d | %s | %s' % (lo, hi, s.sum(), (g == 0).sum(), ' '.join('%5.1f' % v for v in np.quantile(gg, [.1, .25, .5, .75, .9])) if len(gg) else '', ' '.join('%.2f' % (g >= t).mean() for t in (4, 5, 6, 8))))
print('bodies away from paint: all', len(N), ' on the four unpainted women', int(N[:, 5].sum()))
for nm, sel in [('all', np.ones(len(N), bool)), ('unpainted women', N[:, 5] > 0)]:
    for k in range(4):
        g = N[sel & (N[:, 2] == k), 0]
        print('  %s grain octave %d n %6d  G* q50 %.2f q90 %.2f q99 %.2f q99.9 %.2f | frac >=4 %.4f >=5 %.4f >=6 %.4f >=8 %.4f' % (nm, k, len(g), *np.quantile(g, [.5, .9, .99, .999]), *[(g >= t).mean() for t in (4, 5, 6, 8)]))
    for lo, hi in [(1, 10), (10, 30), (30, 100), (100, 300), (300, 1000), (1000, 4001)]:
        g = N[sel & (N[:, 1] >= lo) & (N[:, 1] < hi), 0]
        print('  %s area %4d-%4d n %6d  G* q50 %.2f q90 %.2f q99 %.2f q99.9 %.2f | frac >=4 %.4f >=5 %.4f >=6 %.4f' % (nm, lo, hi, len(g), *np.quantile(g, [.5, .9, .99, .999]), *[(g >= t).mean() for t in (4, 5, 6)]))
np.save('work/r2/k1_look_strokes.npy', R)
