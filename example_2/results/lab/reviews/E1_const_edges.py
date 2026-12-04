# Referee: effective blur sigma from edge profiles (erf fit), rgb grey and lwir scalar (item 4).
# Natural edges have their own width, so the lower percentiles of the fitted sigma bound the system blur.
import numpy as np, importlib.util
from scipy import ndimage as ndi
from scipy.optimize import curve_fit
from scipy.special import erf
L = '/lab'
spec = importlib.util.spec_from_file_location('lab_model_ro', f'{L}/operators/final/model.py')
M = importlib.util.module_from_spec(spec); spec.loader.exec_module(M)
rng = np.random.default_rng(1)
def model(s, a, b, c, sg): return a + b * erf((s - c) / (np.sqrt(2) * sg))
def edges(im, nper=250):
    gy = ndi.gaussian_filter(im, 0.7, order=(1, 0)); gx = ndi.gaussian_filter(im, 0.7, order=(0, 1)); g = np.hypot(gy, gx)
    thr = np.percentile(g, 99); cand = np.argwhere((g == ndi.maximum_filter(g, 7)) & (g > thr))
    cand = cand[(cand[:, 0] > 10) & (cand[:, 0] < im.shape[0] - 10) & (cand[:, 1] > 10) & (cand[:, 1] < im.shape[1] - 10)]
    if len(cand) > nper: cand = cand[rng.choice(len(cand), nper, replace=False)]
    s = np.linspace(-6, 6, 49); out = []
    for y, x in cand:
        ny, nx = gy[y, x] / g[y, x], gx[y, x] / g[y, x]
        # average 3 parallel profiles along the edge to reduce noise
        prof = np.mean([ndi.map_coordinates(im, [y + s * ny + t * nx, x + s * nx - t * ny], order=1) for t in (-1, 0, 1)], 0)
        try:
            p, _ = curve_fit(model, s, prof, p0=[prof.mean(), (prof[-1] - prof[0]) / 2, 0, 1], maxfev=2000)
            r = prof - model(s, *p)
            if abs(p[2]) < 2 and 0.1 < abs(p[3]) < 6 and np.std(r) < 0.15 * abs(p[1]): out.append(abs(p[3]))
        except Exception: pass
    return out
res = {'rgb': [], 'lw': []}
for i in rng.choice(np.arange(1, 218), 60, replace=False):
    rgb = np.load(f'{L}/data/f{i:04d}/rgb.npy').astype(np.float64).mean(2); lw = M.thermal_scalar(np.load(f'{L}/data/f{i:04d}/lwir.npy')).astype(np.float64)
    res['rgb'] += edges(rgb); res['lw'] += edges(lw)
txt = []
for k, v in res.items():
    v = np.array(v); txt.append(f'{k}: {len(v)} edges fitted; erf sigma pct 5,10,25,50 = ' + ', '.join('%.2f' % x for x in np.percentile(v, [5, 10, 25, 50])) + ' px')
print('\n'.join(txt)); open('/tmp/revE_const/edges.txt', 'w').write('\n'.join(txt))
