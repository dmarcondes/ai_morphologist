"""A4: is the noise unit the same everywhere? Robust scale (1.4826 MAD) of Z = Hb / sigma(lev) (Hb = G1*c - G2*c,
lev = G8*c, (cen, sg) = detect.level_sigma on the eroded mask, as detect.anamorphosis) in classes of distance to the
breast edge, and (> 12 mm) in quartiles of texture energy E = G12*(|G2*c - G6*c| / sigma(lev)) and of lev.
Octave 0 (every 3rd pixel) and octave 2 (all pixels; c, mask down2 twice as detect.grains). -> /tmp/reviewM/null/A4.pkl"""
import json, pickle, os
import numpy as np
from scipy import ndimage as ndi
from null_common import detect, LAB, OUT

IMGS = [(w, im) for w in ['w04', 'w06', 'w13', 'w29', 'w10', 'w20', 'w02', 'w34'] for im in ['CC_recent', 'MLO_prior']]
DB = [(2, 6), (6, 12), (12, 25), (25, np.inf)]


def rscale(z):
    return float(1.4826*np.median(np.abs(z-np.median(z)))) if z.size >= 200 else np.nan


def crop(a):
    r0, r1, c0, c1 = detect.field(a)
    a = a[r0:r1, c0:c1].astype(np.float32)
    m = detect.breast_mask(a); ys, xs = np.nonzero(m); q = 2**detect.N_OCT
    y0, y1 = detect._fit(ys.min(), ys.max()+1, a.shape[0], q); x0, x1 = detect._fit(xs.min(), xs.max()+1, a.shape[1], q)
    return a[y0:y1, x0:x1], m[y0:y1, x0:x1]


def measure(c, mm, f, px, erode, step):
    G = lambda s: ndi.gaussian_filter(c, s)
    lev = G(8.0); g2 = G(2.0); Hb = G(1.0)-g2
    me = ndi.binary_erosion(mm, iterations=erode)
    if me.sum() < 10000: me = mm
    cen, sg = detect.level_sigma(Hb, lev, me)
    sig = np.interp(lev, cen, sg).astype(np.float32)
    Z = Hb/sig
    E = ndi.gaussian_filter(np.abs(g2-G(6.0))/sig, 12.0)
    del g2, Hb
    dsk = ndi.distance_transform_edt(np.pad(mm, 1, mode='edge'))[1:-1, 1:-1]*f*px
    sl = (slice(None, None, step), slice(None, None, step))
    z = Z[sl]; d = dsk[sl]; e = E[sl]; lv = lev[sl]; b = mm[sl]
    out = dict(all_eroded=rscale(Z[me][::step*step]), all_breast=rscale(z[b]))
    out['dist'] = [rscale(z[b & (d >= lo) & (d < hi)]) for lo, hi in DB]
    inner = b & (d > 12)
    zi, ei, li = z[inner], e[inner], lv[inner]
    for name, v in (('E', ei), ('lev', li)):
        qe = np.quantile(v, [0.25, 0.5, 0.75]); cl = np.searchsorted(qe, v, side='right')
        out[name] = [rscale(zi[cl == i]) for i in range(4)]
    return out


if __name__ == '__main__':
    res = {}
    f_out = f'{OUT}/A4.pkl'
    if os.path.exists(f_out): res = pickle.load(open(f_out, 'rb'))
    for w, im in IMGS:
        if (w, im) in res: continue
        a = np.load(f'{LAB}/data/{w}/{im}.npy'); px = json.load(open(f'{LAB}/data/{w}/{im}.json'))['pixel_size_mm']
        c, mm = crop(a); del a
        r0 = measure(c, mm, 1, px, 30, 3)
        for _ in range(2):
            c = detect.down2(c); mm = detect.down2(mm.astype(np.float32)) > 0.99
        r2 = measure(c.astype(np.float32), mm, 4, px, max(4, 30//4), 1)
        res[(w, im)] = {0: r0, 2: r2}
        pickle.dump(res, open(f_out, 'wb'))
        print(w, im, r0['dist'], r0['E'], r2['dist'], flush=True)
