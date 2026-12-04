# Referee: what rank01 (4096-bin histogram) allows as weight, and where the cap 5 bites (item 7).
# Recomputes only the gradient-energy maps (trace of J and S) with the lab's own whiten/rank01, no detection.
import numpy as np, importlib.util
from scipy import ndimage as ndi
L = '/lab'
spec = importlib.util.spec_from_file_location('lab_model_ro', f'{L}/operators/final/model.py')
M = importlib.util.module_from_spec(spec); spec.loader.exec_module(M)
rng = np.random.default_rng(2); ids = sorted(rng.choice(np.arange(1, 218), 40, replace=False))
rows = []
def trJ(ch, s):
    J = 0
    for c in ch: J = J + ndi.gaussian_filter(c, s, order=(1, 0)) ** 2 + ndi.gaussian_filter(c, s, order=(0, 1)) ** 2
    return J
def trS(ch, s):
    S = 0
    for c in ch:
        hxx = ndi.gaussian_filter(c, s, order=(0, 2)); hyy = ndi.gaussian_filter(c, s, order=(2, 0)); hxy = ndi.gaussian_filter(c, s, order=(1, 1))
        S = S + hxx ** 2 + hyy ** 2 + 2 * hxy ** 2
    return S
for i in ids:
    rgb = np.load(f'{L}/data/f{i:04d}/rgb.npy'); lw = np.load(f'{L}/data/f{i:04d}/lwir.npy')
    Y = M.whiten(rgb); ch = [Y[..., c] for c in range(3)]; T = M.thermal_scalar(lw)
    for nm, tr in [('V-J', trJ(ch, 1.0)), ('V-S', trS(ch, 1.0)), ('Th-J', trJ([T], 2.0))]:
        r = M.rank01(tr); w = -np.log(1 - r + 1e-6)
        h, e = np.histogram(tr, bins=4096); ex = -np.log(1 - np.sort(tr.ravel()).searchsorted(tr.ravel(), 'right') / tr.size + 1e-6)
        rows.append((nm, w.max(), np.mean(w > 5), np.mean(w > np.log(4096)), h.max() / tr.size, h[0] / tr.size, np.sum(h > 0),
                     np.abs(w - ex.reshape(w.shape))[w <= 5].max(), np.median(w), np.mean(w)))
rows_a = {}
for r in rows: rows_a.setdefault(r[0], []).append(r[1:])
out = ['rank01 bins are equal-width in energy between the frame min and max; the cdf at the frame maximum is 1, so w(max) = -ln(1e-6) = %.1f' % (-np.log(1e-6)),
       'ln 4096 = %.2f ; exp(-5) = %.4f (top %.2f%%)' % (np.log(4096), np.exp(-5), 100 * np.exp(-5))]
for k, v in rows_a.items():
    v = np.array(v)
    out.append(f'{k}: over {len(v)} frames: max uncapped w median {np.median(v[:,0]):.1f} (range {v[:,0].min():.1f}-{v[:,0].max():.1f}); frac w>5 median {np.median(v[:,1])*100:.2f}% '
               f'(range {v[:,1].min()*100:.2f}-{v[:,1].max()*100:.2f}%); frac w>ln4096 {np.median(v[:,2])*100:.3f}%; largest single bin holds {np.median(v[:,3])*100:.1f}% of pixels '
               f'(first bin {np.median(v[:,4])*100:.1f}%); occupied bins {np.median(v[:,5]):.0f}/4096; max |w(rank01) - w(exact rank)| for w<=5: {np.median(v[:,6]):.3f} nats; '
               f'mean of uncapped w {np.median(v[:,8]):.2f}, mean of capped min(w,5) = approx {1-np.exp(-5):.3f} for Exp(1)')
print('\n'.join(out)); open('/tmp/revE_const/wcap.txt', 'w').write('\n'.join(out))
