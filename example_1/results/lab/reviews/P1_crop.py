"""Crop viewer: python reviews/P1_crop.py w03 MLO_recent cy cx half out.png [zoom]
Left: raw crop (local contrast stretch). Right: same with paint (red contour), target region (yellow contour),
operator MCs above threshold (cyan circles), below threshold (blue dots), operator regions (green contour)."""
import numpy as np, json, sys
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy import ndimage as ndi
D='data'; O='organiser_runs/round_1/outputs'
def crop(w,im,cy,cx,h,out,zoom=1,show_sub=False):
    I=np.load(f'{D}/{w}/{im}.npy').astype(float)
    t=np.load(f'{D}/{w}/{im}_target.npz'); o=np.load(f'{O}/{w}/{im}.npz')
    y0=max(0,cy-h); y1=min(I.shape[0],cy+h); x0=max(0,cx-h); x1=min(I.shape[1],cx+h)
    c=I[y0:y1,x0:x1]
    lo,hi=np.percentile(c,[1,99.9])
    fig,ax=plt.subplots(1,2,figsize=(16,8.2))
    for a in ax:
        a.imshow(c,cmap='gray',vmin=lo,vmax=hi,extent=(x0,x1,y1,y0),interpolation='nearest'); 
    a=ax[1]
    pm=t['mc_mask'][y0:y1,x0:x1]; rm=t['region_mask'][y0:y1,x0:x1]
    if pm.any(): a.contour(np.arange(x0,x1)+.5,np.arange(y0,y1)+.5,pm,[0.5],colors='r',linewidths=0.6)
    if rm.any(): a.contour(np.arange(x0,x1)+.5,np.arange(y0,y1)+.5,rm,[0.5],colors='y',linewidths=1)
    rl=o['region_labels'][y0:y1,x0:x1]
    if (rl>0).any(): a.contour(np.arange(x0,x1)+.5,np.arange(y0,y1)+.5,rl>0,[0.5],colors='lime',linewidths=1)
    mc=o['mc']; thr=float(o['mc_threshold'])
    if len(mc):
        s=(mc[:,0]>=y0)&(mc[:,0]<y1)&(mc[:,1]>=x0)&(mc[:,1]<x1)
        hi_=s&(mc[:,2]>=thr); lo_=s&(mc[:,2]<thr)
        a.scatter(mc[hi_,1]+.5,mc[hi_,0]+.5,s=120,facecolors='none',edgecolors='cyan',linewidths=0.8)
        if show_sub: a.scatter(mc[lo_,1]+.5,mc[lo_,0]+.5,s=14,c='deepskyblue',marker='x',linewidths=0.5)
    ax[0].set_title(f'{w} {im} centre ({cy},{cx}) half {h}px')
    ax[1].set_title('red paint, yellow target, green op region, cyan op mc')
    plt.tight_layout(); plt.savefig(out,dpi=70*zoom); plt.close()
if __name__=='__main__':
    w,im,cy,cx,h,out=sys.argv[1:7]; z=float(sys.argv[7]) if len(sys.argv)>7 else 1
    crop(w,im,int(cy),int(cx),int(h),out,z,show_sub=len(sys.argv)>8)
