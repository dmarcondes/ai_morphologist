# tiny1.py : what the image holds under the strokes of paint, by stroke size -> stdout (work/tiny1.txt).
# For every stroke (8-connected component of mc_mask): m = max of the thin top-hat W (octave 0, noise units of the anamorphosis)
# over the stroke dilated by RAD px (argument, default 2). Control: the same strokes displaced by 60 px along the rows (kept when inside the breast, off paint).
# Prints, per class of equivalent diameter, the quantiles of m for strokes and control, and the fractions above 1.5, 2.5 (grain
# thresholds H1, H0), 4 and 6. Also the same at octave 1 (W of the 2x2-averaged image).
import sys, json, numpy as np
from multiprocessing import Pool
from scipy import ndimage as ndi
sys.path.insert(0, 'operators/final')
from detect import field, breast_mask, anamorphosis, disc, down2
RAD = int(sys.argv[1]) if len(sys.argv) > 1 else 2   # dilation (px) of the stroke
W = [f'w{i:02d}' for i in range(1, 39)]; IM = ['CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior']; BINS = (0, 0.2, 0.3, 0.5, 1.0, 99)


def one(job):
    w, im = job
    t = np.load(f'data/{w}/{im}_target.npz')['mc_mask'] > 0
    if not t.any(): return None
    a = np.load(f'data/{w}/{im}.npy'); px = json.load(open(f'data/{w}/{im}.json'))['pixel_size_mm']
    r0, r1, c0, c1 = field(a); a = a[r0:r1, c0:c1].astype(np.float32); t = t[r0:r1, c0:c1]; mm = breast_mask(a)
    sl, n = ndi.label(t, structure=np.ones((3, 3)))
    if n == 0: return None
    ar = ndi.sum(np.ones(sl.shape), sl, range(1, n+1)); diam = 2*np.sqrt(ar/np.pi)*px
    d, idx = ndi.distance_transform_edt(sl == 0, return_indices=True); near = np.where(d <= RAD, sl[idx[0], idx[1]], 0)
    ctl = np.roll(near, 60, axis=0); ctl[:60] = 0; ctl[~mm | (d <= RAD+4)] = 0
    out = []
    c = a; m_ = mm
    for k in (0, 1):
        J, S, _ = anamorphosis(c, m_, erode=max(4, 30//2**k)); Wt = J-ndi.grey_opening(J, footprint=disc(5))
        if k: Wt = np.kron(Wt, np.ones((2, 2), np.float32)); Wt = np.pad(Wt, ((0, a.shape[0]-Wt.shape[0]), (0, a.shape[1]-Wt.shape[1])))
        ms = ndi.maximum(Wt, near, range(1, n+1)); mc = ndi.maximum(Wt, ctl, range(1, n+1))
        ok = ndi.sum(ctl > 0, ctl, range(1, n+1)) >= 0.8*ndi.sum(near > 0, near, range(1, n+1))
        out.append((ms, mc, ok))
        c = down2(c); m_ = down2(m_.astype(np.float32)) > 0.99
    return diam, out


if __name__ == '__main__':
    with Pool(6) as p: res = [r for r in p.map(one, [(w, im) for w in W for im in IM]) if r is not None]
    diam = np.concatenate([r[0] for r in res])
    for k in (0, 1):
        ms = np.concatenate([r[1][k][0] for r in res]); mc = np.concatenate([r[1][k][1] for r in res]); ok = np.concatenate([r[1][k][2] for r in res])
        print(f'octave {k}: max of W over the stroke (+{RAD} px); strokes | control (displaced strokes)')
        for a, b in zip(BINS[:-1], BINS[1:]):
            s = (diam >= a) & (diam < b); x = ms[s]; y = mc[s & ok]
            print(f'  diameter [{a},{b}) mm: n {s.sum():4d} | quartiles {np.percentile(x, 25):5.1f} {np.median(x):5.1f} {np.percentile(x, 75):5.1f}'
                  f' | >=1.5: {np.mean(x >= 1.5):.2f} >=2.5: {np.mean(x >= 2.5):.2f} >=4: {np.mean(x >= 4):.2f} >=6: {np.mean(x >= 6):.2f}'
                  f' || control n {len(y):4d} quartiles {np.percentile(y, 25):5.1f} {np.median(y):5.1f} {np.percentile(y, 75):5.1f}'
                  f' | >=1.5: {np.mean(y >= 1.5):.2f} >=2.5: {np.mean(y >= 2.5):.2f} >=4: {np.mean(y >= 4):.2f} >=6: {np.mean(y >= 6):.2f}')
