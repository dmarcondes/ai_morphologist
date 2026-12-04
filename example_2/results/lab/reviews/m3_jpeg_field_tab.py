"""Reviewer M r3, JPEG task 1 tables from /tmp/revM3/jpeg/field.pkl (reviews/m3_jpeg_field.py) -> /tmp/revM3/jpeg/task1.md"""
import pickle, numpy as np
R = pickle.load(open('/tmp/revM3/jpeg/field.pkl', 'rb')); L = ['# Task 1: lattice in the first-order orientation field (30 frames FIDS[::7][:30])', '',
    'scripts: reviews/m3_jpeg_field.py, reviews/m3_jpeg_field_tab.py. theta = gradient orientation (0 deg: gradient along x); w uncapped surprise.', '',
    '## (a) theta histogram, 16 bins of 11.25 deg centred on multiples of 11.25: ratio of the 0-deg bin, the 90-deg bin, and their mean, to the mean of the other 14', '',
    '| set | w class | share of pixels | 0 deg | 90 deg | both |', '|---|---|---|---|---|---|']
WB = ['w<1', '1-2', '2-4', '>4']
for s in ('given', 'jpeg'):
    h = R[s]['hist']; tot = h.sum()
    for i in range(4):
        o = np.delete(h[i], [0, 8]).mean(); L.append('| %s | %s | %.3f | %.3f | %.3f | %.3f |' % (s, WB[i], h[i].sum() / tot, h[i][8] / o, h[i][0] / o, (h[i][0] + h[i][8]) / 2 / o))
L += ['', '## (b) by phase (y mod 8, x mod 8). boundary = y or x mod 8 in {7,0} (28 cells), interior = both in 1..6 (36 cells)', '',
      'axis share = |theta| < 11 or > 79 deg. "x-bnd theta0" = share with |theta|<11 in columns x mod 8 in {7,0} / same in columns 1..6 (gradient across a vertical block edge); "y-bnd theta90" likewise for rows.', '',
      '| set | pixels | mean w bnd / int | axis share bnd / int | x-bnd theta0 ratio | y-bnd theta90 ratio | mean w max/min over 64 cells | mean w period-16 bnd(15,0) / int |', '|---|---|---|---|---|---|---|---|']
py, px = np.divmod(np.arange(64), 8); bnd = np.isin(py, (7, 0)) | np.isin(px, (7, 0)); xb = np.isin(px, (7, 0)); yb = np.isin(py, (7, 0))
qy, qx = np.divmod(np.arange(256), 16); b16 = np.isin(qy, (15, 0)) | np.isin(qx, (15, 0)); i16 = ~b16 & ~(np.isin(qy % 8, (7, 0)) | np.isin(qx % 8, (7, 0)))
maps = []
for s in ('given', 'jpeg'):
    A = R[s]
    for k in ('all', 'w<2', 'w>=4'):
        n = A['n'][k]; mw = A['sw'][k] / n; ax = (A['a0'][k] + A['a90'][k]) / n; a0 = A['a0'][k]; a90 = A['a90'][k]
        r0 = (a0[xb].sum() / n[xb].sum()) / (a0[~xb].sum() / n[~xb].sum()); r90 = (a90[yb].sum() / n[yb].sum()) / (a90[~yb].sum() / n[~yb].sum())
        wb = A['sw'][k][bnd].sum() / n[bnd].sum(); wi = A['sw'][k][~bnd].sum() / n[~bnd].sum()
        abd = ax[bnd] @ n[bnd] / n[bnd].sum(); ai = ax[~bnd] @ n[~bnd] / n[~bnd].sum()
        n16 = A['n16'][k]; w16b = A['sw16'][k][b16].sum() / n16[b16].sum(); w16i = A['sw16'][k][i16].sum() / n16[i16].sum()
        L.append('| %s | %s | %.3f / %.3f (%.3f) | %.3f / %.3f (%.3f) | %.3f | %.3f | %.3f | %.3f |' % (s, k, wb, wi, wb / wi, abd, ai, abd / ai, r0, r90, mw.max() / mw.min(), w16b / w16i))
        if k == 'all': maps.append((s, mw.reshape(8, 8)))
for s, m in maps: L += ['', 'mean w by phase, %s (rows y mod 8):' % s] + ['    ' + ' '.join('%.3f' % v for v in row) for row in m]
open('/tmp/revM3/jpeg/task1.md', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
