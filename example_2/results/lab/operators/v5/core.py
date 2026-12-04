"""v5 core. Cue fields -> per-scale null calibration -> candidates -> per-band peaks-over-threshold calibration ->
per-frame two-component (Lehmann) mixture over calibrated evidences -> object formation."""
import numpy as np
import scipy.fft as sfft
from scipy import ndimage as ndi
RADII=np.round(2.0*1.25**np.arange(13),2)       # 2 .. 29.1 px
BANDS=[(0,3),(3,6),(6,9),(9,13)]                # scale-index bands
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
def orient_tensor(chans, sigma, wcap=5.0, local=0.0):
    """weighted orientation field: (w cos2theta, w sin2theta); theta = dominant gradient orientation (structure
    tensor summed over channels); w = -ln P_H0(gradient energy >= observed) (Exp(1) under the frame's own law).
    local>0: energy is first divided by its local mean (Gaussian window of that sigma)."""
    Jxx=Jyy=Jxy=0
    for c in chans:
        gy=ndi.gaussian_filter(c,sigma,order=(1,0)); gx=ndi.gaussian_filter(c,sigma,order=(0,1))
        Jxx=Jxx+gx*gx; Jyy=Jyy+gy*gy; Jxy=Jxy+gx*gy
    tr=Jxx+Jyy; nrm=np.sqrt((Jxx-Jyy)**2+4*Jxy**2)+1e-12
    e=tr/(ndi.gaussian_filter(tr,local)+1e-9) if local>0 else tr
    w=np.minimum(-np.log(1-rank01(e)+1e-6),wcap)
    return ((Jxx-Jyy)/nrm*w).astype(np.float32),(2*Jxy/nrm*w).astype(np.float32)
def ring_align(cv,F1,F2,r,bw=0.75):
    def k1(y,x,rr): return np.where(np.abs(rr-r)<=bw,(x*x-y*y)/np.maximum(rr*rr,1e-9),0.0)
    def k2(y,x,rr): return np.where(np.abs(rr-r)<=bw,(2*x*y)/np.maximum(rr*rr,1e-9),0.0)
    if ('n',r,bw) not in cv.kc: cv.kc[('n',r,bw)]=float((np.abs(cv.rr-r)<=bw).sum())
    return (cv.corr(F1,('rc',r,bw),k1)+cv.corr(F2,('rs',r,bw),k2))/cv.kc[('n',r,bw)]
def disc(r): return lambda y,x,rr: rr<=r
def ann(a,b): return lambda y,x,rr: (rr>a)&(rr<=b)
def sector(a,b,k):
    def f(y,x,rr):
        q=(np.floor((np.arctan2(y,x)+np.pi/4)/(np.pi/2)).astype(int))%4
        return (rr>a)&(rr<=b)&(q==k)
    return f
def contrast(cv,F,r,robust=True):
    """mean over the disc of radius r minus the background level of the annulus [1.3r,2r]; robust: the annulus level
    is the median of its four quadrant means (an object lying in one quadrant of the annulus does not move it)."""
    d=cv.corr(F,('d',r),disc(r),True)
    if not robust: return d-cv.corr(F,('a',r),ann(1.3*r,2*r),True)
    q=np.sort(np.stack([cv.corr(F,('s',r,k),sector(1.3*r,2*r,k),True) for k in range(4)]),0)
    return d-0.5*(q[1]+q[2])
def iso_contrast(cv,FY,r):
    """isolated-object colour contrast: delta_k = disc mean - mean of annulus quadrant k (k=1..4), d = direction of
    the mean delta; statistic = min_k <delta_k,d>: the disc differs from its surround on every side."""
    D=np.stack([cv.corr(F,('d',r),disc(r),True) for F in FY],-1)
    dl=[D-np.stack([cv.corr(F,('s',r,k),sector(1.3*r,2*r,k),True) for F in FY],-1) for k in range(4)]
    m=sum(dl)/4; d=m/(np.linalg.norm(m,axis=-1,keepdims=True)+1e-9)
    return np.min(np.stack([(x*d).sum(-1) for x in dl]),0)
def tail_logp(z,q0=0.90,q1=0.99,nb=4096):
    a=z.ravel()[::3]; lo,hi=np.percentile(a,[0.01,99.99]); hi=max(hi,lo+1e-6)
    h,e=np.histogram(a,bins=nb,range=(lo,hi)); cdf=np.concatenate([[0],np.cumsum(h)])/len(a)
    z0=np.interp(q0,cdf,e); z1=np.interp(q1,cdf,e); beta=max((z1-z0)/np.log((1-q0)/(1-q1)),1e-9)
    F=np.interp(z,e,cdf)
    return np.where(z>z0,-np.log(1-q0)+(z-z0)/beta,-np.log(np.maximum(1-F,1-q0))).astype(np.float32)
def cue_logp(rgb,lwir,radii=RADII,cues=('A','T','TA','C'),local=0.0,robust=True):
    H,W=rgb.shape[:2]; cv=Conv((H,W),int(2.5*radii.max())+4)
    Y=whiten(rgb); T=thermal_scalar(lwir); out={}
    if 'A' in cues:
        t1,t2=orient_tensor([Y[...,c] for c in range(3)],1.0,local=local); FA=(cv.fft(t1),cv.fft(t2))
        out['A']=np.stack([tail_logp(ring_align(cv,FA[0],FA[1],r)) for r in radii])
    if 'C' in cues:
        FY=[cv.fft(Y[...,c]) for c in range(3)]
        out['C']=np.stack([tail_logp(np.sqrt(sum(contrast(cv,FY[c],r,robust)**2 for c in range(3)))) for r in radii])
    if 'CI' in cues:
        FY=[cv.fft(Y[...,c]) for c in range(3)]
        out['CI']=np.stack([tail_logp(iso_contrast(cv,FY,r)) for r in radii])
    if 'T' in cues:
        FT=cv.fft(T)
        out['T']=np.stack([tail_logp(np.abs(contrast(cv,FT,r,robust))) for r in radii])
    if 'TA' in cues:
        t1,t2=orient_tensor([T],2.0); FTA=(cv.fft(t1),cv.fft(t2))
        out['TA']=np.stack([tail_logp(ring_align(cv,FTA[0],FTA[1],r,bw=max(1.0,0.15*r))) for r in radii])
    return out
def peaks(X,radii,maxn=120):
    M=X.max(0); A=X.argmax(0)
    pk=np.argwhere(M==ndi.maximum_filter(M,5)); v=M[pk[:,0],pk[:,1]]; o=np.argsort(-v)[:6*maxn]; pk=pk[o]; v=v[o]; rs=radii[A[pk[:,0],pk[:,1]]]
    keep=[]; ky=[];kx=[];kr=[]
    for i in range(len(pk)):
        if keep:
            d2=(pk[i,0]-np.array(ky))**2+(pk[i,1]-np.array(kx))**2
            if (d2<np.maximum(rs[i],np.array(kr))**2).any(): continue
        keep.append(i); ky.append(pk[i,0]); kx.append(pk[i,1]); kr.append(rs[i])
        if len(keep)>=maxn: break
    return np.column_stack([pk[keep],rs[keep]]).astype(float)
def candidates(stats, radii=RADII, bands=BANDS, maxn=120):
    """stats: dict name -> (S,H,W) evidence field. candidates = per-band peaks of each statistic (deduplicated);
    evidence of each statistic at each candidate = maximum over the neighbourhood (space r/3, scale +-1). rows y,x,r,ev.."""
    c=np.concatenate([peaks(Z[a:b],radii[a:b],maxn) for Z in stats.values() for (a,b) in bands])
    keep=[]
    for i in range(len(c)):
        if keep:
            K=c[keep]; d2=(c[i,0]-K[:,0])**2+(c[i,1]-K[:,1])**2
            if ((d2<(0.5*np.minimum(c[i,2],K[:,2]))**2)&(np.maximum(c[i,2],K[:,2])/np.minimum(c[i,2],K[:,2])<1.6)).any(): continue
        keep.append(i)
    c=c[keep]; ev=np.zeros((len(c),len(stats)),np.float32)
    for i,(y,x,r) in enumerate(c):
        si=int(np.argmin(np.abs(radii-r))); h=max(1,int(round(r/3))); y=int(y); x=int(x)
        sl=(slice(max(0,si-1),si+2),slice(max(0,y-h),y+h+1),slice(max(0,x-h),x+h+1))
        for j,Z in enumerate(stats.values()): ev[i,j]=Z[sl].max()
    return np.column_stack([c,ev])
EDGES=[0,3.5,7.0,13.5,99]
def unit_exp(r,z,edges=EDGES,nmin=60,k0=25,k1=150):
    """u=-ln p; p = null tail probability of z among the frame's candidates of the same scale band: rank/n in the
    bulk, exponential (peaks-over-threshold) extrapolation above rank k0 (k0 > 21 mines in the field)."""
    b=np.digitize(r,edges)-1; groups=[]; cur=np.zeros(len(r),bool)
    for j in range(len(edges)-2,-1,-1):
        cur=cur|(b==j)
        if cur.sum()>=nmin: groups.append(cur); cur=np.zeros(len(r),bool)
    if cur.any():
        if groups: groups[-1]=groups[-1]|cur
        else: groups.append(cur)
    u=np.zeros(len(r))
    for g in groups:
        v=z[g]; n=len(v); s=np.sort(v)[::-1]
        rank=n-np.searchsorted(s[::-1],v,side='left'); lnp=np.log(np.maximum(rank,1)/n)
        if n>=k0+8:
            kk=min(k1,n-1); beta=max((s[k0]-s[kk])/np.log(kk/k0),1e-6)
            top=v>s[k0]; lnp[top]=np.log(k0/n)-(v[top]-s[k0])/beta
        u[g]=-lnp
    return u
def mixture_b(U,band,iters=60,pi0=0.03,a0=0.3,prior_n=2.0):
    """as mixture(), with one mixing proportion per scale band (the frame's own size distribution of mines)."""
    n,K=U.shape; a=np.full(K,a0); nb=int(band.max())+1; pi=np.full(nb,pi0)
    for _ in range(iters):
        ll=np.log(a).sum()+((1-a)*U).sum(1); pr=pi[band]; r=1/(1+(1-pr)/pr*np.exp(-np.clip(ll,-50,50)))
        sr=r.sum()+prior_n; a=np.minimum(sr/((r[:,None]*U).sum(0)+prior_n/a0),1.0)
        for b in range(nb):
            m=band==b; pi[b]=np.clip((r[m].sum()+0.5)/(m.sum()+10),1e-4,0.3) if m.any() else pi0
    pr=pi[band]
    return np.log(a).sum()+((1-a)*U).sum(1)+np.log(pr/(1-pr)),a,pi
def mixture3(U,band,ic,iters=80,pi0=0.02,a0=0.3,prior_n=2.0):
    """three populations of candidates. texture: every evidence ~ Exp(1). natural compact objects (stones, soil
    patches, leaves, holes): isolated like mines -- column ic (isolation contrast) ~ Exp(a_ic) -- but null-like in the
    other evidences. mines: Exp(a_k) in every evidence. One mine proportion per scale band, one object proportion.
    returns ln[P(mine)/(P(texture)+P(object))], a, (pi_m, pi_o)"""
    n,K=U.shape; a=np.full(K,a0); nb=int(band.max())+1; pm=np.full(nb,pi0); po=pi0
    for _ in range(iters):
        lm=np.log(a).sum()+((1-a)*U).sum(1); lob=np.log(a[ic])+(1-a[ic])*U[:,ic]
        wm=pm[band]*np.exp(np.clip(lm,-60,60)); wo=po*np.exp(np.clip(lob,-60,60)); w0=1-pm[band]-po
        tot=wm+wo+w0; rm=wm/tot; ro=wo/tot
        for k in range(K):
            rr=rm+ro if k==ic else rm
            a[k]=min((rr.sum()+prior_n)/((rr*U[:,k]).sum()+prior_n/a0),1.0)
        for b in range(nb):
            m=band==b; pm[b]=np.clip((rm[m].sum()+0.5)/(m.sum()+10),1e-4,0.3) if m.any() else pi0
        po=float(np.clip((ro.sum()+0.5)/(n+10),1e-4,0.3))
    lm=np.log(a).sum()+((1-a)*U).sum(1); lob=np.log(a[ic])+(1-a[ic])*U[:,ic]
    lo=np.log(pm[band])+lm-np.logaddexp(np.log(1-pm[band]-po),np.log(po)+lob)
    return lo,a,(pm,po)
def mixture(U,iters=50,pi0=0.03,a0=0.3,prior_n=2.0):
    """candidates ~ (1-pi) prod Exp(1) + pi prod Exp(a_k), a_k<=1 (Lehmann alternatives). EM for (pi,a) on the frame.
    returns posterior log-odds of 'mine' per candidate, a, pi"""
    n,K=U.shape; a=np.full(K,a0); pi=pi0
    for _ in range(iters):
        ll=np.log(a).sum()+((1-a)*U).sum(1); r=1/(1+(1-pi)/pi*np.exp(-np.clip(ll,-50,50)))
        sr=r.sum()+prior_n; a=np.minimum(sr/((r[:,None]*U).sum(0)+prior_n/a0),1.0); pi=np.clip((r.sum()+0.5)/(n+10),1e-4,0.3)
    return np.log(a).sum()+((1-a)*U).sum(1)+np.log(pi/(1-pi)),a,pi
OVERLAP=[False]
def objects(c,lo,link=-2.0):
    """object formation. Candidates with posterior log-odds >= link are linked when the centre of one lies inside the
    disc of the other; each connected component is one object (two mines do not overlap), reported at its most
    probable member with the union of the member discs as extent. Remaining candidates join an object if their
    centre lies in its extent, else stand alone."""
    sig=np.nonzero(lo>=link)[0]; n=len(sig); parent=list(range(n))
    def find(i):
        while parent[i]!=i: parent[i]=parent[parent[i]]; i=parent[i]
        return i
    if n>1:
        P=c[sig]; d=np.hypot(P[:,0][:,None]-P[:,0][None],P[:,1][:,None]-P[:,1][None]); L=d<((P[:,2][:,None]+P[:,2][None]) if OVERLAP[0] else np.maximum(P[:,2][:,None],P[:,2][None]))
        for i,j in zip(*np.nonzero(np.triu(L,1))): parent[find(i)]=find(j)
    out=[]
    comp={}
    for k in range(n): comp.setdefault(find(k),[]).append(sig[k])
    for mem in comp.values():
        mem=np.array(mem); b_=mem[np.argmax(lo[mem])]
        R=max(np.hypot(c[m,0]-c[b_,0],c[m,1]-c[b_,1])+c[m,2] for m in mem)
        out.append([c[b_,0],c[b_,1],lo[b_],R])
    out.sort(key=lambda t:-t[2])
    oy=[o[0] for o in out]; ox=[o[1] for o in out]; oR=[o[3] for o in out]
    rest=np.nonzero(lo<link)[0]; rest=rest[np.argsort(-lo[rest])]
    for i in rest:
        y,x,r=c[i,:3]
        if oy:
            d=np.hypot(np.array(oy)-y,np.array(ox)-x)
            if (d<np.maximum(np.array(oR),r)).any(): continue
        oy.append(y); ox.append(x); oR.append(r); out.append([y,x,lo[i],r])
    return np.array(out).reshape(-1,4)
class PeakLaw:
    """null law of a statistic's peaks in each scale band: the frame's own population of local maxima of the field
    (after exclusion), rank-based in the bulk, exponential tail fitted on ranks k0..k1 (k0 > 21 mines in the field).
    Bands with too few peaks are merged with the next smaller-scale band."""
    def __init__(self,Z,radii=RADII,bands=BANDS,k0=25,k1=150,nmin=60,maxn=400):
        self.pk=[peaks(Z[a:b],radii[a:b],maxn) for (a,b) in bands]
        self.vals=[np.array([Z[a:b,int(y),int(x)].max() for y,x,_ in p]) for p,(a,b) in zip(self.pk,bands)]
        self.edges=[radii[a] for a,_ in bands]+[1e9]
        # merge sparse bands from the largest scale downward
        groups=[]; cur=[]
        for j in range(len(bands)-1,-1,-1):
            cur.append(j)
            if sum(len(self.vals[i]) for i in cur)>=nmin: groups.append(cur); cur=[]
        if cur:
            if groups: groups[-1]+=cur
            else: groups.append(cur)
        self.law={}
        for g in groups:
            v=np.sort(np.concatenate([self.vals[i] for i in g]))[::-1]; n=len(v)
            if n>=k0+8:
                kk=min(k1,n-1); beta=max((v[k0]-v[kk])/np.log(kk/k0),1e-6); fit=(v[k0],beta,k0)
            else: fit=None
            for i in g: self.law[i]=(v,fit)
    def u(self,r,z):
        """-ln p of evidence z at radius r:  p = N(z)/n, N = expected number of background peaks >= z in the band"""
        b=np.clip(np.searchsorted(self.edges,r,side='right')-1,0,len(self.pk)-1); out=np.zeros(len(z))
        for j in np.unique(b):
            m=b==j; v,fit=self.law[j]; n=len(v); zz=z[m]
            rank=n-np.searchsorted(v[::-1],zz,side='left'); lnN=np.log(np.clip(rank,1,n))
            if fit is not None:
                top=zz>fit[0]; lnN[top]=np.log(fit[2])-(zz[top]-fit[0])/fit[1]
            out[m]=np.log(n)-lnN
        return np.maximum(out,0)
def unit_exp2(r,z,edges=EDGES,nmin=60,k0=25,tail=0.3):
    """u=-ln p of each candidate's evidence under the null law of the candidate set itself, per scale band:
    p=rank/n in the bulk; above rank k0 the exponential law fitted to ranks k0..tail*n (peaks over threshold).
    k0=25 > 21 (mines in the field): the fitted ranks are background whatever the frame."""
    b=np.digitize(r,edges)-1; groups=[]; cur=np.zeros(len(r),bool)
    for j in range(len(edges)-2,-1,-1):
        cur=cur|(b==j)
        if cur.sum()>=nmin: groups.append(cur); cur=np.zeros(len(r),bool)
    if cur.any():
        if groups: groups[-1]=groups[-1]|cur
        else: groups.append(cur)
    u=np.zeros(len(r))
    for g in groups:
        v=z[g]; n=len(v); s_=np.sort(v)[::-1]
        rank=n-np.searchsorted(s_[::-1],v,side='left'); lnp=np.log(np.maximum(rank,1)/n)
        k1=int(max(k0+15,round(tail*n)))
        if n>k1+5:
            beta=max((s_[k0]-s_[k1])/np.log(k1/k0),1e-6); top=v>s_[k0]; lnp[top]=np.log(k0/n)-(v[top]-s_[k0])/beta
        u[g]=-lnp
    return u
def context_u(c,lo,ob,shape,conf=0.0,step=4):
    """spatial-context evidence. D = objects with posterior log-odds >= conf. For each candidate, s = distance to the
    nearest member of D other than its own object; p = fraction of the frame area that is as close to that set
    (the law of s for clutter spread uniformly over the frame); u=-ln p ~ Exp(1) under H0."""
    D=ob[ob[:,2]>=conf]; n=len(c); u=np.zeros(n)
    if len(D)<2: return u,False
    H,W=shape; gy,gx=np.mgrid[step//2:H:step,step//2:W:step]; gy=gy.ravel(); gx=gx.ravel()
    dg=np.hypot(gy[:,None]-D[:,0][None],gx[:,None]-D[:,1][None])           # grid -> each D
    dc=np.hypot(c[:,0][:,None]-D[:,0][None],c[:,1][:,None]-D[:,1][None])   # cand -> each D
    own=dc<np.maximum(D[:,3][None],c[:,2][:,None])                         # candidate belongs to that object
    g_all=np.sort(dg.min(1))
    # leave-one-out minima of the grid distances
    o=np.argsort(dg,1)[:,:2]; d1=np.take_along_axis(dg,o[:,:1],1)[:,0]; d2=np.take_along_axis(dg,o[:,1:2],1)[:,0]; first=o[:,0]
    for i in range(n):
        ex=np.nonzero(own[i])[0]
        if len(ex)==0: s_=dc[i].min(); p=np.searchsorted(g_all,s_,side='right')/len(g_all)
        else:
            j=ex[0]; dd=dc[i].copy(); dd[ex]=np.inf; s_=dd.min()
            if not np.isfinite(s_): continue
            gl=np.where(first==j,d2,d1); p=(gl<=s_).mean()
        u[i]=-np.log(max(p,1.0/len(g_all)))
    return u,True
def detect(rgb,lwir,local=0.0,link=-2.0,ncand=300,tail=0.3,robust=False,context=True):
    LP=cue_logp(rgb,lwir,cues=('A','T','TA'),local=local,robust=robust)
    stats={'V':LP['A'],'Th':LP['T']+LP['TA']}
    c=candidates(stats,maxn=ncand)
    U=np.column_stack([unit_exp2(c[:,2],c[:,3+j],tail=tail) for j in range(len(stats))])
    lo,a,pi=mixture(U); ob=objects(c,lo,link)
    if context:
        uS,ok=context_u(c,lo,ob,rgb.shape[:2])
        if ok:
            U=np.column_stack([U,uS]); lo,a,pi=mixture(U); ob=objects(c,lo,link)
    return ob,dict(a=a,pi=pi,cand=c,U=U,lo=lo)

def band_evidence(Z,pts,radii=RADII,bands=BANDS):
    """for each band: at each point, the maximum of the field over the band's scales and a spatial window of
    half-width ~ r/3; also the radius attaining the band maximum at the point. returns ev (n,B), rad (n,B)"""
    y=pts[:,0].astype(int); x=pts[:,1].astype(int); ev=[]; rad=[]
    for (a,b) in bands:
        M=Z[a:b].max(0); A=Z[a:b].argmax(0); h=max(1,int(round(radii[(a+b)//2]/3)))
        ev.append(ndi.maximum_filter(M,2*h+1)[y,x]); rad.append(radii[a:b][A[y,x]])
    return np.column_stack(ev),np.column_stack(rad)
def rank_pot(v,k0=25,tail=0.3,kmax=150):
    """-ln p of each value under the null law of the sample itself: rank/n, exponential tail above rank k0"""
    n=len(v); s_=np.sort(v)[::-1]; rank=n-np.searchsorted(s_[::-1],v,side='left'); lnp=np.log(np.maximum(rank,1)/n)
    k1=int(min(kmax,max(k0+15,round(tail*n))))
    if n>k1+5:
        beta=max((s_[k0]-s_[k1])/np.log(k1/k0),1e-6); top=v>s_[k0]; lnp[top]=np.log(k0/n)-(v[top]-s_[k0])/beta
    return -lnp
def detect2(rgb,lwir,local=0.0,link=-2.0,ncand=300,tail=0.3,robust=False,context=True,sig=1.0):
    LP=cue_logp(rgb,lwir,cues=('A','T','TA'),local=local,robust=robust)
    stats={'V':LP['A'],'Th':LP['T']+LP['TA']}
    c=candidates(stats,maxn=ncand)[:,:3]; B=len(BANDS)
    U=[]; rbest=None
    for k,Z in stats.items():
        ev,rad=band_evidence(Z,c)
        ub=np.column_stack([rank_pot(ev[:,b],tail=tail) for b in range(B)])
        U.append(np.maximum(ub.max(1)-np.log(B),0))
        if k=='V': rV=rad[np.arange(len(c)),ub.argmax(1)]; uV=ub.max(1)
        else: rT=rad[np.arange(len(c)),ub.argmax(1)]; uT=ub.max(1)
    U=np.column_stack(U); c=np.column_stack([c[:,0],c[:,1],np.where(uV>=uT,rV,rT)])
    lo,a,pi=mixture(U); ob=objects(c,lo,link)
    if context:
        uS,ok=context_u(c,lo,ob,rgb.shape[:2])
        if ok: U=np.column_stack([U,uS]); lo,a,pi=mixture(U); ob=objects(c,lo,link)
    return ob,dict(a=a,pi=pi,cand=c,U=U,lo=lo)

class BandLaw:
    """null law of a statistic in each scale band, from the frame's own population of distinct peaks of that band
    (local maxima with exclusion: at most one per object): N(z) = expected number of background peaks >= z
    (rank in the bulk; exponential tail fitted on ranks k0..k1, k0=25 > 21 mines in the field)."""
    def __init__(self,Z,radii=RADII,bands=BANDS,k0=25,kmax=150,tail=0.3,maxn=400):
        self.bands=bands; self.radii=radii; self.pk=[]; self.law=[]; self.M=[]; self.A=[]
        for (a,b) in bands:
            M=Z[a:b].max(0); A=Z[a:b].argmax(0); self.M.append(M); self.A.append(A)
            p=peaks(Z[a:b],radii[a:b],maxn); self.pk.append(p)
            v=np.sort(M[p[:,0].astype(int),p[:,1].astype(int)])[::-1]; n=len(v); k1=int(min(kmax,max(k0+15,round(tail*n))))
            fit=(v[k0],max((v[k0]-v[k1])/np.log(k1/k0),1e-6),k0) if n>k1+5 else None
            self.law.append((v,fit))
    def u(self,pts):
        """-ln p for each point and band: p = N(z)/n, z = window maximum of the band field at the point"""
        y=pts[:,0].astype(int); x=pts[:,1].astype(int); U=[]; Rr=[]
        for j,(a,b) in enumerate(self.bands):
            h=max(1,int(round(self.radii[(a+b)//2]/3))); z=ndi.maximum_filter(self.M[j],2*h+1)[y,x]
            v,fit=self.law[j]; n=len(v); rank=n-np.searchsorted(v[::-1],z,side='left'); lnN=np.log(np.clip(rank,1,n))
            if fit is not None:
                top=z>fit[0]; lnN[top]=np.log(fit[2])-(z[top]-fit[0])/fit[1]
            U.append(np.log(n)-lnN); Rr.append(self.radii[a:b][self.A[j][y,x]])
        return np.maximum(np.column_stack(U),0),np.column_stack(Rr)
def detect3(rgb,lwir,local=0.0,link=-2.0,robust=False,context=True,cross=True,k0=25,kmax=150,tail=0.3,bandpi=True,vmode='A'):
    LP=cue_logp(rgb,lwir,cues=('A','T','TA')+(('CI',) if vmode!='A' else ()),local=local,robust=robust)
    stats={'V':LP['A'],'Th':LP['T']+LP['TA']}; B=len(BANDS)
    if vmode!='A': stats['CI']=LP['CI']
    laws={k:BandLaw(Z,k0=k0,kmax=kmax,tail=tail) for k,Z in stats.items()}
    c=np.concatenate([p for L in laws.values() for p in L.pk]); keep=[]
    # one candidate per position and scale band
    o=np.lexsort((c[:,1],c[:,0])); c=c[o]
    bandof=np.digitize(c[:,2],[RADII[a] for a,_ in BANDS])-1
    U=[]; best=[]
    for k in stats:
        ub,rad=laws[k].u(c)
        if cross: uk=np.maximum(ub.max(1)-np.log(B),0); rk=rad[np.arange(len(c)),ub.argmax(1)]
        else: uk=ub[np.arange(len(c)),bandof]; rk=c[:,2]
        U.append(uk); best.append(rk)
    U=np.column_stack(U); r=np.where(U[:,0]>=U[:,1],best[0],best[1]) if cross else c[:,2]
    if vmode=='A|CI': U=np.column_stack([np.maximum(np.maximum(U[:,0],U[:,2])-np.log(2),0),U[:,1]])
    c=np.column_stack([c[:,0],c[:,1],r])
    mix=(lambda U_: mixture_b(U_,bandof)) if bandpi else mixture
    if vmode=='A,CI3': mix=lambda U_: mixture3(U_,bandof,2)
    lo,a,pi=mix(U); ob=objects(c,lo,link)
    if context:
        uS,ok=context_u(c,lo,ob,rgb.shape[:2])
        if ok: U=np.column_stack([U,uS]); lo,a,pi=mix(U); ob=objects(c,lo,link)
    return ob,dict(a=a,pi=pi,cand=c,U=U,lo=lo)
