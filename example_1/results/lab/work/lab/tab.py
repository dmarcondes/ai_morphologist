import numpy as np, os, json
from scipy import ndimage as ndi
IM = ['CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior']
WOMEN = sorted(os.listdir('data'))
CLEAN = ['w04', 'w06', 'w13', 'w29']   # women with no paint at all
def load(cd='work/cand3', cols=None):
    """returns dict of arrays: all candidate columns + wi (woman index), ii (image index), paint, region"""
    out = []
    for wi, w in enumerate(WOMEN):
        for ii, im in enumerate(IM):
            c = np.load(f'{cd}/{w}_{im}.npz')['c']
            tg = np.load(f'data/{w}/{im}_target.npz')
            pm = ndi.binary_dilation(tg['mc_mask'], iterations=3)
            y = np.clip(c[:, 0].astype(int), 0, pm.shape[0]-1); x = np.clip(c[:, 1].astype(int), 0, pm.shape[1]-1)
            out.append(np.column_stack([c, np.full(len(c), wi), np.full(len(c), ii), pm[y, x], tg['region_mask'][y, x]]))
    return np.concatenate(out)
