"""P2 noise review, part D: where the operator's marks are, over all images (organiser outputs, round 2).
Breast mask = the lab's detect.breast_mask applied to the field crop downsampled 2x (pixel 2*px).
python3 -B reviews/P2_noise_D.py -> /tmp/p2/noise/D_table.md, D_counts.npz"""
import sys, os, glob
sys.path.insert(0, 'reviews')
import numpy as np
from scipy import ndimage as ndi
from P2_noise_common import *

CWB = [0, 5, 10, 20, 40, np.inf]; SKB = [0, 3, 6, 15, np.inf]
DISK3 = (np.mgrid[-3:4, -3:4]**2).sum(0) <= 9
area = {'cw': np.zeros(5), 'sk': np.zeros(4)}; nall = {'cw': np.zeros(5), 'sk': np.zeros(4)}
nans = {'cw': np.zeros(5), 'sk': np.zeros(4)}; npt = {'cw': np.zeros(5), 'sk': np.zeros(4)}
nimg = 0; outside = [0, 0]
for w in sorted(os.listdir(D)):
    for im in ('CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior'):
        if not os.path.exists(f'{O}/{w}/{im}.npz'): continue
        a, px = load(w, im); H, Wd = a.shape
        r0, r1, c0, c1 = LAB['field'](a)
        f = LAB['down2'](a[r0:r1, c0:c1].astype(np.float32)); p2 = 2*px
        m = LAB['breast_mask'](f, p2)
        side = 'L' if m[:, 0].sum() >= m[:, -1].sum() else 'R'
        dsk = ndi.distance_transform_edt(np.pad(m, 1, mode='edge'))[1:-1, 1:-1]*p2
        xx = np.arange(m.shape[1])*2+0.5+c0
        dcw = ((xx-c0) if side == 'L' else (c1-1-xx))*px
        DCW = np.broadcast_to(dcw[None], m.shape)
        area['cw'] += np.histogram(DCW[m], CWB)[0]*p2*p2/100; area['sk'] += np.histogram(dsk[m], SKB)[0]*p2*p2/100
        o = np.load(f'{O}/{w}/{im}.npz'); mc = o['mc']; thr = float(o['mc_threshold'])
        y = mc[:, 0].astype(int); x = mc[:, 1].astype(int)
        iy = np.clip((y-r0)//2, 0, m.shape[0]-1); ix = np.clip((x-c0)//2, 0, m.shape[1]-1)
        inside = m[iy, ix]; outside[0] += int((~inside).sum()); outside[1] += len(mc)
        mdcw = ((x-c0) if side == 'L' else (c1-1-x))*px; mdsk = np.where(inside, dsk[iy, ix], 0.0)
        pm = np.load(f'{D}/{w}/{im}_target.npz')['mc_mask']; pp = np.pad(pm, 3)
        onp = np.array([(pp[yy:yy+7, xx_:xx_+7] & DISK3).any() for yy, xx_ in zip(y, x)], bool)
        A = mc[:, 2] >= thr
        for k, v, b in (('cw', mdcw, CWB), ('sk', mdsk, SKB)):
            nall[k] += np.histogram(v, b)[0]; nans[k] += np.histogram(v[A], b)[0]; npt[k] += np.histogram(v[A & onp], b)[0]
        nimg += 1
        del a, f, m, dsk, pm, pp
print('images', nimg, 'marks outside 2x mask', outside)
L = [f'Images: {nimg}. Marks outside the 2x breast mask (counted with skin distance 0): {outside[0]} of {outside[1]}.', '']
for k, b, nm in (('cw', CWB, 'distance to chest-wall image border (mm)'), ('sk', SKB, 'distance to skin line (mm)')):
    L += [f'| {nm} | breast area cm2 | all marks | all /cm2 | answers | answers /cm2 | answers on paint (dil 3) | frac on paint |',
          '|---|---|---|---|---|---|---|---|']
    for i in range(len(b)-1):
        lab = f'{b[i]:g}-{b[i+1]:g}' if np.isfinite(b[i+1]) else f'>{b[i]:g}'
        L.append(f'| {lab} | {area[k][i]:.0f} | {nall[k][i]:.0f} | {nall[k][i]/area[k][i]:.2f} | {nans[k][i]:.0f} | '
                 f'{nans[k][i]/area[k][i]:.3f} | {npt[k][i]:.0f} | {npt[k][i]/max(nans[k][i], 1):.3f} |')
    L.append(f'| total | {area[k].sum():.0f} | {nall[k].sum():.0f} | {nall[k].sum()/area[k].sum():.2f} | {nans[k].sum():.0f} | '
             f'{nans[k].sum()/area[k].sum():.3f} | {npt[k].sum():.0f} | {npt[k].sum()/max(nans[k].sum(), 1):.3f} |')
    L.append('')
open(f'{OUT}/D_table.md', 'w').write('\n'.join(L))
print('\n'.join(L))
