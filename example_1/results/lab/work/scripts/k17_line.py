# k17_line.py [grtag=b3] : K17, measurement of "the object lies on a line of the tissue" (vessel wall, duct, fibre). J = the anamorphosed image
# at octave 1 (0.14 mm). At a point p and for 16 directions: the mean of J on the two arms t in [G, L] and [-L, -G] of the line through p
# (L = 5 mm, G = 1 mm: the object itself is left out). A line passing THROUGH p has both arms bright:
#     Lambda(p) = max_theta min(arm-, arm+)  -  median_theta mean(arm-, arm+)      (noise units)
# Null: Lambda at 3000 random points of the zone (distance to the breast edge >= 6 mm) of the same image; p_line = share of them >= Lambda(p).
# -> work/r2/k17_line_<tag>.npy rows (w, image, y, x, S, area, paint, in target region, Lambda, p_line, theta index); stdout: tables
import sys, math, numpy as np
sys.path.insert(0, 'work/scripts')
from objlib import *
from scipy import ndimage as ndi
tag = sys.argv[1] if len(sys.argv) > 1 else 'b3'; L_MM, G_MM, ND = 5.0, 1.0, 16; rng = np.random.default_rng(0); rows = []


def lam(J, py, px_, pitch):
    t = np.arange(int(round(G_MM/pitch)), int(round(L_MM/pitch))+1); out = np.zeros((len(py), ND, 2), np.float32); H, W = J.shape
    for j in range(ND):
        th = math.pi*j/ND; dy, dx = math.sin(th), math.cos(th)
        for s, sg in enumerate((1, -1)):
            yy = np.clip(np.round(py[:, None]+sg*t[None, :]*dy).astype(int), 0, H-1); xx = np.clip(np.round(px_[:, None]+sg*t[None, :]*dx).astype(int), 0, W-1)
            out[:, j, s] = J[yy, xx].mean(1)
    both = out.min(2); ref = np.median(out.mean(2), 1)
    return both.max(1)-ref, both.argmax(1)


for w in WOMEN:
    Lw = load(tag, w)
    for im in IM:
        d = Lw[im]; a = np.load(f'data/{w}/{im}.npy'); px = d['px']; r0, r1, c0, c1 = detect.field(a); c = a[r0:r1, c0:c1].astype(np.float32)
        m = detect.breast_mask(c, px); c1_ = detect.down2(c); m1 = detect.down2(m.astype(np.float32)) > 0.99
        J = detect.anamorphosis(c1_, m1, erode=15)[0]; pitch = 2*px
        dsk = ndi.distance_transform_edt(m1)*pitch; zy, zx = np.nonzero(dsk >= 6.0)
        if len(zy) < 3000: continue
        k = rng.choice(len(zy), 3000, replace=False); l0 = np.sort(lam(J, zy[k].astype(float), zx[k].astype(float), pitch)[0])
        s = np.nonzero((d['S'] >= -3) & (d['o'][:, C['dskin']] >= 6.0))[0]
        if len(s) == 0: continue
        py = (d['c'][s, 0]-r0+0.5)/2-0.5; px_ = (d['c'][s, 1]-c0+0.5)/2-0.5; lv, th = lam(J, py, px_, pitch)
        pl = 1-np.searchsorted(l0, lv, side='left')/len(l0)
        for i, ii in enumerate(s): rows.append((int(w[1:]), IM.index(im), d['o'][ii, 0], d['o'][ii, 1], d['S'][ii], d['A'][ii], d['paint'][ii], d['inreg'][ii], lv[i], max(pl[i], 1/3000), th[i]))
    print(w, end=' ', flush=True)
X = np.array(rows, float); np.save(f'work/r2/k17_line_{tag}.npy', X)
print('\nobjects (S >= -3, zone): n | share with p_line <= 0.5, 0.2, 0.1, 0.05, 0.01 (uniform under "placed independently of the lines")')
ans = X[:, 4] >= math.log(7)
for nm, s in (('recent, in target regions, answers', (X[:, 1] < 2) & (X[:, 7] == 1) & ans), ('recent, in target regions, below', (X[:, 1] < 2) & (X[:, 7] == 1) & ~ans),
              ('painted outside target regions, answers', (X[:, 7] == 0) & (X[:, 6] == 1) & ans), ('painted outside target regions, below', (X[:, 7] == 0) & (X[:, 6] == 1) & ~ans),
              ('unpainted, answers', (X[:, 6] <= 0) & ans), ('unpainted, below', (X[:, 6] <= 0) & ~ans)):
    print('  %-42s %5d | ' % (nm, s.sum())+' '.join('%.2f' % (X[s, 9] <= q).mean() for q in (0.5, 0.2, 0.1, 0.05, 0.01)))
PL = (('w23', 0, 2462, 1164), ('w12', 0, 3320, 2846), ('w12', 2, 3256, 2832), ('w36', 2, 1728, 944), ('w28', 0, 2186, 100), ('w15', 1, 1767, 2263), ('w03', 0, 1222, 286), ('w02', 0, 1548, 583), ('w14', 1, 2759, 1058), ('w14', 1, 2386, 1298),
      ('w17', 1, 3034, 1649), ('w34', 0, 2877, 1635), ('w10', 1, 756, 2483), ('w32', 0, 2299, 2189), ('w25', 1, 2534, 1151), ('w02', 1, 413, 478))
for (w, im, y, x) in PL:
    s = (X[:, 0] == int(w[1:])) & (X[:, 1] == im) & (np.hypot(X[:, 2]-y, X[:, 3]-x)*0.07 <= 6)
    print(w, IM[im], (y, x), 'objects within 6 mm: %d; p_line:' % s.sum(), ' '.join('%.3f' % v for v in np.sort(X[s, 9])), '| directions', ' '.join('%d' % v for v in X[s, 10][np.argsort(X[s, 9])]))
