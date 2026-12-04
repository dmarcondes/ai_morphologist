"""Exploratory feature fields (round 0). All convolutions by FFT with reflect padding."""
import numpy as np
from scipy import ndimage as ndi
RADII=np.round(2.0*1.25**np.arange(13),2)   # 2 .. 29.1 px
def thermal_scalar(lw):
    """Palette-agnostic increasing function of the scaled thermal value.
    grey: mean of channels. palette (black-purple-red-yellow-white): R+G increases along the palette up to
    yellow; B then increases to white (gated by G)."""
    lw=lw.astype(np.float32); R,G,B=lw[...,0],lw[...,1],lw[...,2]
    if np.mean(np.abs(R-B))<4 and np.mean(np.abs(R-G))<4: return (R+G+B)/3.0, 'grey'
    return R+G+B*np.clip((G-160.)/60.,0,1), 'palette'
import scipy.fft as sfft
_KC={}
class Conv:
    """FFT correlation with reflect padding; padded to fast FFT sizes; kernels cached per process."""
    def __init__(self, shape, pad):
        self.H,self.W=shape; self.pad=pad
        self.fs=(sfft.next_fast_len(self.H+2*pad,real=True),sfft.next_fast_len(self.W+2*pad,real=True))
        key=(self.fs,)
        if key not in _KC:
            yy,xx=np.meshgrid(np.fft.fftfreq(self.fs[0])*self.fs[0],np.fft.fftfreq(self.fs[1])*self.fs[1],indexing='ij')
            _KC[key]=dict(yy=yy,xx=xx,rr=np.hypot(yy,xx),k={})
        c=_KC[key]; self.yy=c['yy']; self.xx=c['xx']; self.rr=c['rr']; self.kc=c['k']
    def fft(self,im):
        p=self.pad; a=np.pad(np.asarray(im,np.float32),p,mode='reflect')
        return sfft.rfft2(a,s=self.fs)
    def kern(self,key,mask_fn):
        if key not in self.kc:
            k=mask_fn(self.yy,self.xx,self.rr).astype(np.float32); s=k.sum()
            self.kc[key]=np.conj(sfft.rfft2(k/s if s>0 else k))
        return self.kc[key]
    def kern_raw(self,key,fn):
        if key not in self.kc: self.kc[key]=np.conj(sfft.rfft2(fn(self.yy,self.xx,self.rr).astype(np.float32)))
        return self.kc[key]
    def apply_raw(self,F,key,fn):
        out=sfft.irfft2(F*self.kern_raw(key,fn),s=self.fs)
        p=self.pad; return out[p:p+self.H,p:p+self.W]
    def apply(self,F,key,mask_fn):
        out=sfft.irfft2(F*self.kern(key,mask_fn),s=self.fs)
        p=self.pad; return out[p:p+self.H,p:p+self.W]
def disc(r):  return lambda y,x,rr: rr<=r
def ann(r0,r1): return lambda y,x,rr: (rr>r0)&(rr<=r1)
def rmad(a):
    a=a.ravel()[::7]; m=np.median(a); return m, 1.4826*np.median(np.abs(a-m))+1e-9
def lum(rgb): return rgb.astype(np.float32)@np.array([0.299,0.587,0.114],np.float32)
def grad(im,s=1.0):
    gy=ndi.gaussian_filter(im,s,order=(1,0)); gx=ndi.gaussian_filter(im,s,order=(0,1)); return gy,gx
def align_field(cv, gy, gx, r, K=8):
    """fraction of circle (radius r) points whose gradient orientation (mod pi) is within pi/(2K)*... of radial."""
    th=np.arctan2(gy,gx)  # gradient direction
    mag=np.hypot(gy,gx)
    out=0; 
    # bins of orientation mod pi, K bins of width pi/K ; tolerance = +-pi/(2K)*1 -> p=1/K
    ob=np.floor(((th%np.pi)/np.pi*K)+0.5).astype(int)%K
    for k in range(K):
        a=k*np.pi/K
        B=(ob==k).astype(np.float64)
        def arc(y,x,rr,a=a):
            ang=np.arctan2(y,x)%np.pi
            d=np.abs(((ang-a+np.pi/2)%np.pi)-np.pi/2)
            return (np.abs(rr-r)<=0.75)&(d<=np.pi/(2*K))
        # un-normalised count: use raw mask sum
        nk=('arcn',r,k,K)
        if nk not in cv.kc: cv.kc[nk]=arc(cv.yy,cv.xx,cv.rr).sum()
        out=out+cv.apply(cv.fft(B),('arc',r,k,K),arc)*cv.kc[nk]
    nk=('arcN',r)
    if nk not in cv.kc: cv.kc[nk]=((np.abs(cv.rr-r)<=0.75)).sum()
    ntot=cv.kc[nk]
    return out/ntot
def fields(rgb, lwir, radii=RADII):
    H,W=rgb.shape[:2]; cv=Conv((H,W),int(2*radii.max())+4)
    rgbf=rgb.astype(np.float32); L=lum(rgb); T,_=thermal_scalar(lwir)
    gy,gx=grad(L,1.0); gm=np.hypot(gy,gx); tgy,tgx=grad(T,1.0)
    FC=[cv.fft(rgbf[...,c]) for c in range(3)]; FG=cv.fft(gm); FT=cv.fft(T)
    out={k:[] for k in ['zC','zS','zT','zAr','zAt']}
    for r in radii:
        d=np.stack([cv.apply(FC[c],('d',r),disc(r))-cv.apply(FC[c],('a',r),ann(1.3*r,2*r)) for c in range(3)],-1)
        s=np.array([rmad(d[...,c])[1] for c in range(3)]); m=np.array([rmad(d[...,c])[0] for c in range(3)])
        dc=np.clip((d-m)/s,-3,3).reshape(-1,3)[::5]; cov=np.cov(dc.T)*1.0/0.97
        dn=(d-m)/s; ic=np.linalg.inv(cov)
        out['zC'].append(np.sqrt(np.einsum('...i,ij,...j->...',dn,ic,dn)))
        ein=cv.apply(FG,('d',0.8*r),disc(max(0.8*r,1.0))); ebg=cv.apply(FG,('a',r),ann(1.3*r,2*r))
        ls=np.log((ebg+1e-3)/(ein+1e-3)); m_,s_=rmad(ls); out['zS'].append((ls-m_)/s_)
        t=cv.apply(FT,('d',r),disc(r))-cv.apply(FT,('a',r),ann(1.3*r,2*r)); m_,s_=rmad(t); out['zT'].append((t-m_)/s_)
        a=align_field(cv,gy,gx,r); m_,s_=rmad(a); out['zAr'].append((a-m_)/s_)
        a=align_field(cv,tgy,tgx,r); m_,s_=rmad(a); out['zAt'].append((a-m_)/s_)
    return {k:np.stack(v).astype(np.float32) for k,v in out.items()}

def fields2(rgb, lwir, radii=RADII):
    """second exploratory set: zC (colour contrast, bg-normalised), zW (contrast / interior heterogeneity),
    zT (thermal contrast signed), zAr (rgb radial alignment)"""
    H,W=rgb.shape[:2]; cv=Conv((H,W),int(2*radii.max())+4)
    X=rgb.reshape(-1,3).astype(np.float64); mu=X[::9].mean(0); C=np.cov(X[::9].T)
    ev,U=np.linalg.eigh(C); Wh=(U/np.sqrt(ev))            # whitening: frame colours -> unit covariance
    Y=((rgb.astype(np.float64)-mu)@Wh).astype(np.float32)  # (H,W,3) whitened colour
    L=lum(rgb); T,_=thermal_scalar(lwir)
    gy,gx=grad(L,1.0)
    FY=[cv.fft(Y[...,c]) for c in range(3)]; FY2=[cv.fft(Y[...,c]**2) for c in range(3)]; FT=cv.fft(T)
    # sensor-noise floor in whitened units: low percentile of 3x3 local std
    ls=np.sqrt(np.maximum(sum(ndi.uniform_filter(Y[...,c]**2,3)-ndi.uniform_filter(Y[...,c],3)**2 for c in range(3))/3,0))
    s0=np.percentile(ls,5)+1e-3
    out={k:[] for k in ['zC','zW','zT','zAr']}
    for r in radii:
        ri=max(0.75*r,1.0)
        mi=[cv.apply(FY[c],('d',ri),disc(ri)) for c in range(3)]
        ma=[cv.apply(FY[c],('a',r),ann(1.3*r,2*r)) for c in range(3)]
        vi=sum(cv.apply(FY2[c],('d',ri),disc(ri))-mi[c]**2 for c in range(3))/3
        d2=sum((mi[c]-ma[c])**2 for c in range(3))
        d=np.sqrt(d2); m_,s_=rmad(d); out['zC'].append((d-m_)/s_)
        w=0.5*np.log(d2+1e-6)-0.5*np.log(np.maximum(vi,0)+s0**2); m_,s_=rmad(w); out['zW'].append((w-m_)/s_)
        t=cv.apply(FT,('d',r),disc(r))-cv.apply(FT,('a',r),ann(1.3*r,2*r)); m_,s_=rmad(t); out['zT'].append((t-m_)/s_)
        a=align_field(cv,gy,gx,r); m_,s_=rmad(a); out['zAr'].append((a-m_)/s_)
    return {k:np.stack(v).astype(np.float32) for k,v in out.items()}
def candidates(z3, radii=RADII, topk=150):
    """per-scale 2-D local maxima (window ~ radius); returns array (n,4): y,x,scale_index,z"""
    out=[]
    for si,r in enumerate(radii):
        z=z3[si]; w=int(2*max(2,round(r*0.7))+1)
        pk=np.argwhere((z==ndi.maximum_filter(z,w))&(z>1.0))
        v=z[pk[:,0],pk[:,1]]; o=np.argsort(-v)[:topk]
        out.append(np.column_stack([pk[o],np.full(len(o),si),v[o]]))
    return np.concatenate(out)

def tail_logp(z, q0=0.90, q1=0.99):
    """-ln P(Z>=z) for a field: empirical up to q0, exponential extrapolation beyond, slope from (q0,q1)."""
    s=np.sort(z.ravel()[::5]); n=len(s)
    z0=s[int(q0*n)]; z1=s[int(q1*n)]; beta=max((z1-z0)/np.log((1-q0)/(1-q1)),1e-6)
    rank=np.searchsorted(s,z.ravel()).reshape(z.shape)/n
    lp=-np.log(np.maximum(1-rank,1-q0))
    hi=z>z0
    lp[hi]=-np.log(1-q0)+(z[hi]-z0)/beta
    return lp.astype(np.float32)
def fisher_fields(F, cues):
    """Fisher combination per scale of the given cue fields (each (S,H,W)); returns -ln p_comb per scale"""
    from scipy.special import gammaincc
    S=F[cues[0]].shape[0]; out=[]
    for si in range(S):
        X=sum(tail_logp(F[k][si]) for k in cues)
        k=len(cues)
        # survival of Gamma(k,1) at X : Q(k,X)
        out.append(-np.log(np.maximum(gammaincc(k,X),1e-300)))
    return np.stack(out).astype(np.float32)
