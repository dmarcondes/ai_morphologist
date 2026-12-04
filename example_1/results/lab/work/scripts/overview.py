# overview thumbnails of all 4 images of a woman with region outline and paint
import numpy as np, sys, json, os
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy import ndimage as ndi
ws=sys.argv[1:]
for w in ws:
    fig,ax=plt.subplots(1,4,figsize=(20,7))
    for k,im in enumerate(['CC_recent','MLO_recent','CC_prior','MLO_prior']):
        a=np.load(f'data/{w}/{im}.npy'); t=np.load(f'data/{w}/{im}_target.npz')
        ax[k].imshow(a[::8,::8],cmap='gray',vmin=0,vmax=4095)
        rm=t['region_mask']
        if rm.any(): ax[k].contour(rm[::8,::8],[0.5],colors='r',linewidths=1)
        mc=t['mc']
        if len(mc): ax[k].plot(mc[:,1]/8,mc[:,0]/8,'c+',ms=6)
        ax[k].set_title(f'{w} {im} nmc={len(mc)} px={json.load(open(f"data/{w}/{im}.json"))["pixel_size_mm"]}'); ax[k].axis('off')
    plt.tight_layout(); plt.savefig(f'work/fig/ov_{w}.png',dpi=60); plt.close()
