# k14_measure.py refdir dir [dir ...] : K14 at the level of the calcification answers. For each run against the reference run: answers (score >=
# mc_threshold) removed and added (matched within 3 px), on paint (within 4 px of a stroke) or away, with the list of the removed answers on paint;
# the fate of the answers within 1 mm of the field border of the reference and of the named fold / nipple / border answers. -> stdout
import sys, json, pickle, numpy as np
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
IM = ['CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior']; WOMEN = ['w%02d' % i for i in range(1, 39)]
NAMED = [('w10', 'MLO_recent', 636, 2380, 'fold apex'), ('w25', 'MLO_prior', 88, 1212, 'fold apex'), ('w36', 'MLO_recent', 2272, 1308, 'nipple'),
         ('w19', 'CC_recent', 995, 3320, 'border, on paint'), ('w35', 'MLO_recent', 3315, 3324, 'border, speck'), ('w21', 'MLO_prior', 2512, 8, 'border, speck'),
         ('w27', 'MLO_prior', 1386, 3316, 'border, dense texture'), ('w38', 'MLO_prior', 1744, 3316, 'border, dense texture'), ('w10', 'MLO_recent', 172, 3316, 'border, dense texture')]
def mcs(d, w, im):
    o = pickle.load(open(f'{d}/{w}.pkl', 'rb'))[im]; mc = np.asarray(o['mc']).reshape(-1, 3); return mc[mc[:, 2] >= o['mc_threshold']]
ref = sys.argv[1]
paint = {}
for d in sys.argv[2:]:
    rem = [0, 0]; add = [0, 0]; lost = []; nb = 0; nbrem = 0; named = {}
    for w in WOMEN:
        for im in IM:
            a = mcs(ref, w, im); b = mcs(d, w, im)
            if (w, im) not in paint:
                tg = np.load(f'data/{w}/{im}_target.npz')['mc_mask'] > 0
                paint[(w, im)] = (ndi.distance_transform_edt(~tg) <= 4) if tg.any() else np.zeros(tg.shape, bool)
            P = paint[(w, im)]; sh = P.shape; px = json.load(open(f'data/{w}/{im}.json'))['pixel_size_mm']
            on = lambda m: P[np.clip(np.round(m[:, 0]).astype(int), 0, sh[0]-1), np.clip(np.round(m[:, 1]).astype(int), 0, sh[1]-1)]
            da = cKDTree(b[:, :2]).query(a[:, :2])[0] if len(b) and len(a) else np.full(len(a), np.inf)
            db = cKDTree(a[:, :2]).query(b[:, :2])[0] if len(b) and len(a) else np.full(len(b), np.inf)
            ra = da > 3; rb = db > 3; oa = on(a) if len(a) else np.zeros(0, bool); ob = on(b) if len(b) else np.zeros(0, bool)
            rem[0] += int((ra & oa).sum()); rem[1] += int((ra & ~oa).sum()); add[0] += int((rb & ob).sum()); add[1] += int((rb & ~ob).sum())
            for r in a[ra & oa]: lost.append((w, im, int(r[0]), int(r[1]), round(float(r[2]), 1)))
            if len(a):
                bd = np.minimum.reduce([a[:, 0], a[:, 1], sh[0]-1-a[:, 0], sh[1]-1-a[:, 1]])*px <= 1.0
                nb += int(bd.sum()); nbrem += int((bd & ra).sum())
            for (ww, ii, y, x, what) in NAMED:
                if (ww, ii) == (w, im):
                    ia = np.hypot(a[:, 0]-y, a[:, 1]-x).min() <= 6 if len(a) else False; ib = np.hypot(b[:, 0]-y, b[:, 1]-x).min() <= 6 if len(b) else False
                    named[(ww, ii, y, x, what)] = (bool(ia), bool(ib))
    print(f'== {d} against {ref}: removed {rem[0]} on paint, {rem[1]} away | added {add[0]} on paint, {add[1]} away | border answers (<= 1 mm) of the reference {nb}, removed {nbrem}')
    print('   removed answers on paint:', lost)
    for k, v in named.items(): print('   ', *k, ': in reference', v[0], '-> in run', v[1])
