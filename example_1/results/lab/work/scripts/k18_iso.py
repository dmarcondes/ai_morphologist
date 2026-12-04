# k18_iso.py [grtag=x1] : K18, the isolated tiny strokes (E §5: strokes under 0.2 mm with no other paint within 6 px; E counts 108, AUC 0.57).
#  Statistic: the operator's own, the best object score S (particles.objects on the cached grains) with seed within RAD px of the stroke;
#  no object there = floor. Control: the same place displaced by 60 px up and down (inside the breast, no paint within 8 px).
#  -> counts, AUC, share above the control 95th percentile, answers (S >= ln 7) on strokes and on controls; the same for the tiny strokes that
#  are NOT isolated (paint masked: only objects whose seed is nearer this stroke than any other paint); where the isolated ones lie.
import sys, json, pickle, math, numpy as np
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
sys.path.insert(0, 'work/scripts')
from objlib import *
tag = sys.argv[1] if len(sys.argv) > 1 else 'x1'; RAD = 2.0; FLOOR = -9.0; rows = []; ctl = []
for w in WOMEN:
    D = load(tag, w)
    for im in IM:
        tg = np.load(f'data/{w}/{im}_target.npz'); mm = tg['mc_mask'] > 0
        if not mm.any(): continue
        d = D[im]; px = d['px']; sl, n = ndi.label(mm, structure=np.ones((3, 3))); ar = np.bincount(sl.ravel())[1:]; dia = 2*np.sqrt(ar/np.pi)*px
        cen = np.array(ndi.center_of_mass(mm, sl, range(1, n+1))); inreg = ndi.maximum(tg['region_mask'] > 0, sl, range(1, n+1)).astype(bool)
        dist, idx = ndi.distance_transform_edt(~mm, return_indices=True); near = sl[idx[0], idx[1]]
        tree = cKDTree(d['o'][:, :2]) if len(d['o']) else None; inside = d['geo']['d'] > 0 if 'd' in d['geo'] else None
        for i in np.nonzero(dia < 0.2)[0]:
            other = ndi.binary_dilation(sl == i+1, iterations=6)[max(0, int(cen[i, 0])-12):int(cen[i, 0])+13, max(0, int(cen[i, 1])-12):int(cen[i, 1])+13] & \
                    (mm & (sl != i+1))[max(0, int(cen[i, 0])-12):int(cen[i, 0])+13, max(0, int(cen[i, 1])-12):int(cen[i, 1])+13]
            iso = not other.any(); s = FLOOR
            if tree is not None:
                for j in tree.query_ball_point(cen[i], RAD+math.sqrt(ar[i]/math.pi)):
                    y, x = np.clip(np.round(d['o'][j, :2]).astype(int), 0, np.array(mm.shape)-1)
                    if near[y, x] == i+1: s = max(s, d['S'][j])
            rows.append((iso, dia[i], inreg[i], im.endswith('recent'), s, ar[i], WOMEN.index(w), IM.index(im), cen[i, 0], cen[i, 1]))
            for sh in (-60, 60):
                c = cen[i]+(sh, 0); y, x = int(round(c[0])), int(round(c[1]))
                if not (0 <= y < mm.shape[0]) or dist[y, x] < 8: continue
                g = d['geo']; yy = (y-g['off'][0])//g.get('f', 1) if 'off' in g else y
                s2 = FLOOR
                if tree is not None:
                    js = tree.query_ball_point(c, RAD+math.sqrt(ar[i]/math.pi))
                    if js: s2 = max(d['S'][j] for j in js)
                ctl.append((iso, s2))
T = np.array(rows, float); Cn = np.array(ctl, float); thr = math.log(7)
def auc(x, y):
    x = np.asarray(x); y = np.asarray(y); return float(((x[:, None] > y[None, :]).mean()+0.5*(x[:, None] == y[None, :]).mean()))
def boot(x, y, n=1000, rng=np.random.default_rng(0)):
    v = [auc(x[rng.integers(0, len(x), len(x))], y[rng.integers(0, len(y), len(y))]) for _ in range(n)]; return np.quantile(v, (.05, .95))
print('strokes under 0.2 mm: %d; isolated (no other paint within 6 px): %d; of the isolated: in a target region %d, on recent images %d, single pixel %d' % (len(T), T[:, 0].sum(), (T[:, 0]*T[:, 2]).sum(), (T[:, 0]*T[:, 3]).sum(), ((T[:, 0] > 0) & (T[:, 5] == 1)).sum()))
for nm, sel, cs in (('isolated', T[:, 0] > 0, Cn[:, 0] > 0), ('not isolated (other paint within 6 px)', T[:, 0] == 0, Cn[:, 0] == 0)):
    x = T[sel, 4]; y = Cn[cs, 1]; q95 = np.quantile(y, 0.95); b = boot(x, y)
    print('%s: n %d, controls %d' % (nm, len(x), len(y)))
    print('   an object (any score) at the stroke: %.3f | at the control %.3f' % ((x > FLOOR).mean(), (y > FLOOR).mean()))
    print('   AUC of the best object score, stroke against control: %.3f (90 %% %.3f - %.3f); share above the control 95th percentile (%.2f): %.3f' % (auc(x, y), *b, q95, (x > q95).mean()))
    print('   answers (S >= ln 7): %d of %d strokes (%.3f) | %d of %d controls (%.3f)' % ((x >= thr).sum(), len(x), (x >= thr).mean(), (y >= thr).sum(), len(y), (y >= thr).mean()))
    print('   S >= 0: %.3f | %.3f;  S >= 4: %.3f | %.3f' % ((x >= 0).mean(), (y >= 0).mean(), (x >= 4).mean(), (y >= 4).mean()))
iso = T[T[:, 0] > 0]
print('isolated tiny strokes answered (S >= ln 7): woman image (y, x) diameter mm, pixels, S, in target region')
for r in iso[iso[:, 4] >= thr]:
    print('   %s %s (%d,%d) %.2f mm %d px S %.1f %s' % (WOMEN[int(r[6])], IM[int(r[7])], r[8], r[9], r[1], r[5], r[4], 'region' if r[2] else '-'))
print('isolated tiny strokes per image kind: recent with target region %d, recent without %d, prior %d' % (((iso[:, 3] > 0) & (iso[:, 2] > 0)).sum(), ((iso[:, 3] > 0) & (iso[:, 2] == 0)).sum(), (iso[:, 3] == 0).sum()))
