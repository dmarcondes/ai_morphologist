"""Smallest cluster that the group test accepts, as a function of the number n of objects tested and of the spread of the cluster.

usage: minimal_group.py [runs_dir] [operator_dir] [out_txt]

The test is the operator's own (groups.best_discs), applied to synthetic point sets on the zone Z of a real image (the image
whose zone area is the median of the run), about the cell of Z farthest from its border: k points (one at the centre, k - 1 on a circle of radius rho around it) and n - k
other points drawn uniformly in Z, either anywhere ('uniform background') or at more than 30 mm from the centre ('isolated').
All points get the same score, so n = n(s) at the threshold used. For each (n, rho): the smallest k for which the best disc
centred on a cluster point has NFA < 1 (a group exists) and NFA <= 1/4 (the group is answered alone, final score >= 0 with two
images in the exam). Uniform background: median over 20 draws. Also printed: the zone areas and the numbers n(s) of the run.
Nothing here is fitted; it is a table of the test."""
import os, sys, glob, pickle
import numpy as np
from scipy import ndimage as ndi

runs = sys.argv[1] if len(sys.argv) > 1 else 'work/runs/final'
opdir = sys.argv[2] if len(sys.argv) > 2 else 'operator'
out = sys.argv[3] if len(sys.argv) > 3 else 'work/minimal_group.txt'
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(opdir))
import groups

cols = __import__('json').load(open(os.path.join(runs, 'columns.json')))['COLS']; DS = cols.index('dskin')
D_ZONE = 6.0
lines = []
def P(*a):
    s = ' '.join(str(x) for x in a); print(s); lines.append(s)

zones = []; ns = {s: [] for s in groups.THS}
for f in sorted(glob.glob(os.path.join(runs, 'w*', 'internals.pkl'))):
    d = pickle.load(open(f, 'rb'))
    for name in ('CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior'):
        r = d.get(name)
        if r is None: continue
        geo = r['geo']; Z = geo['d'] >= D_ZONE; q = geo['q']
        zones.append((Z.sum()*q*q, f, name))
        g = (r['o'][:, DS] >= D_ZONE)
        for s in groups.THS: ns[s].append(int((g & (r['S'] >= s)).sum()))
A = np.array([z[0] for z in zones])
P(f'minimal_group: runs = {runs}; images {len(zones)}')
P('zone area |Z| (mm2), quantiles 0 5 25 50 75 95 100 %:', np.round(np.percentile(A, [0, 5, 25, 50, 75, 95, 100])).astype(int))
P('number n(s) of objects with S >= s in the zone, per image: quantiles 5 25 50 75 95 %')
for s in groups.THS: P(f'  s = {s:5.1f}: ', np.percentile(ns[s], [5, 25, 50, 75, 95]).round(1))

i = int(np.argsort(A)[len(A)//2]); _, f, name = zones[i]
geo = pickle.load(open(f, 'rb'))[name]['geo']; Z = geo['d'] >= D_ZONE; q = geo['q']
areas = groups.disc_areas(Z, q, tuple(groups.RADII)+(groups.RLOC,))
edt = ndi.distance_transform_edt(np.pad(Z, 1))[1:-1, 1:-1]*q   # the array edge is a border of Z too (chest side)
cy, cx = np.unravel_index(np.argmax(edt), Z.shape); c = (np.array([cy, cx])+0.5)*q
P(f'zone used: {f} {name}: |Z| = {Z.sum()*q*q:.0f} mm2, grid pitch {q:.3f} mm; centre at {edt.max():.1f} mm from the border of Z')
zy, zx = np.nonzero(Z); cells = (np.column_stack([zy, zx])+0.5)*q; dc = np.hypot(*(cells-c).T)
rng = np.random.default_rng(0)

def nfa(k, n, rho, isolated):
    """log10 NFA of the best disc centred on a cluster point."""
    th = 2*np.pi*np.arange(k-1)/(k-1)
    cl = np.vstack([c, c+rho*np.column_stack([np.sin(th), np.cos(th)])])
    pool = cells[dc > 30.0] if isolated else cells
    bg = pool[rng.integers(0, len(pool), n-k)]+rng.uniform(-q/2, q/2, (n-k, 2)) if n > k else np.zeros((0, 2))
    Pt = np.vstack([cl, bg]); S = np.zeros(len(Pt))
    res = groups.best_discs(Pt, S, Z, q, areas, local=True)
    return float(np.nanmin(res[:k, 0]))

def kmin(n, rho, isolated, eps, draws):
    for k in range(groups.KMIN, min(n, 40)+1):
        v = np.median([nfa(k, n, rho, isolated) for _ in range(draws)])
        if v < np.log10(eps) or (eps < 1 and v <= np.log10(eps)): return k
    return None

for isolated, lab, draws in ((True, 'isolated cluster (no other object within 30 mm)', 1), (False, 'uniform background (median of 20 draws)', 20)):
    for eps, what in ((1.0, 'NFA < 1 (the group exists)'), (0.25, 'NFA <= 1/4 (answered alone)')):
        P(f'\nsmallest k, {lab}, {what}; rows n, columns rho (mm) = radius of the circle holding the cluster')
        rhos = (0.5, 0.9, 1.9, 3.9, 7.9)
        P('     n | '+' '.join(f'{r:5.1f}' for r in rhos))
        for n in (3, 4, 5, 7, 10, 20, 50, 100, 200, 400):
            row = [kmin(n, r, isolated, eps, draws) for r in rhos]
            P(f'{n:6d} | '+' '.join('    -' if k is None else f'{k:5d}' for k in row))
open(out, 'w').write('\n'.join(lines)+'\n')
