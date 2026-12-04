# tiny2.py : are the smallest strokes of paint (equivalent diameter < 0.2 mm, 1-7 px) visible in the raw pixels? -> stdout (work/tiny2.txt)
# z = (a - median 5x5 of a) / sigma(level), sigma = level-conditional 1.4826 MAD of the residual (no smoothing at all).
# For every stroke: max of z over the stroke dilated by RAD px (1 and 3); control = the same strokes displaced by 60 px.
# Also the mean of z over the stroke itself (a sum statistic, sensitive to faint extended signal).
import sys, json, numpy as np
from multiprocessing import Pool
from scipy import ndimage as ndi
sys.path.insert(0, 'operators/final')
from detect import field, breast_mask, level_sigma
W = [f'w{i:02d}' for i in range(1, 39)]; IM = ['CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior']


def one(job):
    w, im = job
    t = np.load(f'data/{w}/{im}_target.npz')['mc_mask'] > 0
    if not t.any(): return None
    a = np.load(f'data/{w}/{im}.npy'); px = json.load(open(f'data/{w}/{im}.json'))['pixel_size_mm']
    r0, r1, c0, c1 = field(a); a = a[r0:r1, c0:c1].astype(np.float32); t = t[r0:r1, c0:c1]; mm = breast_mask(a)
    sl, n = ndi.label(t, structure=np.ones((3, 3)))
    ar = ndi.sum(np.ones(sl.shape), sl, range(1, n+1)); tiny = np.nonzero(2*np.sqrt(ar/np.pi)*px < 0.2)[0]+1
    if len(tiny) == 0: return None
    R = a-ndi.median_filter(a, size=5); lev = ndi.gaussian_filter(a, 8.0)
    cen, sg = level_sigma(R, lev, ndi.binary_erosion(mm, iterations=30)); z = R/np.interp(lev, cen, sg)
    d, idx = ndi.distance_transform_edt(sl == 0, return_indices=True); out = []
    for rad in (0, 1, 3):
        near = np.where(d <= rad, sl[idx[0], idx[1]], 0); ctl = np.roll(near, 60, axis=0); ctl[:60] = 0; ctl[~mm | (d <= rad+4)] = 0
        f = ndi.mean if rad == 0 else ndi.maximum
        ok = ndi.sum(ctl > 0, ctl, tiny) >= 0.8*ndi.sum(near > 0, near, tiny)
        out.append((np.asarray(f(z, near, tiny)), np.asarray(f(z, ctl, tiny))[ok]))
    return out


if __name__ == '__main__':
    with Pool(6) as p: res = [r for r in p.map(one, [(w, im) for w in W for im in IM]) if r is not None]
    for i, name in enumerate(('mean of z over the stroke', 'max of z, stroke + 1 px', 'max of z, stroke + 3 px')):
        x = np.concatenate([r[i][0] for r in res]); y = np.concatenate([r[i][1] for r in res]); y = y[np.isfinite(y)]
        qs = (10, 25, 50, 75, 90, 97)
        print(f'{name}: strokes n {len(x)} percentiles {qs}: {np.round(np.percentile(x, qs), 2)} | control n {len(y)}: {np.round(np.percentile(y, qs), 2)}')
