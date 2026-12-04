# E_scoring_shape.py : solidity / border contact / distance-transform peaks of target components (merge check)
import numpy as np
from scipy import ndimage as ndi
from scipy.spatial import ConvexHull
L='/lab'
for w in ['w%02d'%i for i in range(1,39)]:
    for im in ['CC_recent','MLO_recent','CC_prior','MLO_prior']:
        rm=np.load(f'{L}/data/{w}/{im}_target.npz')['region_mask']
        if not rm.any(): continue
        c,n=ndi.label(rm,np.ones((3,3),bool)); fo=ndi.find_objects(c)
        out=[]
        for j in range(n):
            sl=fo[j]; m=c[sl]==j+1; ys,xs=np.nonzero(m)
            pts=np.c_[ys,xs]; hull=ConvexHull(pts); sol=m.sum()/hull.volume
            border=sl[0].start==0 or sl[1].start==0 or sl[0].stop==rm.shape[0] or sl[1].stop==rm.shape[1]
            dt=ndi.distance_transform_edt(np.pad(m,1)); mx=dt.max()
            pk=ndi.label((dt==ndi.maximum_filter(dt,size=15))&(dt>0.6*mx))[1]
            out.append('sol=%.3f border=%s dtpeaks=%d'%(sol,border,pk))
        print(w,im,n,' | '.join(out),flush=True)
