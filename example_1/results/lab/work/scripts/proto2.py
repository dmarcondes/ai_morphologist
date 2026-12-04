import sys, time, numpy as np
sys.path.insert(0,'work/lab')
from det0 import *
from scipy import ndimage as ndi
for w,im in [('w01','CC_recent'),('w11','CC_recent'),('w04','MLO_recent'),('w21','CC_prior'),('w13','CC_prior')]:
    a=np.load(f'data/{w}/{im}.npy').astype(np.float32)
    m=breast_mask(a)
    ys,xs=np.nonzero(m); y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1
    c=a[y0:y1,x0:x1]; mm=m[y0:y1,x0:x1]
    t0=time.time(); S=ndi.gaussian_filter(c,1.0); B=sup_line_open(S,15); T=S-B; tt=time.time()-t0
    lev=ndi.gaussian_filter(c,10)
    mm=mm&ndi.binary_erosion(mm,iterations=30)
    print(w,im,c.shape,'time',round(tt,1),'frac breast',mm.mean().round(2))
    for lo in range(0,4000,400):
        s=mm&(lev>=lo)&(lev<lo+400)
        if s.sum()<50000: continue
        v=T[s]; q=np.percentile(v,[50,75,90,99,99.9,99.99])
        r=(S-ndi.uniform_filter(S,5))[s]; sg=1.4826*np.median(np.abs(r))
        print(f'  lev{lo:4d} n={s.sum():8d} q50={q[0]:.1f} q75={q[1]:.1f} q90={q[2]:.1f} sig={sg:.1f} | q90/sig={q[2]/sg:.2f} q99/q90={q[3]/q[2]:.2f} q99.9/q90={q[4]/q[2]:.2f} q99.99/q90={q[5]/q[2]:.2f}')
