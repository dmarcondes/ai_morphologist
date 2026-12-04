# E_const_tolt.py (evidence referee): TOL_T (report 2.9, time8.py: "84 % of the excess within 15 mm").
# Re-implements time8.py (strong alive particles S >= smin in the zone, nipple frame, nearest-neighbour distance recent -> prior of the same
# woman and view, control = prior of the next woman) and extends it: distances beyond 30 mm, the control averaged over all 37 other
# women, the quantile level, the 'plateau' cap, smin, and a bootstrap over women. Reads only; prints.
import sys, pickle, numpy as np
from scipy.spatial import cKDTree
LAB = '/lab'
sys.path.insert(0, '/tmp/reviewE/constants/run/work/lab')
from geom import nipple
SA = pickle.load(open(f'{LAB}/work/gr7_SA_KsigD.pkl', 'rb')); W = [f'w{i:02d}' for i in range(1, 39)]
GEO = {}
for w in W:
    for v in ('CC', 'MLO'):
        for r in ('recent', 'prior'):
            z = np.load(f'{LAB}/work/gr7/{w}_{v}_{r}.npz'); nip, side = nipple(z['d'] > 0, float(z['q']))
            GEO[(w, v, r)] = (z['o'], float(z['px']), z['off'].astype(float), nip, side)


def load(w, v, r, smin):
    o, px, off, nip, side = GEO[(w, v, r)]; S, al = SA[(w, f'{v}_{r}')]; g = al & (S >= smin) & (o[:, 8] >= 6)
    return ((o[g][:, :2]-off+0.5)*px-nip)*np.array([1, side])


def nn(a, b):
    if len(a) == 0: return np.zeros(0)
    if len(b) == 0: return np.full(len(a), np.inf)
    return cKDTree(b).query(a)[0]


def dists(smin):
    DT = {}; DC1 = {}; DCA = {}
    for v in ('CC', 'MLO'):
        rec = [load(w, v, 'recent', smin) for w in W]; pri = [load(w, v, 'prior', smin) for w in W]
        for i in range(38):
            DT[(i, v)] = nn(rec[i], pri[i]); DC1[(i, v)] = nn(rec[i], pri[(i+1) % 38])
            DCA[(i, v)] = [nn(rec[i], pri[j]) for j in range(38) if j != i]
    return DT, DC1, DCA


grid = np.arange(0.5, 150.01, 0.5)


def cum(d): return np.searchsorted(np.sort(d), grid, side='right').astype(float)


def precompute(DT, DC1, DCA):
    return {k: (cum(DT[k]), cum(DC1[k]), sum(cum(d) for d in DCA[k])/37.0, len(DT[k])) for k in DT}


def excess(PC, women):
    ks = [(i, v) for i in women for v in ('CC', 'MLO')]
    ct = sum(PC[k][0] for k in ks); c1 = sum(PC[k][1] for k in ks); ca = sum(PC[k][2] for k in ks)
    return int(sum(PC[k][3] for k in ks)), ct.astype(int), ct-c1, ct-ca


def tol(ex, cap, level):
    E = ex[np.searchsorted(grid, cap-1e-9)] if cap != 'max' else ex.max()
    return grid[np.argmax(ex >= level*E)]


for smin in (6.0, float(np.log(12)), 9.0):
    DT, DC1, DCA = dists(smin); PC = precompute(DT, DC1, DCA)
    n, ct, e1, ea = excess(PC, range(38))
    print(f'\nsmin {smin:.2f}: strong recent particles {n}')
    print('  d(mm)  true   excess(next-woman control)  excess(mean of 37 controls)')
    for e in (5, 10, 15, 20, 30, 40, 50, 60, 75, 100, 150):
        j = np.searchsorted(grid, e-1e-9); print(f'  {e:5.0f} {ct[j]:5d}   {e1[j]:6.0f}   {ea[j]:7.1f}')
    print(f'  maximum of the excess: next-woman control {e1.max():.0f} at {grid[np.argmax(e1)]:.1f} mm; mean control {ea.max():.1f} at {grid[np.argmax(ea)]:.1f} mm')
    for nm, ex in (('next-woman control', e1), ('mean of 37 controls', ea)):
        print(f'  TOL (mm) = smallest d with excess >= level x excess(cap), {nm}:')
        for cap in (20, 30, 40, 50, 'max'):
            print(f'     cap {str(cap):>3s}: ' + '  '.join(f'{int(l*100)}%: {tol(ex, cap, l):5.1f}' for l in (0.5, 0.8, 0.84, 0.9, 0.95)))
    if smin == 6.0:
        rng = np.random.default_rng(2); bt = {c: [] for c in (30, 50)}; bta = []
        for r in range(1000):
            ws = rng.integers(0, 38, 38); _, _, b1, ba = excess(PC, ws)
            for c in (30, 50): bt[c].append(tol(b1, c, 0.84))
            bta.append(tol(ba, 30, 0.84))
        for c in (30, 50): x = np.array(bt[c]); print(f'  bootstrap over women ({len(x)}), next-woman control, 84 % of cap {c}: median {np.median(x):.1f}, 90 % interval [{np.percentile(x, 5):.1f}, {np.percentile(x, 95):.1f}]')
        x = np.array(bta); print(f'  bootstrap over women ({len(x)}), mean control, 84 % of cap 30: median {np.median(x):.1f}, 90 % interval [{np.percentile(x, 5):.1f}, {np.percentile(x, 95):.1f}]')
