import sys, time, numpy as np
sys.path.insert(0,'work/lab'); sys.path.insert(0,'work/scripts')
from det0 import *
from scipy import ndimage as ndi
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from proto4 import level_sigma
w,im,s=sys.argv[1],sys.argv[2],float(sys.argv[3])
a=np.load(f'data/{w}/{im}.npy').astype(np.float32); tg=np.load(f'data/{w}/{im}_target.npz')
m=breast_mask(a); mm=ndi.binary_erosion(m,iterations=30)
ys,xs=np.nonzero(m); y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1
lev=ndi.gaussian_filter(a,8)
H=ndi.gaussian_filter(a,s)-ndi.gaussian_filter(a,2*s)
sm,cen,sg=level_sigma(H,lev,mm); z=H/sm; z[~mm]=0
t=np.zeros_like(z); t[y0:y1,x0:x1]=z[y0:y1,x0:x1]-sup_line_open(z[y0:y1,x0:x1],15)
t[~mm]=0
print('t quantiles (Gaussian 2,3,4,5 sigma):',np.quantile(t[mm],[0.9772,0.99865,0.9999683,1-2.87e-7]).round(2))
mx=(t==ndi.maximum_filter(t,9))&(t>3)
py,px=np.nonzero(mx); v=t[py,px]; o=np.argsort(-v); print('n maxima t>3:',len(v),' >4:',(v>4).sum(),' >5:',(v>5).sum(),'>6:',(v>6).sum(),'>8:',(v>8).sum())
pm=ndi.binary_dilation(tg['mc_mask'],iterations=4); inp=pm[py,px]
print('painted mc:',len(tg['mc']),' maxima in paint: >4:',(inp&(v>4)).sum(),'>5',(inp&(v>5)).sum(),'>6',(inp&(v>6)).sum())
sel=list(o[:18])+list(o[np.linspace(18,len(o)-1,18).astype(int)])
fig,ax=plt.subplots(6,6,figsize=(24,24))
for k,i in enumerate(sel):
    cy,cx=py[i],px[i]; h=30
    c=a[max(0,cy-h):cy+h,max(0,cx-h):cx+h]
    ax.flat[k].imshow(c,cmap='gray',vmin=np.percentile(c,1),vmax=c.max(),interpolation='nearest'); ax.flat[k].set_title(f't={v[i]:.1f} ({cy},{cx}) {"P" if inp[i] else ""}'); ax.flat[k].axis('off')
plt.tight_layout(); plt.savefig(sys.argv[4],dpi=40)
