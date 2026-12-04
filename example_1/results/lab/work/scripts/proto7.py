import sys, time, numpy as np
sys.path.insert(0,'work/lab')
from det1 import *
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
w,im,k=sys.argv[1],sys.argv[2],int(sys.argv[3])
a=np.load(f'data/{w}/{im}.npy').astype(np.float32); tg=np.load(f'data/{w}/{im}_target.npz')
t0=time.time(); m=breast_mask(a); oc=octave_maps(a,m); print('time',time.time()-t0)
for o in oc:
    t=o['t']; mm=o['mm']
    mx=(t==ndi.maximum_filter(t,9))&(t>3); v=t[mx]
    print('octave f=',o['f'],'t quantiles(2,3,4,5s):',np.quantile(t[mm],[0.9772,0.99865,0.9999683,1-2.87e-7]).round(2),'n max >4,5,6,8,10:',[(v>q).sum() for q in (4,5,6,8,10)])
o=oc[k]; t=o['t']; f=o['f']
mx=(t==ndi.maximum_filter(t,9))&(t>3); py,px=np.nonzero(mx); v=t[py,px]; od=np.argsort(-v)
pm=ndi.binary_dilation(tg['mc_mask'],iterations=4); inp=pm[np.minimum(py*f+f//2,a.shape[0]-1),np.minimum(px*f+f//2,a.shape[1]-1)]
print('painted mc:',len(tg['mc']),' maxima in paint: >4:',(inp&(v>4)).sum(),'>5',(inp&(v>5)).sum(),'>6',(inp&(v>6)).sum())
sel=list(od[:24])+list(od[np.linspace(24,min(len(od)-1,400),12).astype(int)])
fig,ax=plt.subplots(6,6,figsize=(24,24))
for q,i in enumerate(sel):
    cy,cx=py[i]*f+f//2,px[i]*f+f//2; h=30*f
    c=a[max(0,cy-h):cy+h,max(0,cx-h):cx+h]
    ax.flat[q].imshow(c,cmap='gray',vmin=np.percentile(c,1),vmax=c.max(),interpolation='nearest'); ax.flat[q].set_title(f't={v[i]:.1f} ({cy},{cx}) {"P" if inp[i] else ""}'); ax.flat[q].axis('off')
plt.tight_layout(); plt.savefig(sys.argv[4],dpi=40)
