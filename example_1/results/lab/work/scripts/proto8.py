import sys, time, numpy as np
sys.path.insert(0,'work/lab')
from det1 import *
K=int(sys.argv[1])
rows=[]
for w,im in [('w13','CC_prior'),('w13','CC_recent'),('w04','MLO_recent'),('w06','CC_recent'),('w29','MLO_recent'),('w21','MLO_recent'),('w25','CC_recent'),('w15','CC_recent'),('w14','MLO_recent'),('w23','CC_recent')]:
    a=np.load(f'data/{w}/{im}.npy').astype(np.float32); tg=np.load(f'data/{w}/{im}_target.npz')
    m=breast_mask(a); oc=octave_maps(a,m,n_oct=2,K=K)
    pm=ndi.binary_dilation(tg['mc_mask'],iterations=4)
    for o in oc:
        t=o['t']; z=o['z']; f=o['f']
        mx=(t==ndi.maximum_filter(t,9))&(t>4); py,px=np.nonzero(mx)
        inp=pm[np.minimum(py*f+f//2,a.shape[0]-1),np.minimum(px*f+f//2,a.shape[1]-1)]
        tt=t[py,px]; zz=z[py,px]; B=zz-tt
        for name,s in (('paint',inp),('nonpaint',~inp)):
            if s.sum()==0: continue
            print(f'{w} {im} oct{f} {name:8s} n={s.sum():4d} | t>6: {(tt[s]>6).sum():3d} | B median {np.median(B[s]):.2f} q90 {np.quantile(B[s],0.9):.2f} | t>6 & t>B: {((tt[s]>6)&(tt[s]>B[s])).sum():3d} | t>6 & t>2B: {((tt[s]>6)&(tt[s]>2*B[s])).sum():3d} | t-B>5: {((tt[s]-np.maximum(B[s],0))>5).sum()} ')
