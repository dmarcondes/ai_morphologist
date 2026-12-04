# fsheet.py pkl out_prefix smin [which=recent|prior] : sheets of regions outside targets (score>=smin), raw crop +-11 mm, member grains circled
import sys, json, pickle, numpy as np
sys.path.insert(0,'work/lab')
from tab4 import *; from evalreg import targets
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
TAG=sys.argv[5] if len(sys.argv)>5 else None
t=np.load('work/gr6_all.npy' if TAG else 'work/gr_all.npy'); SA=np.load(f'work/gr6_SA_{TAG}.npy' if TAG else 'work/gr_S.npy'); S=SA[:,0]; alive=SA[:,1]>0
allreg=pickle.load(open(sys.argv[1],'rb')); pre=sys.argv[2]; smin=float(sys.argv[3]); which=sys.argv[4] if len(sys.argv)>4 else 'recent'
L=[]
for (w,im),rg in allreg.items():
    if which not in im: continue
    n,dts=targets(w,im) if 'recent' in im else (0,[])
    for r in rg:
        if r[2]>=smin and all(dts[k][int(r[0]),int(r[1])]>2.0 for k in range(n)): L.append((r[2],w,im,r))
L.sort(key=lambda z:-z[0]); print(len(L))
for p in range(0,min(len(L),60),20):
    fig,ax=plt.subplots(4,5,figsize=(25,20))
    for q in ax.ravel(): q.axis('off')
    for q,(sc,w,im,r) in zip(ax.ravel(),L[p:p+20]):
        a=np.load(f'data/{w}/{im}.npy').astype(float); px=json.load(open(f'data/{w}/{im}.json'))['pixel_size_mm']
        h=int(11/px); cy,cx=int(r[0]),int(r[1]); y0,x0=max(0,cy-h),max(0,cx-h); cr=a[y0:cy+h,x0:cx+h]
        q.imshow(cr,cmap='gray',vmin=np.percentile(cr,1),vmax=np.percentile(cr,99.97),interpolation='nearest')
        m=(t[:,X['wi']]==int(w[1:]))&(t[:,X['ii']]==IM.index(im))&alive&(S>=r[4])
        o=t[m]; d=np.hypot(o[:,0]-cy,o[:,1]-cx)*px; o=o[d<11]
        for g in o: q.add_patch(plt.Circle((g[1]-x0,g[0]-y0),7,fill=False,color='lime',lw=0.5))
        if 'recent' in im:
            tg=np.load(f'data/{w}/{im}_target.npz')['mc_mask'][y0:cy+h,x0:cx+h]
            if tg.any(): q.contour(tg>0,[0.5],colors='c',linewidths=0.5)
        q.set_title(f'{w} {im} {sc:.1f} k={r[5]:.0f} s={r[4]} r={r[3]} @({cy},{cx})',fontsize=11)
    plt.tight_layout(); plt.savefig(f'{pre}{p//20}.png',dpi=48); plt.close()
