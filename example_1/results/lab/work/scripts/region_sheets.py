import numpy as np, sys, json, os
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy import ndimage as ndi
for w in sorted(os.listdir('data')):
    items=[]
    for im in ['CC_recent','MLO_recent']:
        t=np.load(f'data/{w}/{im}_target.npz')
        lab,n=ndi.label(t['region_mask'])
        for k in range(1,n+1):
            cy,cx=ndi.center_of_mass(lab==k); items.append((im,int(cy),int(cx),t))
    if not items: continue
    fig,ax=plt.subplots(2,len(items),figsize=(9*len(items),18),squeeze=False)
    for j,(im,cy,cx,t) in enumerate(items):
        a=np.load(f'data/{w}/{im}.npy'); h=180
        y0=max(0,cy-h); x0=max(0,cx-h); y1=min(a.shape[0],cy+h); x1=min(a.shape[1],cx+h)
        c=a[y0:y1,x0:x1].astype(float); lo,hi=np.percentile(c,[0.5,99.95])
        for r in range(2):
            ax[r,j].imshow(c,cmap='gray',vmin=lo,vmax=hi,interpolation='nearest'); ax[r,j].axis('off')
        ax[1,j].contour(t['mc_mask'][y0:y1,x0:x1],[0.5],colors='c',linewidths=0.6)
        ax[1,j].contour(t['region_mask'][y0:y1,x0:x1],[0.5],colors='r',linewidths=0.6)
        ax[0,j].set_title(f'{w} {im} y{y0} x{x0}')
    plt.tight_layout(); plt.savefig(f'work/fig/reg_{w}.png',dpi=50); plt.close()
