# gtiles.py w im oct lo hi out [paint=0] : tiles (48x48 px at the octave, raw) of grains of one image with lo<=T30<hi at an octave
import sys, numpy as np
sys.path.insert(0,'work/lab')
from tab3 import *
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
w,im=sys.argv[1:3]; k=int(sys.argv[3]); lo,hi=float(sys.argv[4]),float(sys.argv[5]); out=sys.argv[6]; pt=int(sys.argv[7]) if len(sys.argv)>7 else 0
a=np.load(f'data/{w}/{im}.npy').astype(float)
t=np.load('work/gr_all.npy'); S=np.load('work/gr_S.npy')[:,0]
m=(t[:,X['wi']]==int(w[1:]))&(t[:,X['ii']]==IM.index(im))&(t[:,X['oct']]==k)&(t[:,X['T30']]>=lo)&(t[:,X['T30']]<hi)&(t[:,X['paint']]==pt)
o=t[m]; s=S[m]; rng=np.random.default_rng(0); idx=rng.permutation(len(o))[:60]; print(len(o))
fig,ax=plt.subplots(6,10,figsize=(20,12)); h=24*2**k
for q in ax.ravel(): q.axis('off')
for q,i in zip(ax.ravel(),idx):
    y,x=int(o[i,0]),int(o[i,1]); cr=a[max(0,y-h):y+h,max(0,x-h):x+h]
    q.imshow(cr,cmap='gray',vmin=np.percentile(cr,1),vmax=cr.max(),interpolation='nearest')
    q.set_title(f"T8 {o[i,X['T8']]:.1f} T30 {o[i,X['T30']]:.1f} a{o[i,X['area']]:.0f} S{s[i]:.1f}",fontsize=7)
plt.tight_layout(); plt.savefig(out,dpi=50)
