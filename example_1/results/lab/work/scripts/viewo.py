# viewo.py w im cy cx half out [smin] : left = raw crop; right = crop with objects (S>=smin) circled, paint (cyan) and region (yellow) contours
import sys, numpy as np
sys.path.insert(0,'work/lab')
from tab3 import *
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
w,im=sys.argv[1:3]; cy,cx,h=map(int,sys.argv[3:6]); out=sys.argv[6]; smin=float(sys.argv[7]) if len(sys.argv)>7 else -1
a=np.load(f'data/{w}/{im}.npy'); tg=np.load(f'data/{w}/{im}_target.npz')
t=np.load('work/gr_all.npy'); SA=np.load('work/gr_S.npy'); S=SA[:,0]; alive=SA[:,1]>0
m=(t[:,X['wi']]==int(w[1:]))&(t[:,X['ii']]==IM.index(im))&alive&(S>=smin)
y0,y1,x0,x1=max(0,cy-h),min(a.shape[0],cy+h),max(0,cx-h),min(a.shape[1],cx+h)
cr=a[y0:y1,x0:x1].astype(float)
fig,ax=plt.subplots(1,2,figsize=(24,12))
for q in ax: q.imshow(cr,cmap='gray',vmin=np.percentile(cr,0.5),vmax=np.percentile(cr,99.95),interpolation='nearest'); q.axis('off')
ax[1].contour(tg['mc_mask'][y0:y1,x0:x1]>0,[0.5],colors='c',linewidths=0.6)
if tg['region_mask'][y0:y1,x0:x1].any(): ax[1].contour(tg['region_mask'][y0:y1,x0:x1]>0,[0.5],colors='y',linewidths=0.8)
for o,s in zip(t[m],S[m]):
    if y0<=o[0]<y1 and x0<=o[1]<x1:
        col='r' if s>=3 else ('orange' if s>=1 else 'lime')
        ax[1].add_patch(plt.Circle((o[1]-x0,o[0]-y0),5*2**o[2],fill=False,color=col,lw=0.8))
        ax[1].text(o[1]-x0+6,o[0]-y0-6,f'{s:.0f}',color=col,fontsize=7)
plt.tight_layout(); plt.savefig(out,dpi=60)
