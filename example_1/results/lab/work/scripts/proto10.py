import sys, numpy as np
from scipy import ndimage as ndi
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
w,im,L,out=sys.argv[1],sys.argv[2],sys.argv[3],sys.argv[4]
a=np.load(f'data/{w}/{im}.npy'); T=np.load(f'/tmp/T_{w}_{im}_{L}.npy'); y0,x0=np.load(f'/tmp/off_{w}_{im}.npy'); tg=np.load(f'data/{w}/{im}_target.npz')
lab,n=ndi.label(T>=3.0); pk=ndi.maximum(T,lab,range(1,n+1)); ar=ndi.sum(T>=3,lab,range(1,n+1)); pos=ndi.maximum_position(T,lab,range(1,n+1))
o=np.argsort(-pk); print('objects T>=3:',n,' peak>=5:',(pk>=5).sum(),'>=6',(pk>=6).sum(),'>=8',(pk>=8).sum(),'>=10',(pk>=10).sum())
pm=tg['mc_mask']
sel=list(o[:32])+list(o[np.linspace(32,min(n-1,300),16).astype(int)])
fig,ax=plt.subplots(6,8,figsize=(32,24))
for q,i in enumerate(sel):
    cy,cx=pos[i][0]+y0,pos[i][1]+x0; h=24
    cr=a[max(0,cy-h):cy+h,max(0,cx-h):cx+h]
    p='P' if pm[max(0,cy-4):cy+5,max(0,cx-4):cx+5].any() else ''
    ax.flat[q].imshow(cr,cmap='gray',vmin=np.percentile(cr,1),vmax=cr.max(),interpolation='nearest'); ax.flat[q].set_title(f'T={pk[i]:.1f} a={int(ar[i])} ({cy},{cx}) {p}',fontsize=12)
for q in ax.flat: q.axis('off')
plt.tight_layout(); plt.savefig(out,dpi=40)
