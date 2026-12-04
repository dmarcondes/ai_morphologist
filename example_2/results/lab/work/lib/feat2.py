"""Round-0 clean cue fields (v1). See operators for the final versions."""
import numpy as np
from scipy import ndimage as ndi
from feat import Conv, disc, ann, rmad, thermal_scalar, RADII, candidates
def whiten(rgb):
    X=rgb.reshape(-1,3).astype(np.float64); mu=X[::9].mean(0); C=np.cov(X[::9].T); ev,U=np.linalg.eigh(C)
    return ((rgb.astype(np.float64)-mu)@(U/np.sqrt(ev))).astype(np.float32)
def tensor(chans, sigma):
    """orientation tensor field of a (multi-channel) image: returns (T1,T2,w): T=(cos2th,sin2th) of the dominant
    gradient orientation, w = rank of gradient energy in the frame (uniform on [0,1])."""
    Jxx=Jyy=Jxy=0
    for c in chans:
        gy=ndi.gaussian_filter(c,sigma,order=(1,0)); gx=ndi.gaussian_filter(c,sigma,order=(0,1))
        Jxx=Jxx+gx*gx; Jyy=Jyy+gy*gy; Jxy=Jxy+gx*gy
    tr=Jxx+Jyy; nrm=np.sqrt((Jxx-Jyy)**2+4*Jxy**2)+1e-12
    w=(np.argsort(np.argsort(tr.ravel())).reshape(tr.shape)/tr.size).astype(np.float32)
    return ((Jxx-Jyy)/nrm*w).astype(np.float32), (2*Jxy/nrm*w).astype(np.float32)
def ring_align(cv, F1, F2, r, bw=0.75):
    """A(x,r) = mean over ring |rho-r|<=bw of w*cos(2(theta-phi)); theta gradient orientation, phi polar angle."""
    def k1(y,x,rr): return np.where(np.abs(rr-r)<=bw, (x*x-y*y)/np.maximum(rr*rr,1e-9), 0.0)
    def k2(y,x,rr): return np.where(np.abs(rr-r)<=bw, (2*x*y)/np.maximum(rr*rr,1e-9), 0.0)
    key=('n',r,bw)
    if key not in cv.kc: cv.kc[key]=float((np.abs(cv.rr-r)<=bw).sum())
    return (cv.apply_raw(F1,('rc',r,bw),k1)+cv.apply_raw(F2,('rs',r,bw),k2))/cv.kc[key]
def fields(rgb, lwir, radii=RADII, want=('C','A','T','TA')):
    H,W=rgb.shape[:2]; cv=Conv((H,W),int(2*radii.max())+4)
    Y=whiten(rgb); T,_=thermal_scalar(lwir)
    out={k:[] for k in want}
    FY=[cv.fft(Y[...,c]) for c in range(3)]; FT=cv.fft(T)
    if 'A' in want:
        t1,t2=tensor([Y[...,c] for c in range(3)],1.0); FA=(cv.fft(t1),cv.fft(t2))
    if 'TA' in want:
        t1,t2=tensor([T],2.0); FTA=(cv.fft(t1),cv.fft(t2))
    def std(a): m,s=rmad(a); return (a-m)/s
    for r in radii:
        if 'C' in want:
            d2=sum((cv.apply(FY[c],('d',r),disc(r))-cv.apply(FY[c],('a',r),ann(1.3*r,2*r)))**2 for c in range(3))
            out['C'].append(std(np.sqrt(d2)))
        if 'A' in want: out['A'].append(std(ring_align(cv,FA[0],FA[1],r)))
        if 'T' in want: out['T'].append(np.abs(std(cv.apply(FT,('d',r),disc(r))-cv.apply(FT,('a',r),ann(1.3*r,2*r)))))
        if 'TA' in want: out['TA'].append(std(ring_align(cv,FTA[0],FTA[1],r,bw=max(1.0,0.15*r))))
    return {k:np.stack(v).astype(np.float32) for k,v in out.items()}
def tail_logp(z, q0=0.90, q1=0.99, nb=4000):
    """-ln P(Z>=z): empirical (histogram cdf) below quantile q0, exponential extrapolation above"""
    a=z.ravel()[::3]; lo,hi=np.percentile(a,[0.01,99.99]); 
    h,e=np.histogram(a,bins=nb,range=(lo,hi)); cdf=np.concatenate([[0],np.cumsum(h)])/len(a)
    z0=np.interp(q0,cdf,e); z1=np.interp(q1,cdf,e); beta=max((z1-z0)/np.log((1-q0)/(1-q1)),1e-6)
    F=np.interp(z,e,cdf)
    lp=-np.log(np.maximum(1-F,1-q0))
    return np.where(z>z0,-np.log(1-q0)+(z-z0)/beta,lp).astype(np.float32)
def fisher(F, cues):
    from scipy.special import gammaincc
    out=[]
    for si in range(F[cues[0]].shape[0]):
        X=sum(tail_logp(F[k][si]) for k in cues)
        out.append(-np.log(np.maximum(gammaincc(len(cues),X),1e-300)))
    return np.stack(out).astype(np.float32)
