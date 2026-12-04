# otiles.py w im out [key] [oct] : tiles of top objects by key (default T) from work/obj
import sys, numpy as np
sys.path.insert(0,'work/lab')
from det4 import COLS
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
w,im,out=sys.argv[1:4]; key=sys.argv[4] if len(sys.argv)>4 else 'T'; oc=int(sys.argv[5]) if len(sys.argv)>5 else -1
od=sys.argv[6] if len(sys.argv)>6 else 'work/obj'
a=np.load(f'data/{w}/{im}.npy'); o=np.load(f'{od}/{w}_{im}.npz')['o']; tg=np.load(f'data/{w}/{im}_target.npz'); pm=tg['mc_mask']
C={c:i for i,c in enumerate(COLS)}
if oc>=0: o=o[o[:,C['oct']]==oc]
if key=='u': v=o[:,C['T']]-1.0*o[:,C['F']]
else: v=o[:,C[key]]
od=np.argsort(-v); n=len(od)
sel=list(od[:40])+list(od[np.linspace(40,min(n-1,400),16).astype(int)])
fig,ax=plt.subplots(7,8,figsize=(32,28))
for q,i in enumerate(sel):
    cy,cx=int(o[i,0]),int(o[i,1]); k=int(o[i,2]); h=24*2**k
    cr=a[max(0,cy-h):cy+h,max(0,cx-h):cx+h]
    p='P' if pm[max(0,cy-4):cy+5,max(0,cx-4):cx+5].any() else ''
    ax.flat[q].imshow(cr,cmap='gray',vmin=np.percentile(cr,1),vmax=cr.max(),interpolation='nearest')
    ax.flat[q].set_title(f'T={o[i,3]:.1f} F={o[i,4]:.1f} a={int(o[i,6])} o{k} {p}',fontsize=13)
for q in ax.flat: q.axis('off')
plt.tight_layout(); plt.savefig(out,dpi=40)
print('n',n,'T>=4',(o[:,3]>=4).sum(),'>=5',(o[:,3]>=5).sum(),'>=6',(o[:,3]>=6).sum(),'>=8',(o[:,3]>=8).sum())
