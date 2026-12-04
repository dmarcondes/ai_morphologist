import sys, time, numpy as np
sys.path.insert(0,'work/lab')
from det1 import breast_mask, level_sigma
from scipy import ndimage as ndi
from skimage.morphology import diameter_opening, max_tree
w,im=sys.argv[1],sys.argv[2]
a=np.load(f'data/{w}/{im}.npy').astype(np.float32)
m=breast_mask(a); ys,xs=np.nonzero(m); y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1
c=a[y0:y1,x0:x1]; mm=m[y0:y1,x0:x1]
S=ndi.gaussian_filter(c,1.0); lev=ndi.gaussian_filter(c,8)
Hb=S-ndi.gaussian_filter(c,2.0)
sm,cen,sg=level_sigma(Hb,lev,ndi.binary_erosion(mm,iterations=30))
# anamorphosis Phi(g)=int dg/sigma(g)
g=np.arange(0,4097,dtype=np.float64); sgi=np.interp(g,cen,sg); Phi=np.concatenate([[0],np.cumsum(1/sgi)[:-1]])
J=np.interp(S,g,Phi).astype(np.float32)
print('J range',J.min(),J.max(),'sigma curve',np.round(sg[::4],1))
Jq=np.clip(np.rint(J*8),0,65535).astype(np.uint16)
for L in [int(v) for v in sys.argv[3:]] or (15,30,60):
    t0=time.time(); G=diameter_opening(Jq,L,connectivity=2); print('L',L,'time',round(time.time()-t0,1))
    T=(Jq.astype(np.float32)-G)/8
    T[~ndi.binary_erosion(mm,iterations=30)]=0
    print('   T quantiles 50,90,99,99.9,99.99:',np.quantile(T[mm],[.5,.9,.99,.999,.9999]).round(2),'max',T.max())
    np.save(f'/tmp/T_{w}_{im}_{L}.npy',T)
np.save(f'/tmp/off_{w}_{im}.npy',np.array([y0,x0]))
