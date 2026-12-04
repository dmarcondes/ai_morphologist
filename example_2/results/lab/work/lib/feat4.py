"""dense-radius ring alignment profiles; ring (max over radius tolerance) and disc-integrated statistics"""
import numpy as np
from scipy import ndimage as ndi
import v1core
core=v1core.load('operators/v4/core.py','v4core')
from feat import RADII
RMAX=36
def profiles(cv, F1, F2):
    """a(x,rho) for rho=1..RMAX: sum over the 1-px ring of w*cos(2(theta-phi)); also ring pixel counts"""
    out=[]; cnt=[]
    for rho in range(1,RMAX+1):
        def k1(y,x,rr,rho=rho): return np.where(np.abs(rr-rho)<=0.5,(x*x-y*y)/np.maximum(rr*rr,1e-9),0.0)
        def k2(y,x,rr,rho=rho): return np.where(np.abs(rr-rho)<=0.5,(2*x*y)/np.maximum(rr*rr,1e-9),0.0)
        if ('cnt',rho) not in cv.kc: cv.kc[('cnt',rho)]=float((np.abs(cv.rr-rho)<=0.5).sum())
        out.append((cv.corr(F1,('p1',rho),k1)+cv.corr(F2,('p2',rho),k2)).astype(np.float32)); cnt.append(cv.kc[('cnt',rho)])
    return np.stack(out),np.array(cnt)
def fields(rgb,lwir=None,radii=RADII):
    H,W=rgb.shape[:2]; cv=core.Conv((H,W),RMAX+6); Y=core.whiten(rgb)
    Jxx=Jyy=Jxy=0
    for c in range(3):
        gy=ndi.gaussian_filter(Y[...,c],1.0,order=(1,0)); gx=ndi.gaussian_filter(Y[...,c],1.0,order=(0,1))
        Jxx=Jxx+gx*gx; Jyy=Jyy+gy*gy; Jxy=Jxy+gx*gy
    tr=Jxx+Jyy; nrm=np.sqrt((Jxx-Jyy)**2+4*Jxy**2)+1e-12
    w=np.minimum(-np.log(1-core.rank01(tr)+1e-6),5.0)
    c2=(Jxx-Jyy)/nrm; s2=2*Jxy/nrm
    Pw,cnt=profiles(cv,cv.fft(c2*w),cv.fft(s2*w)); Pu,_=profiles(cv,cv.fft(c2),cv.fft(s2))
    cw=np.cumsum(Pw,0); cu=np.cumsum(Pu,0); cc=np.cumsum(cnt)
    out={k:[] for k in ['Aold','Aring','Uring','Dw','Du']}
    FA=(cv.fft(c2*w),cv.fft(s2*w))
    for r in radii:
        out['Aold'].append(core.ring_align(cv,FA[0],FA[1],r))
        lo=max(1,int(np.floor(0.89*r))); hi=min(RMAX-1,int(np.ceil(1.12*r)))
        def ring3(P,rho):  # 3-ring average around rho (index rho-1)
            a=max(0,rho-2); b=min(RMAX,rho+1); return P[a:b].sum(0)/cnt[a:b].sum()
        out['Aring'].append(np.max([ring3(Pw,rho) for rho in range(lo,hi+1)],0))
        out['Uring'].append(np.max([ring3(Pu,rho) for rho in range(lo,hi+1)],0))
        R=min(RMAX,max(1,int(round(1.05*r))))
        out['Dw'].append(cw[R-1]/cc[R-1]); out['Du'].append(cu[R-1]/cc[R-1])
    return {k:np.stack(v).astype(np.float32) for k,v in out.items()}
