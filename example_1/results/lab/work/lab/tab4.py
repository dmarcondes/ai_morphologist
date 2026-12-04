import numpy as np, json
from scipy import ndimage as ndi
from det6 import COLS
IM = ['CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior']
WOMEN = [f'w{i:02d}' for i in range(1, 39)]
CLEAN = ['w04', 'w06', 'w13', 'w29']
POS = [1, 2, 3, 7, 8, 9, 11, 14, 15, 17, 18, 19, 21, 23, 25, 27, 28, 31, 34]
C = {c: i for i, c in enumerate(COLS)}
XC = COLS+['wi', 'ii', 'paint', 'region', 'stroke']
X = {c: i for i, c in enumerate(XC)}

def load(od='work/gr6', women=WOMEN):
    """all grains; paint = inside paint dilated 4 px; stroke = global id of the paint stroke (0 none)."""
    out = []; areas = {}; nst = 0; stroke_area = [0]
    for w in women:
        for ii, im in enumerate(IM):
            z = np.load(f'{od}/{w}_{im}.npz'); o = z['o']; areas[(w, im)] = float(z['area'])
            tg = np.load(f'data/{w}/{im}_target.npz')
            sl, n = ndi.label(tg['mc_mask'] > 0, structure=np.ones((3, 3)))
            if n:
                stroke_area += list(ndi.sum(np.ones_like(sl), sl, range(1, n+1)))
                d, idx = ndi.distance_transform_edt(sl == 0, return_indices=True)
                near = np.where(d <= 4, sl[idx[0], idx[1]], 0)
            else:
                near = sl
            rm = tg['region_mask']
            y = np.clip(o[:, 0].astype(int), 0, sl.shape[0]-1); x = np.clip(o[:, 1].astype(int), 0, sl.shape[1]-1)
            st = near[y, x]
            out.append(np.column_stack([o, np.full(len(o), int(w[1:])), np.full(len(o), ii), st > 0, rm[y, x], np.where(st > 0, st+nst, 0)]))
            nst += n
    return np.concatenate(out), areas, np.array(stroke_area)
