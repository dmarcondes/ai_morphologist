"""candidate table builder (experimental platform): per frame, candidates with per-cue evidence"""
import numpy as np, sys
from scipy import ndimage as ndi
import v1core, regions
core=v1core.load('operators/v4/core.py','v4core'); R=core.RADII
CUES=['A','C','E','M','T','TA']
def build(rgb,lw,with_regions=True):
    F=core.cue_fields2(rgb,lw); LP=core.cue_logp(F); X=sum(LP.values())
    cand=[]
    for k in CUES+['X']:
        Z=X if k=='X' else LP[k]
        for (a,b) in core.BANDS:
            p=core.peaks(Z[a:b],R[a:b],maxn=120); cand.append(p[:,[0,1,3]])
    c=np.concatenate(cand)
    # dedupe: same position (within r/2) and similar radius (ratio<1.6) -> keep first
    keep=[]
    for i in range(len(c)):
        if keep:
            K=c[keep]; d2=(c[i,0]-K[:,0])**2+(c[i,1]-K[:,1])**2
            if ((d2<(0.5*np.minimum(c[i,2],K[:,2]))**2)&(np.maximum(c[i,2],K[:,2])/np.minimum(c[i,2],K[:,2])<1.6)).any(): continue
        keep.append(i)
    c=c[keep]; ev=np.zeros((len(c),len(CUES)+1),np.float32)
    for i,(y,x,r) in enumerate(c):
        si=int(np.argmin(np.abs(R-r))); h=max(1,int(round(r/3))); y=int(y); x=int(x)
        sl=(slice(max(0,si-1),si+2),slice(max(0,y-h),y+h+1),slice(max(0,x-h),x+h+1))
        for j,k in enumerate(CUES): ev[i,j]=LP[k][sl].max()
    if with_regions:
        Y=core.whiten(rgb); tr=0
        for ch in range(3):
            gy=ndi.gaussian_filter(Y[...,ch],1.0,order=(1,0)); gx=ndi.gaussian_filter(Y[...,ch],1.0,order=(0,1)); tr=tr+gx*gx+gy*gy
        w=-np.log(1-core.rank01(tr)+1e-6); Ys=ndi.gaussian_filter(Y,(0.7,0.7,0))
        Rg=regions.extract([Ys@d for d in regions.DIRS],w,levels=24); s=regions.score(Rg); ok=np.isfinite(s); Rg=Rg[ok]; s=s[ok]
        req=np.sqrt(Rg[:,2]/np.pi)
        for i,(y,x,r) in enumerate(c):
            m=((Rg[:,0]-y)**2+(Rg[:,1]-x)**2<(0.5*r)**2)&(req>0.5*r)&(req<1.5*r)
            ev[i,-1]=s[m].max() if m.any() else 0.0
    return np.column_stack([c,ev])    # y,x,r, A,C,E,M,T,TA, Rg
