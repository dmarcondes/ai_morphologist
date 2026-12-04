# r2_members.py [grtag=x1] [run=X1d] : E's condition (D): the member rule reported apart. An object is PROMOTED when its own score S is below
# ln 7 and its answered score (member of a significant group: ln 7 - ln mu) is >= ln 7. Counts by kind of image, by paint (seed within 4 px),
# by target region; strokes found (an answer within 4 px of the stroke) by the objects alone and with the promoted members.
import sys, math, pickle, numpy as np
from scipy import ndimage as ndi
sys.path.insert(0, 'work/scripts')
from objlib import *
tag = sys.argv[1] if len(sys.argv) > 1 else 'x1'; run = sys.argv[2] if len(sys.argv) > 2 else 'X1d'; TH = math.log(7)
rows = []; ST = []                    # object rows: (recent, paint, inreg, own answer, promoted, in an answered region's group?) ; strokes
for w in WOMEN:
    L = load(tag, w); R = pickle.load(open(f'work/r2/out_{run}/{w}.pkl', 'rb'))
    for im in IM:
        d = L[im]; mc = R[im]['mc']; assert len(mc) == len(d['o']) and (len(mc) == 0 or np.abs(mc[:, :2]-d['o'][:, :2]).max() == 0)
        own = d['S'] >= TH; pro = (~own) & (mc[:, 2] >= TH) if len(mc) else np.zeros(0, bool)
        for i in np.nonzero(own | pro)[0]: rows.append((im.endswith('recent'), d['paint'][i], d['inreg'][i], own[i], pro[i]))
        tg = np.load(f'data/{w}/{im}_target.npz'); mm = tg['mc_mask'] > 0
        if not mm.any(): continue
        lab, n = ndi.label(mm, structure=np.ones((3, 3))); dist, (iy, ix) = ndi.distance_transform_edt(~mm, return_indices=True)
        reg = tg['region_mask'] > 0; area = ndi.sum(mm, lab, np.arange(1, n+1)); cy = ndi.center_of_mass(mm, lab, np.arange(1, n+1))
        f_own = np.zeros(n+1, bool); f_all = np.zeros(n+1, bool)
        for i in np.nonzero(own | pro)[0]:
            y, x = int(round(d['o'][i, 0])), int(round(d['o'][i, 1]))
            if dist[y, x] <= 4:
                s = lab[iy[y, x], ix[y, x]]; f_all[s] = True
                if own[i]: f_own[s] = True
        for s in range(1, n+1):
            dm = 2*math.sqrt(area[s-1]/math.pi)*d['px']; c = cy[s-1]
            ST.append((dm, im.endswith('recent') and reg[int(c[0]), int(c[1])], f_own[s], f_all[s]))
T = np.array(rows, float); ST = np.array(ST, float)
print(f'run {run}, cache {tag}; calcification answers {len(T)}: by their own score {int(T[:, 3].sum())}, promoted members {int(T[:, 4].sum())}')
for nm, s in (('recent, in target regions', (T[:, 0] == 1) & (T[:, 2] == 1)), ('recent, outside', (T[:, 0] == 1) & (T[:, 2] == 0)), ('prior', T[:, 0] == 0)):
    o = s & (T[:, 3] == 1); p = s & (T[:, 4] == 1)
    print(f'  {nm}: own {int(o.sum())}, on paint {int((T[o, 1] == 1).sum())} | promoted {int(p.sum())}, on paint {int((T[p, 1] == 1).sum())}')
print('strokes found (answer within 4 px): diameter mm | n | objects alone | with promoted members')
for lo, hi in ((0, .2), (.2, .3), (.3, .5), (.5, 1), (1, 1.5), (1.5, 99)):
    s = (ST[:, 0] >= lo) & (ST[:, 0] < hi); print(f'  {lo}-{hi} | {int(s.sum())} | {int(ST[s, 2].sum())} | {int(ST[s, 3].sum())}')
for nm, s in (('inside target regions', ST[:, 1] == 1), ('outside', ST[:, 1] == 0)):
    print(f'  {nm}: n {int(s.sum())} | objects alone {int(ST[s, 2].sum())} | with promoted members {int(ST[s, 3].sum())}')
