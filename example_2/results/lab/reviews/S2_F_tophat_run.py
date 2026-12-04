# S2_F part 1, compute: size-selected top-hat dots on CIELAB L, per frame -> /tmp/S2/F/th/<fid>.npz
# (read-only on the lab)
import os, sys, numpy as np
from multiprocessing import Pool
from scipy import ndimage as ndi
from skimage import color
from skimage.morphology import disk, opening, closing
ROOT = '/lab'
OUT = '/tmp/S2/F/th'; os.makedirs(OUT, exist_ok=True)
SC = [1, 2, 3, 4, 6]

def one(fid):
    fn = f'{OUT}/{fid}.npz'
    if os.path.exists(fn): return fid
    L = color.rgb2lab(np.load(f'{ROOT}/data/{fid}/rgb.npy')).astype(np.float64)[..., 0]
    cache_o, cache_c = {}, {}
    def op(r):
        if r not in cache_o: cache_o[r] = opening(L, disk(r))
        return cache_o[r]
    def cl(r):
        if r not in cache_c: cache_c[r] = closing(L, disk(r))
        return cache_c[r]
    res = {}
    for s in SC:
        rl = 2 * s + 1
        rs = max(1, int(np.floor(0.5 * s + 0.5)))   # round half up: s=1->1, 2->1, 3->2, 4->2, 6->3
        wth = op(rs) - op(rl)
        bth = cl(rl) - cl(rs)
        for p, M in (('W', wth), ('B', bth)):
            mx = ndi.maximum_filter(M, size=5, mode='nearest')
            yy, xx = np.nonzero((M == mx) & (M > 1e-6))
            res[f'{p}{s}'] = np.stack([yy, xx, M[yy, xx]], 1).astype(np.float32)
    np.savez_compressed(fn, **res)
    return fid

if __name__ == '__main__':
    ids = ['f%04d' % i for i in range(1, 218)]
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 3
    with Pool(n) as P:
        for k, f in enumerate(P.imap_unordered(one, ids)):
            if k % 20 == 0: print(k, f, flush=True)
    print('done')
