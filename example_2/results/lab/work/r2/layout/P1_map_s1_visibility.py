# Derived from reviews/P1_map_s1_visibility.py by referee P (copied unchanged except: output dir /lab/work/r2/layout/out -> work/r2/layout/out).
"""Stage 1e: how often an in-view map site has a box, by session, class (site majority) and frame scale (median AT px)."""
import numpy as np, pickle, collections
from P1_map_lib import load_frames, apply, inv, SESS
F = load_frames(); M = pickle.load(open('/lab/work/r2/layout/out/maps.pkl', 'rb'))
SR = pickle.load(open('/lab/work/r2/layout/out/stats.pkl', 'rb'))['site_rows']
maj = {(r['sess'], r['site']): r['majority'][:2] for r in SR}
nfr = {(r['sess'], r['site']): r['n_frames'] for r in SR}
C = collections.Counter(); out = []
bins = [0, 12, 16, 22, 30, 100]
for k, f in F.items():
    m = M[f['sess']]
    if k not in m['G']:
        continue
    P = apply(inv(m['G'][k]), m['sites']); a = m['assign'][k]; boxed = set(a[a >= 0].tolist())
    mg = 0.5 * f['medAT']
    for si, p in enumerate(P):
        if mg <= p.real <= 639 - mg and mg <= p.imag <= 511 - mg:
            if nfr[(f['sess'], si)] < 2:
                continue
            b = np.digitize(f['medAT'], bins)
            key = (f['sess'], maj[(f['sess'], si)], b)
            C[key + ('view',)] += 1; C[key + ('boxed',)] += si in boxed
lines = ['Fraction of in-view (>=0.5 AT inside border) map sites (seen in >=2 frames) that have a box, by session x site class x frame median AT size bin (px)']
lines.append('| session | class | ' + ' | '.join(f'{bins[i-1]}-{bins[i]}px' for i in range(1, len(bins))) + ' | all |')
lines.append('|---|---|' + '---|' * len(bins))
for s in SESS:
    for c in ['at', 'ap']:
        cells = []; tv = tb = 0
        for b in range(1, len(bins)):
            v = C[(s, c, b, 'view')]; bx = C[(s, c, b, 'boxed')]; tv += v; tb += bx
            cells.append(f'{bx}/{v}' + (f' ({bx/v:.2f})' if v else ''))
        lines.append(f'| {s} | {c.upper()} | ' + ' | '.join(cells) + f' | {tb}/{tv} ({tb/max(tv,1):.2f}) |')
open('/lab/work/r2/layout/out/visibility.txt', 'w').write('\n'.join(lines)); print('\n'.join(lines))
