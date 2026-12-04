"""v1 core: multi-scale cue fields, per-scale null calibration, a-contrario score."""
import numpy as np
import scipy.fft as sfft
from scipy import ndimage as ndi
from scipy.special import gammaincc
RADII=np.round(2.0*1.25**np.arange(13),2)   # 2 .. 29.1 px
_KC={}
class Conv:
    def __init__(self, shape, pad):
        self.H,self.W=shape; self.pad=pad
        self.fs=(sfft.next_fast_len(self.H+2*pad,real=True),sfft.next_fast_len(self.W+2*pad,real=True))
        if self.fs not in _KC:
            yy,xx=np.meshgrid(np.fft.fftfreq(self.fs[0])*self.fs[0],np.fft.fftfreq(self.fs[1])*self.fs[1],indexing='ij')
            _KC[self.fs]=dict(yy=yy.astype(np.float32),xx=xx.astype(np.float32),rr=np.hypot(yy,xx).astype(np.float32),k={})
        c=_KC[self.fs]; self.yy=c['yy']; self.xx=c['xx']; self.rr=c['rr']; self.kc=c['k']
    def fft(self,im):
        return sfft.rfft2(np.pad(np.asarray(im,np.float32),self.pad,mode='reflect'),s=self.fs)
    def corr(self,F,key,fn,normalise=False):
        if key not in self.kc:
            k=fn(self.yy,self.xx,self.rr).astype(np.float32)
            if normalise: k=k/max(float(k.sum()),1e-9)
            self.kc[key]=np.conj(sfft.rfft2(k))
        out=sfft.irfft2(F*self.kc[key],s=self.fs); p=self.pad
        return out[p:p+self.H,p:p+self.W]
def thermal_scalar(lw):
    lw=lw.astype(np.float32); R,G,B=lw[...,0],lw[...,1],lw[...,2]
    if np.mean(np.abs(R-B))<4 and np.mean(np.abs(R-G))<4: return (R+G+B)/3.0
    return R+G+B*np.clip((G-160.)/60.,0,1)
def whiten(rgb):
    X=rgb.reshape(-1,3).astype(np.float64); mu=X[::9].mean(0); C=np.cov(X[::9].T)+1e-6*np.eye(3); ev,U=np.linalg.eigh(C)
    return ((rgb.astype(np.float64)-mu)@(U/np.sqrt(ev))).astype(np.float32)
def rank01(a):
    h,e=np.histogram(a,bins=4096); cdf=np.concatenate([[0],np.cumsum(h)])/a.size
    return np.interp(a,e,cdf).astype(np.float32)
def tensor(chans, sigma, wcap=5.0):
    Jxx=Jyy=Jxy=0
    for c in chans:
        gy=ndi.gaussian_filter(c,sigma,order=(1,0)); gx=ndi.gaussian_filter(c,sigma,order=(0,1))
        Jxx=Jxx+gx*gx; Jyy=Jyy+gy*gy; Jxy=Jxy+gx*gy
    tr=Jxx+Jyy; nrm=np.sqrt((Jxx-Jyy)**2+4*Jxy**2)+1e-12
    w=np.minimum(-np.log(1-rank01(tr)+1e-6),wcap)
    return ((Jxx-Jyy)/nrm*w).astype(np.float32), (2*Jxy/nrm*w).astype(np.float32)
def ring_align(cv,F1,F2,r,bw=0.75):
    def k1(y,x,rr): return np.where(np.abs(rr-r)<=bw,(x*x-y*y)/np.maximum(rr*rr,1e-9),0.0)
    def k2(y,x,rr): return np.where(np.abs(rr-r)<=bw,(2*x*y)/np.maximum(rr*rr,1e-9),0.0)
    n=float((np.abs(cv.rr-r)<=bw).sum()) if ('n',r,bw) not in cv.kc else cv.kc[('n',r,bw)]; cv.kc[('n',r,bw)]=n
    return (cv.corr(F1,('rc',r,bw),k1)+cv.corr(F2,('rs',r,bw),k2))/n
def disc(r): return lambda y,x,rr: rr<=r
def ann(a,b): return lambda y,x,rr: (rr>a)&(rr<=b)
def tail_logp(z, q0=0.90, q1=0.99, nb=4096):
    """-ln P_H0(Z>=z), H0 = the frame's own field: empirical below quantile q0, exponential tail above (rate from q0..q1)."""
    a=z.ravel()[::3]; lo,hi=np.percentile(a,[0.01,99.99]); hi=max(hi,lo+1e-6)
    h,e=np.histogram(a,bins=nb,range=(lo,hi)); cdf=np.concatenate([[0],np.cumsum(h)])/len(a)
    z0=np.interp(q0,cdf,e); z1=np.interp(q1,cdf,e); beta=max((z1-z0)/np.log((1-q0)/(1-q1)),1e-9)
    F=np.interp(z,e,cdf)
    return np.where(z>z0,-np.log(1-q0)+(z-z0)/beta,-np.log(np.maximum(1-F,1-q0))).astype(np.float32)
def cue_fields(rgb,lwir,radii=RADII,cues=('A','C','T')):
    H,W=rgb.shape[:2]; cv=Conv((H,W),int(2*radii.max())+4)
    Y=whiten(rgb); T=thermal_scalar(lwir)
    FY=[cv.fft(Y[...,c]) for c in range(3)]; FT=cv.fft(T)
    t1,t2=tensor([Y[...,c] for c in range(3)],1.0); FA=(cv.fft(t1),cv.fft(t2))
    out={k:[] for k in cues}
    for r in radii:
        if 'A' in cues: out['A'].append(ring_align(cv,FA[0],FA[1],r))
        if 'C' in cues:
            d2=sum((cv.corr(FY[c],('d',r),disc(r),True)-cv.corr(FY[c],('a',r),ann(1.3*r,2*r),True))**2 for c in range(3))
            out['C'].append(np.sqrt(d2))
        if 'T' in cues: out['T'].append(np.abs(cv.corr(FT,('d',r),disc(r),True)-cv.corr(FT,('a',r),ann(1.3*r,2*r),True)))
    return {k:np.stack(v) for k,v in out.items()}
def evidence(F, cues, radii=RADII):
    """per scale: Fisher combination of the cues' null tail probabilities -> -log10 NFA, NFA = Ntests(r) * p"""
    S,H,W=F[cues[0]].shape; out=np.empty((S,H,W),np.float32)
    for si in range(S):
        X=sum(tail_logp(F[k][si]) for k in cues)
        lp=-np.log(np.maximum(gammaincc(len(cues),X),1e-300)) if len(cues)>1 else X
        ntests=H*W/(np.pi*radii[si]**2)*S
        out[si]=(lp-np.log(ntests))/np.log(10)
    return out
def detect(E, radii=RADII, smin=-2.0, maxn=400):
    """local maxima over position and scale; greedy exclusion (two mines do not overlap)."""
    S=E.shape[0]; cand=[]
    M=E.max(0); A=E.argmax(0)
    pk=np.argwhere((M==ndi.maximum_filter(M,5))&(M>smin))
    v=M[pk[:,0],pk[:,1]]; o=np.argsort(-v)[:4*maxn]; pk=pk[o]; v=v[o]; rs=radii[A[pk[:,0],pk[:,1]]]
    keep=[]
    for i in range(len(pk)):
        ok=True
        for j in keep:
            if (pk[i,0]-pk[j,0])**2+(pk[i,1]-pk[j,1])**2 < max(rs[i],rs[j])**2*1.0: ok=False; break
        if ok: keep.append(i)
        if len(keep)>=maxn: break
    return np.column_stack([pk[keep],v[keep],rs[keep]]) if keep else np.zeros((0,4))
