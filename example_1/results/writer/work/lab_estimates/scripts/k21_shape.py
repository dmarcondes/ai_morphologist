# k21_shape.py [grtag=b3] : K21, the pooled SHAPE of the tail of the grain contrasts. Per cell (octaves 0-1 x three lengths): G(x) = share of
# the tissue grains above T0 whose normalised excess (T - T0)/b is >= x, pooled over the 76 prior images (grains >= 8 px from paint, not held
# by a body), b the image's shrunk scale (K6). Tabulated at step 0.5 up to the last x with >= 20 pooled grains.
# -> work/r2/k21_G.json {cell: [ln G at x = 0, 0.5, ...]} and the python literal for particles.G_SHAPE; table against exp(-x).
import sys, json, pickle, numpy as np
from scipy import ndimage as ndi
sys.path.insert(0, '/lab_writer/writer/work/lab_estimates/scripts')
from objlib import *
tag = sys.argv[1] if len(sys.argv) > 1 else 'b3'; TL = particles.TL; particles.SHRINK = True; STEP = 0.5; NMIN = 20
X = {(k, j): [] for k in range(2) for j in range(3)}; nimg = 0
for w in WOMEN:
    G = pickle.load(open(f'/lab_writer/lab/work/r2/gr_{tag}/{w}.pkl', 'rb'))
    for im in IM[2:]:
        gr, geo = G[im]; mm = np.load(f'/lab_writer/data/{w}/{im}_target.npz')['mc_mask'] > 0; nimg += 1
        yy = np.clip(np.round(gr[:, 0]).astype(int), 0, mm.shape[0]-1); xx = np.clip(np.round(gr[:, 1]).astype(int), 0, mm.shape[1]-1)
        tissue = ~(ndi.binary_dilation(mm, iterations=8)[yy, xx] if mm.any() else np.zeros(len(gr), bool)) & (gr[:, C['body']] == 0)
        for k in range(2):
            ok = gr[:, C['oct']] == k
            for j, L in enumerate(TL):
                v = gr[ok, C[L]]; N, b = particles.tail_fit(v, cell=(k, j)); t = tissue[ok] & (v >= particles.T0)
                X[(k, j)].append((v[t]-particles.T0)/b)
out = {}
print(f'{nimg} prior images. ln G per cell at x = 0, 1, 2, ... (exponential: -x); n = pooled tissue grains above T0; x_max = last tabulated x')
for c in X:
    x = np.sort(np.concatenate(X[c])); n = len(x); xmax = STEP*np.floor(x[-NMIN]/STEP); grid = np.arange(0, xmax+STEP/2, STEP)
    lg = np.log((n-np.searchsorted(x, grid, side='left'))/n); out['%d,%d' % c] = [round(float(v), 4) for v in lg]
    print('  (%d, %s) n %7d x_max %4.1f | ' % (c[0], TL[c[1]], n, xmax) + ' '.join('%.2f' % v for v in lg[::2]) + ' | slope over the last two units %.2f' % ((lg[-5]-lg[-1])/2))
json.dump(out, open(f'/lab_writer/writer/work/lab_estimates/k21_G_{tag}.json', 'w'))
print('\nG_SHAPE = {' + ',\n           '.join('(%s): (%s)' % (c.replace(',', ', '), ', '.join('%.3f' % v for v in out[c])) for c in out) + '}')
