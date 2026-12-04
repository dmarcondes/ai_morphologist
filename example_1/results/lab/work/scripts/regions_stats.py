import numpy as np, json, os
from scipy import ndimage as ndi
for w in sorted(os.listdir('data')):
    for im in ['CC_recent','MLO_recent']:
        m=json.load(open(f'data/{w}/{im}.json')); px=m['pixel_size_mm']
        t=np.load(f'data/{w}/{im}_target.npz')
        lab,n=ndi.label(t['region_mask'])
        mc=t['mc']
        for k in range(1,n+1):
            ys,xs=np.nonzero(lab==k)
            area=len(ys)*px*px; d=2*np.sqrt(area/np.pi)
            inside=[r for r in mc if lab[int(r[0]),int(r[1])]==k]
            print(w,im,f'reg{k} cen=({ys.mean():.0f},{xs.mean():.0f}) eqdiam={d:.1f}mm bbox={(ys.max()-ys.min())*px:.1f}x{(xs.max()-xs.min())*px:.1f}mm n_mc_in={len(inside)} of {len(mc)} areas_px={[int(r[2]) for r in inside][:15]}')
