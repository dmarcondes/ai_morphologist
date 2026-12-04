import numpy as np, json, sys
from scipy import ndimage as ndi
for w,im in [('w01','CC_recent'),('w11','CC_recent'),('w18','CC_recent'),('w21','CC_prior'),('w02','CC_prior')]:
    a=np.load(f'data/{w}/{im}.npy').astype(np.float32)
    print(w,im,a.shape,'min',a.min(),'frac0',(a==0).mean().round(3),'pcts',np.percentile(a[a>0],[1,5,25,50,75,95,99]).round(0))
    # high-pass residual: a - median3 ; robust sigma per intensity bin
    sm=ndi.gaussian_filter(a,1.0)
    r=a-ndi.uniform_filter(a,3)
    bg=ndi.gaussian_filter(a,8)
    mask=(ndi.minimum_filter(a,25)>0)
    bins=np.arange(0,4200,300)
    out=[]
    for lo,hi in zip(bins[:-1],bins[1:]):
        m=mask&(bg>=lo)&(bg<hi)
        if m.sum()>20000:
            v=r[m]; out.append((lo,int(m.sum()), round(1.4826*np.median(np.abs(v-np.median(v))),2)))
    print('  sigma(resid) by level:',out)
    # autocorrelation of residual a - gauss(2) in mid-level region
    hp=a-ndi.gaussian_filter(a,3)
    m=mask&(bg>1000)&(bg<3000)
    ys,xs=np.nonzero(m); 
    def ac(dy,dx):
        s=np.roll(np.roll(hp,dy,0),dx,1); mm=m&np.roll(np.roll(m,dy,0),dx,1)
        return float((hp[mm]*s[mm]).mean())
    v0=ac(0,0); print('  acf dx:',[round(ac(0,d)/v0,3) for d in range(1,6)],'dy:',[round(ac(d,0)/v0,3) for d in range(1,6)])
