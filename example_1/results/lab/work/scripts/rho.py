# distribution of the crest modulation (z-B)/B on strong ridges, excluding paint
import sys, numpy as np
sys.path.insert(0,'work/lab')
from det1 import *
allr={0:[],1:[],2:[]}
for w,im in [('w13','CC_prior'),('w13','CC_recent'),('w04','MLO_recent'),('w06','CC_recent'),('w29','MLO_recent'),('w05','CC_recent'),('w21','MLO_recent'),('w25','CC_recent'),('w01','MLO_prior')]:
    a=np.load(f'data/{w}/{im}.npy').astype(np.float32); tg=np.load(f'data/{w}/{im}_target.npz')
    m=breast_mask(a); oc=octave_maps(a,m,n_oct=3,K=32)
    pm=ndi.binary_dilation(tg['mc_mask'],iterations=6)
    for k,o in enumerate(oc):
        t=o['t']; z=o['z']; f=o['f']; B=z-t
        # ridge crest points: local maxima of z along at least one axis ~ use t>0 & B>=4 & z local max in 3x3
        mx=(z==ndi.maximum_filter(z,5))&(B>=4)
        py,px=np.nonzero(mx); inp=pm[np.minimum(py*f,a.shape[0]-1),np.minimum(px*f,a.shape[1]-1)]
        r=(t[py,px]/B[py,px])[~inp]; allr[k].append(r)
        print(w,im,'oct',f,'n ridge-crest maxima',len(r),'quantiles 50,90,99,99.9 of t/B:',np.quantile(r,[.5,.9,.99,.999]).round(2) if len(r)>10 else '-')
for k in allr:
    r=np.concatenate(allr[k]); print('pooled oct',k,len(r),np.quantile(r,[.5,.9,.95,.99,.995,.999]).round(2))
