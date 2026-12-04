import numpy as np, json
from scipy import ndimage as ndi
from det4 import COLS
IM = ['CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior']
WOMEN = [f'w{i:02d}' for i in range(1, 39)]
CLEAN = ['w04', 'w06', 'w13', 'w29']
C = {c: i for i, c in enumerate(COLS)}
XC = COLS+['wi', 'ii', 'paint', 'region']
X = {c: i for i, c in enumerate(XC)}

def load(od='work/obj', women=WOMEN):
    out = []
    for w in women:
        for ii, im in enumerate(IM):
            o = np.load(f'{od}/{w}_{im}.npz')['o']
            tg = np.load(f'data/{w}/{im}_target.npz')
            pm = ndi.binary_dilation(tg['mc_mask'] > 0, iterations=4); rm = tg['region_mask']
            y = np.clip(o[:, 0].astype(int), 0, pm.shape[0]-1); x = np.clip(o[:, 1].astype(int), 0, pm.shape[1]-1)
            out.append(np.column_stack([o, np.full(len(o), int(w[1:])), np.full(len(o), ii), pm[y, x], rm[y, x]]))
    return np.concatenate(out)
