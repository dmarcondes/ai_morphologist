# Reviewer M, round 1. oct5_places.py A.pkl B.pkl: what operator B (5 octaves) holds at the listed places, against operator A
# (4 octaves). A.pkl / B.pkl = oct5_one.py outputs holding the images below. Distances in mm; S0 = score before evidence(),
# S = after; barea in mm2, bext in mm. Status of a grain: P = particle (alive); otherwise the rules that remove it:
# <SMIN (S0 < SMIN), merge(i) (merge across octaves, by grain i), res (resolution criterion), host:hK(i) (host absorption, the
# body of grain i at K octaves coarser holds the peak).
import sys, pickle, json
import numpy as np
from scipy import ndimage as ndi
LAB = '/lab'; R3 = 3.0
PLACES = [('false', 'w18', 'MLO_recent', (1597, 2055)), ('false', 'w38', 'CC_recent', (1859, 2891)),
          ('false', 'w31', 'MLO_recent', (668, 2477)), ('false', 'w34', 'CC_recent', (2069, 1566)),
          ('false', 'w34', 'CC_recent', (1768, 1646)), ('false', 'w21', 'MLO_recent', (3061, 1313)),
          ('missed target', 'w18', 'CC_recent', None), ('missed target', 'w09', 'CC_recent', None),
          ('weak found target', 'w09', 'MLO_recent', 'base')]


def status(r, i):
    wy = r['why']; c = []
    if not wy['pre'][i]: return '<SMIN'
    if wy['killer'][i] >= 0: c.append(f"merge({wy['killer'][i]}:o{int(r['o'][wy['killer'][i], 2])},S0={r['S0'][wy['killer'][i]]:.2f})")
    if wy['res'][i]: c.append('res')
    if wy['hcol'][i] >= 0: c.append(f"host:h{wy['hcol'][i]}({wy['hidx'][i]}:o{int(r['o'][wy['hidx'][i], 2])},S0={r['S0'][wy['hidx'][i]]:.2f})")
    return 'P' if not c else '+'.join(c)


def row(r, i, px, cen):
    o = r['o']; C = {c: j for j, c in enumerate(r['COLS'])}; g = o[i]
    return (f"#{i} ({g[0]:.0f},{g[1]:.0f}) d={np.hypot(g[0]-cen[0], g[1]-cen[1])*px:.2f} o{int(g[2])} W={g[C['W']]:.2f} dyn={g[C['dyn']]:.2f} "
            f"T8/15/30={g[C['T8']]:.2f}/{g[C['T15']]:.2f}/{g[C['T30']]:.2f} S0={r['S0'][i]:.2f} S={r['S'][i]:.2f} leak={int(g[C['leak']])} "
            f"barea={g[C['barea']]*px*px:.2f} bext={g[C['bext']]*px:.2f} [{status(r, i)}]")


def near(r, cen, px, rad=R3):
    o = r['o']; return np.nonzero(np.hypot(o[:, 0]-cen[0], o[:, 1]-cen[1])*px <= rad)[0]


def find(r, g):
    """grain of r with the same (y, x, oct) as g, else -1."""
    o = r['o']; j = np.nonzero((np.abs(o[:, 0]-g[0]) < 1e-6) & (np.abs(o[:, 1]-g[1]) < 1e-6) & (o[:, 2] == g[2]))[0]
    return int(j[0]) if len(j) else -1


def regions_near(r, cen, px, rad=5.0):
    return [f"({g['cy']:.0f},{g['cx']:.0f}) score={g['score']:.2f} k={g['k']} s={g['s']} r={g['r']}" for g in r['regions']
            if np.hypot(g['cy']-cen[0], g['cx']-cen[1])*px <= rad]


A = pickle.load(open(sys.argv[1], 'rb')); B = pickle.load(open(sys.argv[2], 'rb'))
base = json.load(open('/tmp/reviewM/out/base.json'))
for kind, w, im, where in PLACES:
    a, b = A[(w, im)], B[(w, im)]; px = json.load(open(f'{LAB}/data/{w}/{im}.json'))['pixel_size_mm']
    comps = [None]
    if where is None:
        lab, n = ndi.label(np.load(f'{LAB}/data/{w}/{im}_target.npz')['region_mask'])
        comps = [lab == k for k in range(1, n+1)]; cens = [tuple(np.argwhere(m).mean(0)) for m in comps]
    elif where == 'base':
        cens = [tuple(rg[:2]) for rg in base['women'][w][im]['regs'] if rg[2] < 0.2]
    else:
        cens = [where]
    for ci, cen in enumerate(cens):
        print(f'\n=== {kind}: {w} {im} at ({cen[0]:.0f},{cen[1]:.0f})' + (f' [target component #{ci+1}, area {comps[ci].sum()*px*px:.1f} mm2]' if comps[0] is not None else ''))
        print(' A groups within 5 mm:', regions_near(a, cen, px) or '-'); print(' B groups within 5 mm:', regions_near(b, cen, px) or '-')
        nb = near(b, cen, px); o4 = [i for i in nb if b['o'][i, 2] == 4]
        print(f' B octave-4 grains within {R3} mm: {len(o4)}')
        for i in o4: print('   ', row(b, i, px, cen))
        na = [i for i in near(a, cen, px) if a['alive'][i]]
        print(f' A particles within {R3} mm: {len(na)} -> their grain in B')
        for i in na:
            j = find(b, a['o'][i])
            print('   A', row(a, i, px, cen)); print('     B', row(b, j, px, cen) if j >= 0 else 'no grain with the same (y, x, oct)')
        new = [i for i in nb if b['alive'][i] and (b['o'][i, 2] == 4 or find(a, b['o'][i]) < 0 or not a['alive'][find(a, b['o'][i])])]
        print(f' B particles within {R3} mm that are not A particles: {len(new)}')
        for i in new: print('   ', row(b, i, px, cen))
        if comps[0] is not None:
            m = comps[ci]
            for nm, r in (('A', a), ('B', b)):
                o = r['o']; yy = np.clip(np.round(o[:, 0]).astype(int), 0, m.shape[0]-1); xx = np.clip(np.round(o[:, 1]).astype(int), 0, m.shape[1]-1)
                ins = np.nonzero(m[yy, xx] & r['alive'] & (r['S'] >= -3))[0]
                print(f' {nm} particles with S >= -3 inside the target component: {len(ins)}')
                for i in ins: print('   ', row(r, i, px, cen))
