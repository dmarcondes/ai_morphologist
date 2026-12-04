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

# ---------------- v2: six cues, summed evidence, peaks-over-threshold calibration -----------------
ALL_CUES=('A','C','E','M','T','TA')
def cue_fields2(rgb,lwir,radii=RADII,cues=ALL_CUES):
    H,W=rgb.shape[:2]; cv=Conv((H,W),int(2.5*radii.max())+4)
    Y=whiten(rgb); T=thermal_scalar(lwir)
    tr=0; Jxx=Jyy=Jxy=0
    for c in range(3):
        gy=ndi.gaussian_filter(Y[...,c],1.0,order=(1,0)); gx=ndi.gaussian_filter(Y[...,c],1.0,order=(0,1))
        Jxx=Jxx+gx*gx; Jyy=Jyy+gy*gy; Jxy=Jxy+gx*gy
    tr=Jxx+Jyy; nrm=np.sqrt((Jxx-Jyy)**2+4*Jxy**2)+1e-12
    w=np.minimum(-np.log(1-rank01(tr)+1e-6),5.0)                     # gradient surprise, Exp(1) under H0
    m=np.minimum(-np.log(1-rank01((Y**2).sum(-1))+1e-6),8.0)          # colour (RX) surprise
    FA=(cv.fft((Jxx-Jyy)/nrm*w),cv.fft(2*Jxy/nrm*w)); Fw=cv.fft(np.minimum(-np.log(1-rank01(tr)+1e-6),8.0)); Fm=cv.fft(m)
    FY=[cv.fft(Y[...,c]) for c in range(3)]; FT=cv.fft(T)
    t1,t2=tensor([T],2.0); FTA=(cv.fft(t1),cv.fft(t2))
    out={k:[] for k in cues}
    for r in radii:
        if 'A' in cues: out['A'].append(ring_align(cv,FA[0],FA[1],r))
        if 'C' in cues:
            d2=sum((cv.corr(FY[c],('d',r),disc(r),True)-cv.corr(FY[c],('a',r),ann(1.3*r,2*r),True))**2 for c in range(3))
            out['C'].append(np.sqrt(d2))
        if 'T' in cues: out['T'].append(np.abs(cv.corr(FT,('d',r),disc(r),True)-cv.corr(FT,('a',r),ann(1.3*r,2*r),True)))
        if 'E' in cues: out['E'].append(cv.corr(Fw,('d',1.1*r),disc(1.1*r),True)-cv.corr(Fw,('a2',r),ann(1.5*r,2.5*r),True))
        if 'M' in cues: out['M'].append(cv.corr(Fm,('d',r),disc(r),True)-cv.corr(Fm,('a2',r),ann(1.5*r,2.5*r),True))
        if 'TA' in cues: out['TA'].append(ring_align(cv,FTA[0],FTA[1],r,bw=max(1.0,0.15*r)))
    return {k:np.stack(v) for k,v in out.items()}
def summed_evidence(F,cues,weights=None):
    """X(x,s) = sum_k w_k * (-ln p_k(x,s)), p_k = null tail probability of cue k at scale s in this frame"""
    S=F[cues[0]].shape[0]; X=np.zeros(F[cues[0]].shape,np.float32)
    for k in cues:
        wk=1.0 if weights is None else weights[k]
        for si in range(S): X[si]+=wk*tail_logp(F[k][si])
    return X
def peaks(X, radii=RADII, maxn=600):
    """candidates: local maxima of max_s X, greedy exclusion of overlapping discs. rows y,x,X,r"""
    M=X.max(0); A=X.argmax(0)
    pk=np.argwhere(M==ndi.maximum_filter(M,5))
    v=M[pk[:,0],pk[:,1]]; o=np.argsort(-v)[:6*maxn]; pk=pk[o]; v=v[o]; rs=radii[A[pk[:,0],pk[:,1]]]
    keep=[]; ky=[];kx=[];kr=[]
    for i in range(len(pk)):
        if keep:
            d2=(pk[i,0]-np.array(ky))**2+(pk[i,1]-np.array(kx))**2
            if (d2<np.maximum(rs[i],np.array(kr))**2).any(): continue
        keep.append(i); ky.append(pk[i,0]); kx.append(pk[i,1]); kr.append(rs[i])
        if len(keep)>=maxn: break
    return np.column_stack([pk[keep],v[keep],rs[keep]])
def pot_nfa(v, k0=30, k1=150):
    """peaks-over-threshold: expected number of background peaks above each value, exponential tail fitted to the
    order statistics of ranks k0..k1 of the frame's own peaks. returns log10 NFA for each v (v sorted or not)."""
    s=np.sort(v)[::-1]; n=len(s)
    if n<k0+5: return np.zeros(len(v))
    k1=min(k1,n-1); beta=max((s[k0]-s[k1])/np.log(k1/k0),1e-6)
    return (np.log(k0)-(v-s[k0])/beta)/np.log(10)

# ---------------- v3: per-cue peak-level POT, object-level combination -----------------
def cue_logp(F):
    return {k:np.stack([tail_logp(F[k][si]) for si in range(F[k].shape[0])]) for k in F}
def pot_fit(v,k0=30,k1=150):
    s=np.sort(v)[::-1]; n=len(s)
    if n<k0+5: return (np.inf,1.0,0.0)
    k1=min(k1,n-1); beta=max((s[k0]-s[k1])/np.log(k1/k0),1e-6)
    return (s[k0],beta,np.log(k0))          # ln N(z) = ln k0 - (z - z_k0)/beta
def pot_lnN(z,fit):
    z0,beta,lk=fit
    return lk-(z-z0)/beta
def combine(LP, radii=RADII, maxn=500, mode='fisher'):
    cues=list(LP); S,H,W=LP[cues[0]].shape
    pk={k:peaks(LP[k],radii,maxn=400) for k in cues}
    fit={k:pot_fit(pk[k][:,2]) for k in cues}
    # candidate set: union of the per-cue peaks, ranked by their own-cue ln NFA, with exclusion
    allc=np.concatenate([np.column_stack([pk[k],pot_lnN(pk[k][:,2],fit[k])]) for k in cues])   # y,x,z,r,lnN
    o=np.argsort(allc[:,4]); allc=allc[o]
    keep=[]
    for i in range(len(allc)):
        if keep:
            K=allc[keep]; d2=(allc[i,0]-K[:,0])**2+(allc[i,1]-K[:,1])**2
            if (d2<np.maximum(allc[i,3],K[:,3])**2).any(): continue
        keep.append(i)
        if len(keep)>=maxn: break
    c=allc[keep]
    # per-cue evidence at each candidate: neighbourhood maximum (space r/3, scale +-1) of the cue's log-p field
    ev=np.zeros((len(c),len(cues)))
    for i,(y,x,z,r,_) in enumerate(c):
        si=int(np.argmin(np.abs(radii-r))); h=max(1,int(round(r/3))); y=int(y); x=int(x)
        sl=(slice(max(0,si-1),si+2),slice(max(0,y-h),y+h+1),slice(max(0,x-h),x+h+1))
        for j,k in enumerate(cues): ev[i,j]=-pot_lnN(LP[k][sl].max(),fit[k])
    if mode=='fisher': stat=np.maximum(ev,0).sum(1)
    else: stat=ev.max(1)
    return c,ev,stat

def combine2(LP, groups, radii=RADII, maxn=500):
    """groups: dict name -> list of cues. Within a group the cue log-p fields are summed (X_g), peaks of X_g are
    POT-calibrated; across groups (independent sensors) the calibrated tail probabilities are multiplied (Fisher)."""
    X={g:sum(LP[k] for k in cs) for g,cs in groups.items()}
    pk={g:peaks(X[g],radii,maxn=400) for g in X}; fit={g:pot_fit(pk[g][:,2]) for g in X}
    allc=np.concatenate([np.column_stack([pk[g],pot_lnN(pk[g][:,2],fit[g])]) for g in X])
    allc=allc[np.argsort(allc[:,4])]; keep=[]
    for i in range(len(allc)):
        if keep:
            K=allc[keep]; d2=(allc[i,0]-K[:,0])**2+(allc[i,1]-K[:,1])**2
            if (d2<np.maximum(allc[i,3],K[:,3])**2).any(): continue
        keep.append(i)
        if len(keep)>=maxn: break
    c=allc[keep]; gs=list(X); ev=np.zeros((len(c),len(gs)))
    for i,(y,x,z,r,_) in enumerate(c):
        si=int(np.argmin(np.abs(radii-r))); h=max(1,int(round(r/3))); y=int(y); x=int(x)
        sl=(slice(max(0,si-1),si+2),slice(max(0,y-h),y+h+1),slice(max(0,x-h),x+h+1))
        for j,g in enumerate(gs):
            lnN=pot_lnN(X[g][sl].max(),fit[g]); ev[i,j]=-(min(lnN,np.log(len(pk[g])))-np.log(len(pk[g])))   # -ln p, p=N/n<=1
    return c,ev,ev.sum(1)

# ---------------- v4: per-scale-band peaks-over-threshold -----------------
BANDS=[(0,3),(3,6),(6,9),(9,13)]
def band_peaks(X, radii=RADII, bands=BANDS, k0=25, k1=150, nmin=60, maxn=300):
    """peaks per scale band, each band calibrated on its own peak population (ranks k0..k1; k0 > 21 = number of
    mines in the field, so the fitted ranks are background whatever the frame). Bands with fewer than nmin peaks are
    merged with the next smaller band. returns rows y,x,X,r,log10NFA"""
    per=[]
    for (a,b) in bands:
        p=peaks(X[a:b],radii[a:b],maxn=maxn); per.append(p)
    # merge from the largest band downward
    merged=[]; cur=None
    for p in per[::-1]:
        cur=p if cur is None else np.concatenate([cur,p])
        if len(cur)>=nmin: merged.append(cur); cur=None
    if cur is not None:
        if merged: merged[-1]=np.concatenate([merged[-1],cur])
        else: merged.append(cur)
    out=[]
    for p in merged:
        fit=pot_fit(p[:,2],k0,k1); lnN=pot_lnN(p[:,2],fit)
        out.append(np.column_stack([p,(lnN+np.log(len(merged)))/np.log(10)]))
    c=np.concatenate(out); c=c[np.argsort(c[:,4])]; keep=[]
    for i in range(len(c)):
        if keep:
            K=c[keep]; d2=(c[i,0]-K[:,0])**2+(c[i,1]-K[:,1])**2
            if (d2<np.maximum(c[i,3],K[:,3])**2).any(): continue
        keep.append(i)
    return c[keep]
