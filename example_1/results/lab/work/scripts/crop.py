# crop viewer: python crop.py w01 CC_recent cy cx half [out]
import numpy as np, sys, json
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
def crop_fig(w,im,cy,cx,h,out,zoom=None):
    a=np.load(f'data/{w}/{im}.npy'); t=np.load(f'data/{w}/{im}_target.npz')
    y0=max(0,cy-h); x0=max(0,cx-h); y1=min(a.shape[0],cy+h); x1=min(a.shape[1],cx+h)
    c=a[y0:y1,x0:x1].astype(float)
    lo,hi=np.percentile(c,[0.5,99.9])
    fig,ax=plt.subplots(1,2,figsize=(20,10))
    for k in range(2):
        ax[k].imshow(c,cmap='gray',vmin=lo,vmax=hi,interpolation='nearest')
        ax[k].axis('off')
    ax[1].contour(t['mc_mask'][y0:y1,x0:x1],[0.5],colors='c',linewidths=0.6)
    if t['region_mask'][y0:y1,x0:x1].any() and not t['region_mask'][y0:y1,x0:x1].all():
        ax[1].contour(t['region_mask'][y0:y1,x0:x1],[0.5],colors='r',linewidths=0.6)
    ax[0].set_title(f'{w} {im} y{y0}-{y1} x{x0}-{x1}')
    plt.tight_layout(); plt.savefig(out,dpi=60); plt.close()
if __name__=='__main__':
    w,im,cy,cx,h=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5])
    crop_fig(w,im,cy,cx,h,sys.argv[6] if len(sys.argv)>6 else f'work/fig/crop_{w}_{im}_{cy}_{cx}.png')
