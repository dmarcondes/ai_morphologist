import sys, time, numpy as np
sys.path.insert(0,'work/lab')
from det0 import *
from scipy import ndimage as ndi
def level_sigma(H, lev, mm, nb=24):
    # robust sigma of H as function of level (quantile bins), returns interpolated sigma map
    v=lev[mm]; qs=np.quantile(v[::17],np.linspace(0,1,nb+1)); 
    cen=[];sg=[]
    for lo,hi in zip(qs[:-1],qs[1:]):
        s=mm&(lev>=lo)&(lev<=hi); h=H[s][::5]
        cen.append((lo+hi)/2); sg.append(1.4826*np.median(np.abs(h-np.median(h))))
    return np.interp(lev,cen,sg), cen, sg
if __name__=="__main__":
 for w,im in [('w13','CC_prior'),('w01','CC_recent'),('w11','CC_recent'),('w21','CC_prior'),('w04','MLO_recent')]:
     a=np.load(f'data/{w}/{im}.npy').astype(np.float32)
     m=breast_mask(a); ys,xs=np.nonzero(m); y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1
     c=a[y0:y1,x0:x1]; mm=m[y0:y1,x0:x1]; mm=ndi.binary_erosion(mm,iterations=30)
     lev=ndi.gaussian_filter(c,8)
     print(w,im)
     for s in [1.0,1.5,2.5,4.0]:
         H=ndi.gaussian_filter(c,s)-ndi.gaussian_filter(c,2*s)
         sm,cen,sg=level_sigma(H,lev,mm)
         z=H/sm
         q=np.quantile(z[mm],[0.5,0.8413,0.9772,0.99865,0.9999683,1-2.87e-7])
         print(f'  s={s}: sig range {min(sg):.1f}-{max(sg):.1f}; z quantiles at Gaussian 0,1,2,3,4,5 sigma: {q.round(2)}  n(z>6)={int((z[mm]>6).sum())} max={z[mm].max():.1f}')
 