# k18_iso2.py : K18, the isolated tiny strokes with a continuous statistic (k18_iso.py shows that only 3 % of them carry an object at all, so
#  the object score is tied at its floor). Statistic: the maximum, within RAD px of the stroke, of the thin top-hat of the anamorphosed image
#  (J - opening by a 5x5 square, in noise units: the first measurement of the operator, before any threshold). Control: the same set displaced
#  by 60 px up and down, inside the breast, no paint within 8 px. Isolated = no other paint within 6 px of the stroke.
#  -> AUC with bootstrap interval, share above the control 95th percentile, by isolation, by image kind and by number of pixels.
import sys, json, math, numpy as np
from scipy import ndimage as ndi
sys.path.insert(0, 'work/scripts')
from k1_lib import *
rows = []; ctl = []
for w in WOMEN:
    for im in IM:
        tg = np.load(f'data/{w}/{im}_target.npz'); mm = tg['mc_mask'] > 0
        if not mm.any(): continue
        p = prep(w, im); J = p['J']; oy, ox = p['off']; px = p['px']; TH = J-ndi.grey_opening(J, size=5); H, Wd = J.shape
        sl, n = ndi.label(mm, structure=np.ones((3, 3))); ar = np.bincount(sl.ravel())[1:]; dia = 2*np.sqrt(ar/np.pi)*px
        inreg = ndi.maximum(tg['region_mask'] > 0, sl, range(1, n+1)).astype(bool); dist = ndi.distance_transform_edt(~mm); ob = ndi.find_objects(sl)
        for i in np.nonzero(dia < 0.2)[0]:
            s = ob[i]; y0, y1, x0, x1 = s[0].start, s[0].stop, s[1].start, s[1].stop; a0, a1, b0, b1 = max(0, y0-10), y1+10, max(0, x0-10), x1+10
            me = sl[a0:a1, b0:b1] == i+1; dme = ndi.distance_transform_edt(~me); iso = not (mm[a0:a1, b0:b1] & ~me & (dme <= 6)).any()
            for rad in (0, 2):
                fp = dme <= rad; yy, xx = np.nonzero(fp); yy = yy+a0-oy; xx = xx+b0-ox; ok = (yy >= 0) & (yy < H) & (xx >= 0) & (xx < Wd)
                if not ok.any() or not p['mask'][yy[ok], xx[ok]].all(): continue
                rows.append((rad, iso, ar[i], inreg[i], im.endswith('recent'), TH[yy[ok], xx[ok]].max()))
                for sh in (-60, 60):
                    y2 = yy+sh; ok2 = (y2 >= 0) & (y2 < H) & (xx >= 0) & (xx < Wd)
                    if not ok2.all() or not p['mask'][y2, xx].all() or (dist[np.clip(y2+oy, 0, mm.shape[0]-1), xx+ox] < 8).any(): continue
                    ctl.append((rad, iso, ar[i], TH[y2, xx].max()))
T = np.array(rows, float); Cn = np.array(ctl, float); rng = np.random.default_rng(0)
def auc(x, y): return float((x[:, None] > y[None, :]).mean()+0.5*(x[:, None] == y[None, :]).mean())
def line(nm, x, y):
    if len(x) < 5 or len(y) < 5: return
    b = np.quantile([auc(x[rng.integers(0, len(x), len(x))], y[rng.integers(0, len(y), len(y))]) for _ in range(1000)], (.05, .95)); q = np.quantile(y, .95)
    print('   %-46s n %3d controls %3d | AUC %.3f (90 %% %.3f - %.3f) | above control 95th pct: %.3f | median %.2f vs %.2f' % (nm, len(x), len(y), auc(x, y), *b, (x > q).mean(), np.median(x), np.median(y)))
for rad in (0, 2):
    print('maximum of the thin top-hat (noise units) over the stroke dilated by %d px' % rad)
    t = T[T[:, 0] == rad]; c = Cn[Cn[:, 0] == rad]
    line('all strokes under 0.2 mm', t[:, 5], c[:, 3])
    line('not isolated', t[t[:, 1] == 0, 5], c[c[:, 1] == 0, 3]); line('isolated', t[t[:, 1] > 0, 5], c[c[:, 1] > 0, 3])
    line('isolated, 1 px', t[(t[:, 1] > 0) & (t[:, 2] == 1), 5], c[(c[:, 1] > 0) & (c[:, 2] == 1), 3])
    line('isolated, 2-3 px', t[(t[:, 1] > 0) & (t[:, 2] >= 2) & (t[:, 2] <= 3), 5], c[(c[:, 1] > 0) & (c[:, 2] >= 2) & (c[:, 2] <= 3), 3])
    line('isolated, 4 px or more', t[(t[:, 1] > 0) & (t[:, 2] >= 4), 5], c[(c[:, 1] > 0) & (c[:, 2] >= 4), 3])
    line('isolated, recent images', t[(t[:, 1] > 0) & (t[:, 4] > 0), 5], c[c[:, 1] > 0, 3]); line('isolated, in a target region', t[(t[:, 1] > 0) & (t[:, 3] > 0), 5], c[c[:, 1] > 0, 3])
    line('isolated, outside target regions', t[(t[:, 1] > 0) & (t[:, 3] == 0), 5], c[c[:, 1] > 0, 3])
