import sys, time, numpy as np
sys.path.insert(0,'work/lab')
from det0 import *
from scipy import ndimage as ndi
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
w,im=sys.argv[1],sys.argv[2]
a=np.load(f'data/{w}/{im}.npy').astype(np.float32)
m=breast_mask(a)
S=ndi.gaussian_filter(a,1.0); 
ys,xs=np.nonzero(m); y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1
T=np.zeros_like(a); T[y0:y1,x0:x1]=S[y0:y1,x0:x1]-sup_line_open(S[y0:y1,x0:x1],15)
T[~ndi.binary_erosion(m,iterations=30)]=0
# top local maxima
mx=(T==ndi.maximum_filter(T,15))&(T>0)
py,px=np.nonzero(mx); v=T[py,px]; o=np.argsort(-v)[:24]
fig,ax=plt.subplots(4,6,figsize=(24,16))
for k,i in enumerate(o):
    cy,cx=py[i],px[i]; h=40
    c=a[max(0,cy-h):cy+h,max(0,cx-h):cx+h]
    ax.flat[k].imshow(c,cmap='gray',vmin=np.percentile(c,1),vmax=c.max()); ax.flat[k].set_title(f'T={v[i]:.0f} ({cy},{cx})'); ax.flat[k].axis('off')
plt.tight_layout(); plt.savefig(sys.argv[3],dpi=45)
