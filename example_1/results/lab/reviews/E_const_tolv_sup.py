# E_const_tolv_sup.py (evidence referee): TOL_V = 20 mm (tv7.py part (a): 14 of 17 target pairs within 20 mm) and SUP = 15 mm
# (facts.py: median equivalent diameter of the target regions 16.7 mm). From the region masks only. Reads only; prints.
import sys, json, numpy as np
from scipy import ndimage as ndi
from scipy.stats import binom
LAB = '/lab'
sys.path.insert(0, '/tmp/reviewE/constants/run/work/lab')
from geom import nipple
W = [f'w{i:02d}' for i in range(1, 39)]
d = []; diam = []; feret = []; rad_max = []
for w in W:
    T = {}
    for v in ('CC', 'MLO'):
        im = v+'_recent'; rm = np.load(f'{LAB}/data/{w}/{im}_target.npz')['region_mask'] > 0; px = json.load(open(f'{LAB}/data/{w}/{im}.json'))['pixel_size_mm']
        z = np.load(f'{LAB}/work/gr7/{w}_{im}.npz'); nip, side = nipple(z['d'] > 0, float(z['q'])); off = z['off'].astype(float)
        lab, n = ndi.label(rm); T[v] = []
        for k in range(1, n+1):
            yy, xx = np.nonzero(lab == k); c = np.array([yy.mean(), xx.mean()])
            T[v].append(float(np.hypot(*((c-off+0.5)*px-nip))))
            diam.append(2*np.sqrt(len(yy)/np.pi)*px)
            b = np.c_[yy, xx][::max(1, len(yy)//4000)]; rad_max.append(np.hypot(*(b-c).T).max()*px)
            # Feret diameter (max distance between boundary points)
            bd = np.c_[np.nonzero(lab[yy.min():yy.max()+1, xx.min():xx.max()+1] == k)]
            e = bd[::max(1, len(bd)//1500)]; feret.append(np.sqrt(((e[:, None, :]-e[None, :, :])**2).sum(-1)).max()*px)
    if len(T['CC']) == 1 and len(T['MLO']) == 1: d.append(T['CC'][0]-T['MLO'][0])
d = np.abs(np.array(d)); n = len(d); diam = np.array(diam); feret = np.array(feret); rad_max = np.array(rad_max)
print(f'TOL_V: {n} women, |CC-MLO nipple distance| sorted:', np.round(np.sort(d), 1))
print(f'  within 20 mm: {(d <= 20).sum()} of {n} = {(d <= 20).mean():.3f}; median {np.median(d):.1f}')
for qn in (0.5, 0.75, 0.8235, 0.9):
    print(f'  empirical quantile {qn:.4f}: {np.quantile(d, qn, method="inverted_cdf"):.1f} mm (linear {np.quantile(d, qn):.1f})')
rng = np.random.default_rng(4); bq = np.array([np.quantile(rng.choice(d, n), 14/17, method='inverted_cdf') for _ in range(10000)])
print(f'  bootstrap (10000) of the 82.4 % quantile (inverted cdf): median {np.median(bq):.1f}, 90 % interval [{np.percentile(bq, 5):.1f}, {np.percentile(bq, 95):.1f}]')
bq2 = np.array([np.quantile(rng.choice(d, n), 14/17) for _ in range(10000)])
print(f'  bootstrap (10000) of the 82.4 % quantile (linear interp.): 90 % interval [{np.percentile(bq2, 5):.1f}, {np.percentile(bq2, 95):.1f}]')
# distribution-free CI for the 82 % quantile from order statistics: P(X_(r) <= q <= X_(s))
ds = np.sort(d); best = None
for r in range(1, n+1):
    for s in range(r, n+1):
        cov = binom.cdf(s-1, n, 14/17)-binom.cdf(r-1, n, 14/17)
        if cov >= 0.90 and (best is None or s-r < best[1]-best[0]): best = (r, s, cov)
if best: print(f'  order-statistic CI for the 82.4 % quantile: [X_({best[0]}), X_({best[1]})] = [{ds[best[0]-1]:.1f}, {ds[best[1]-1]:.1f}] mm, coverage {best[2]:.3f}')
else: print('  order-statistic CI at 90 %: not attainable with n =', n, '(upper end beyond the sample max)')
for r in range(1, n+1):
    cov = 1-binom.cdf(r-1, n, 14/17)
    if cov < 0.95: print(f'  one-sided 95 % lower bound for the 82.4 % quantile: X_({r-1}) = {ds[r-2]:.1f} mm'); break
pb = np.array([(rng.choice(d, n) <= 20).mean() for _ in range(10000)])
from scipy.stats import beta
k20 = int((d <= 20).sum())
print(f'  coverage of 20 mm: {k20}/{n}, bootstrap 90 % [{np.percentile(pb, 5):.2f}, {np.percentile(pb, 95):.2f}]; Clopper-Pearson 90 % [{beta.ppf(0.05, k20, n-k20+1):.2f}, {beta.ppf(0.95, k20+1, n-k20):.2f}]')
print(f'\nSUP: {len(diam)} regions, equivalent diameter (mm): min {diam.min():.1f} q25 {np.percentile(diam, 25):.1f} median {np.median(diam):.1f} q75 {np.percentile(diam, 75):.1f} max {diam.max():.1f}')
print(f'  Feret (max) diameter: min {feret.min():.1f} median {np.median(feret):.1f} max {feret.max():.1f}')
print(f'  fraction of regions with equivalent diameter > 15 mm: {(diam > 15).mean():.2f}; with Feret > 15 mm: {(feret > 15).mean():.2f}; > 15 - 4 mm (2 mm slack each side): {(diam > 11).mean():.2f}')
print(f'  two answer centroids can both find (lie within 2 mm of) one target when they are up to Feret + 4 mm apart: median {np.median(feret)+4:.1f}, max {feret.max()+4:.1f}')
