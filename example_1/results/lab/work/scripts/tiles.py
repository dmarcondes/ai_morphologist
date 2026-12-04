# tiles of candidates: python tiles.py w im out [umin] [n] [canddir] ; sorted by u desc, evenly sampled above umin
import numpy as np, sys
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
w,im,out=sys.argv[1:4]; umin=float(sys.argv[4]) if len(sys.argv)>4 else 8; n=int(sys.argv[5]) if len(sys.argv)>5 else 48
cd=sys.argv[6] if len(sys.argv)>6 else 'work/cand'
a=np.load(f'data/{w}/{im}.npy'); c=np.load(f'{cd}/{w}_{im}.npz')['c']; tg=np.load(f'data/{w}/{im}_target.npz')
c=c[c[:,3]>=umin]; c=c[np.argsort(-c[:,3])]
if len(c)>n: c=c[np.linspace(0,len(c)-1,n).astype(int)]
fig,ax=plt.subplots(6,8,figsize=(32,24))
for q,r in enumerate(c):
    cy,cx=int(r[0]),int(r[1]); h=24
    y0=max(0,cy-h);x0=max(0,cx-h)
    cr=a[y0:cy+h,x0:cx+h]
    ax.flat[q].imshow(cr,cmap='gray',vmin=np.percentile(cr,1),vmax=cr.max(),interpolation='nearest')
    p='P' if tg['mc_mask'][max(0,cy-4):cy+5,max(0,cx-4):cx+5].any() else ''
    ax.flat[q].set_title(f'u={r[3]:.1f} o{int(r[2])} z={r[5]:.0f} B={r[6]:.1f} a={int(r[7])} ({cy},{cx}) {p}',fontsize=11)
for q in ax.flat: q.axis('off')
plt.tight_layout(); plt.savefig(out,dpi=40)
