# stiles.py out mode : tiles of objects from the global table. mode: clean (S>=3 in clean women) | unp (unpainted, non-clean, top S) | paintlow
import sys, numpy as np
sys.path.insert(0,'work/lab')
from tab2 import *
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
out,mode=sys.argv[1],sys.argv[2]
t=np.load('work/obj_all.npy'); SA=np.load('work/obj_S.npy'); S=SA[:,0]; alive=SA[:,1]>0
clean=np.isin(t[:,X['wi']],[int(w[1:]) for w in CLEAN]); p=t[:,X['paint']]>0
rng=np.random.default_rng(0)
if mode=='clean': sel=np.nonzero(alive&clean&(S>=3))[0]
elif mode=='unp': sel=np.nonzero(alive&~clean&~p&(S>=4))[0]
elif mode=='paintlow': sel=np.nonzero(alive&p&(S>=-3)&(S<1))[0]
elif mode=='cleanmid': sel=np.nonzero(alive&clean&(S>=0)&(S<3))[0]
if len(sel)>64: sel=rng.choice(sel,64,replace=False)
sel=sel[np.argsort(-S[sel])]
fig,ax=plt.subplots(8,8,figsize=(32,33)); cache={}
for q,i in enumerate(sel):
    w=f'w{int(t[i,X["wi"]]):02d}'; im=IM[int(t[i,X['ii']])]
    if (w,im) not in cache: cache[(w,im)]=np.load(f'data/{w}/{im}.npy')
    a=cache[(w,im)]; cy,cx=int(t[i,0]),int(t[i,1]); k=int(t[i,2]); h=24*2**k
    cr=a[max(0,cy-h):cy+h,max(0,cx-h):cx+h]
    ax.flat[q].imshow(cr,cmap='gray',vmin=np.percentile(cr,1),vmax=cr.max(),interpolation='nearest')
    ax.flat[q].set_title(f'{w}{im[:2]}{im[-6]} S={S[i]:.1f} o{k} T={t[i,3]:.0f},{t[i,4]:.0f},{t[i,5]:.0f} l={t[i,X["len"]]:.0f}',fontsize=12)
for q in ax.flat: q.axis('off')
plt.tight_layout(); plt.savefig(out,dpi=40); print(len(sel))
