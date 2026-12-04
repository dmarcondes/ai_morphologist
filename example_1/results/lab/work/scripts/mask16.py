# low-resolution (16 px blocks) breast mask and distance to the breast edge (mm) for every image -> work/mask16/<w>_<im>.npz
import sys, json, numpy as np
sys.path.insert(0,'work/lab')
from det1 import breast_mask
from scipy import ndimage as ndi
import os; os.makedirs('work/mask16',exist_ok=True)
for wi in range(1,39):
    w=f'w{wi:02d}'
    for im in ['CC_recent','MLO_recent','CC_prior','MLO_prior']:
        a=np.load(f'data/{w}/{im}.npy'); px=json.load(open(f'data/{w}/{im}.json'))['pixel_size_mm']
        m=breast_mask(a.astype(np.float32)); m4=m[::4,::4]
        d=ndi.distance_transform_edt(np.pad(m4,1,mode='edge'))[1:-1,1:-1]*4*px
        np.savez_compressed(f'work/mask16/{w}_{im}.npz',d=d[::4,::4].astype(np.float32),q=16*px)
