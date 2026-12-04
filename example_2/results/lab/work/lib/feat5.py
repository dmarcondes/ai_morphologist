"""signed colour-consistent radial edge statistic D vs tensor alignment A"""
import numpy as np
from scipy import ndimage as ndi
import v1core
core=v1core.load('operators/v5/core.py','v5core_f5')
from feat import RADII
def fields(rgb,lwir=None,radii=RADII):
    H,W=rgb.shape[:2]; cv=core.Conv((H,W),int(2.5*radii.max())+4); Y=core.whiten(rgb)
    G=[(ndi.gaussian_filter(Y[...,c],1.0,order=(1,0)),ndi.gaussian_filter(Y[...,c],1.0,order=(0,1))) for c in range(3)]
    tr=sum(gy*gy+gx*gx for gy,gx in G); w=np.minimum(-np.log(1-core.rank01(tr)+1e-6),5.0); nrm=np.sqrt(tr)+1e-9
    FQ=[(cv.fft(gy*w/nrm),cv.fft(gx*w/nrm)) for gy,gx in G]
    t1,t2=core.orient_tensor([Y[...,c] for c in range(3)],1.0); FA=(cv.fft(t1),cv.fft(t2))
    out={'A':[],'D':[],'Dbw':[]}
    for r in radii:
        out['A'].append(core.ring_align(cv,FA[0],FA[1],r))
        for name,bw in (('D',0.75),('Dbw',max(0.75,0.12*r))):
            def ky(y,x,rr): return np.where(np.abs(rr-r)<=bw,y/np.maximum(rr,1e-9),0.0)
            def kx(y,x,rr): return np.where(np.abs(rr-r)<=bw,x/np.maximum(rr,1e-9),0.0)
            n=float((np.abs(cv.rr-r)<=bw).sum())
            S=[(cv.corr(Fy,('ry',r,bw),ky)+cv.corr(Fx,('rx',r,bw),kx))/n for Fy,Fx in FQ]
            out[name].append(np.sqrt(sum(s*s for s in S)))
    return {k:np.stack(v).astype(np.float32) for k,v in out.items()}
