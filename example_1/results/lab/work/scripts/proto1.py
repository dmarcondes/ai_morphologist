import sys, time, numpy as np
sys.path.insert(0,'work/lab')
from det0 import *
from scipy import ndimage as ndi
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
w,im,cy,cx,h=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5])
a=np.load(f'data/{w}/{im}.npy').astype(np.float32); t=np.load(f'data/{w}/{im}_target.npz')
pad=60
y0=max(0,cy-h-pad); x0=max(0,cx-h-pad); c=a[y0:cy+h+pad,x0:cx+h+pad]
S=ndi.gaussian_filter(c,1.0)
t0=time.time(); B=sup_line_open(S,15); print('time',time.time()-t0, c.shape)
T=S-B
lev=ndi.gaussian_filter(c,10)
print('T pct',np.percentile(T,[50,90,99,99.9,99.99]).round(1), 'max',T.max())
sig=1.4826*np.median(np.abs(T-np.median(T))); z=(T-np.median(T))/sig
fig,ax=plt.subplots(1,3,figsize=(27,9))
sl=(slice(pad,-pad),slice(pad,-pad))
lo,hi=np.percentile(c[sl],[0.5,99.95])
ax[0].imshow(c[sl],cmap='gray',vmin=lo,vmax=hi); ax[1].imshow(z[sl],cmap='gray',vmin=0,vmax=12)
ax[2].imshow(c[sl],cmap='gray',vmin=lo,vmax=hi); ax[2].contour(z[sl]>5,[0.5],colors='y',linewidths=0.5)
ax[2].contour(t['mc_mask'][y0:cy+h+pad,x0:cx+h+pad][sl],[0.5],colors='c',linewidths=0.5)
for q in ax: q.axis('off')
plt.tight_layout(); plt.savefig(sys.argv[6],dpi=50)
