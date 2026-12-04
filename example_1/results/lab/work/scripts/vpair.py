# vpair.py out half w:view:y:x ... : recent tile at (y,x) and the prior tile at the same nipple-relative position
import sys, json, numpy as np
sys.path.insert(0,'work/lab')
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from geom import nipple
half=int(sys.argv[2]); items=sys.argv[3:]
fig,ax=plt.subplots(2,len(items),figsize=(5*len(items),10))
def nip(w,im):
    px=json.load(open(f'data/{w}/{im}.json'))['pixel_size_mm']; z=np.load(f'work/mask16/{w}_{im}.npz'); n,s=nipple(z['d']>0,float(z['q'])); return n,s,px
for j,it in enumerate(items):
    w,v,y,x=it.split(':'); y=int(y); x=int(x)
    n1,s1,p1=nip(w,v+'_recent'); n2,s2,p2=nip(w,v+'_prior')
    rel=np.array([y*p1-n1[0],(x*p1-n1[1])*s1]); y2=int((n2[0]+rel[0])/p2); x2=int((n2[1]+rel[1]*s2)/p2)
    for i,(im,cy,cx,p) in enumerate([(v+'_recent',y,x,p1),(v+'_prior',y2,x2,p2)]):
        a=np.load(f'data/{w}/{im}.npy'); h=int(half*0.07/p)
        y0=max(cy-h,0); x0=max(cx-h,0); c=a[y0:cy+h,x0:cx+h].astype(np.float32)
        if s1!=s2 and i==1: c=c[:,::-1]
        lo,hi=np.percentile(c,[1,99.95]) if c.size else (0,1)
        ax[i,j].imshow(c,cmap='gray',vmin=lo,vmax=hi); ax[i,j].set_title(f'{w} {im} ({cy},{cx})',fontsize=9); ax[i,j].axis('off')
plt.tight_layout(); plt.savefig(sys.argv[1],dpi=80)
