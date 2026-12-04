"""Prototype: meaningful compact extremal regions (component-based)."""
import numpy as np
from scipy import ndimage as ndi
from scipy.stats import binom
DIRS=np.array([[1,0,0],[0,1,0],[0,0,1],[1,1,1],[1,1,-1],[1,-1,1],[-1,1,1]],float); DIRS/=np.linalg.norm(DIRS,axis=1)[:,None]
S8=np.ones((3,3),bool)
def region_stats(mask, w, amin, amax, q=0.25):
    lab,n=ndi.label(mask,structure=S8)
    if n==0: return None
    H,W=mask.shape
    area=np.bincount(lab.ravel(),minlength=n+1)
    ok=(area>=amin)&(area<=amax); ok[0]=False
    # border-touching
    bt=np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]])); ok[bt]=False
    if not ok.any(): return None
    er=ndi.binary_erosion(mask,structure=np.array([[0,1,0],[1,1,1],[0,1,0]],bool),border_value=1)
    bd=mask&~er
    yy,xx=np.nonzero(mask); l=lab[yy,xx]; sel=ok[l]; yy=yy[sel]; xx=xx[sel]; l=l[sel]
    sy=np.bincount(l,yy,n+1); sx=np.bincount(l,xx,n+1); syy=np.bincount(l,yy*yy,n+1); sxx=np.bincount(l,xx*xx,n+1); sxy=np.bincount(l,yy*xx,n+1)
    by,bx=np.nonzero(bd); bl=lab[by,bx]; s=ok[bl]; by=by[s]; bx=bx[s]; bl=bl[s]; bw=w[by,bx]
    nb=np.bincount(bl,minlength=n+1)
    o=np.lexsort((bw,bl)); bl_s=bl[o]; bw_s=bw[o]
    start=np.concatenate([[0],np.cumsum(nb)])[:-1]
    idx=np.nonzero(ok)[0]
    a=area[idx].astype(float); cy=sy[idx]/a; cx=sx[idx]/a
    vyy=syy[idx]/a-cy**2+1/12; vxx=sxx[idx]/a-cx**2+1/12; vxy=sxy[idx]/a-cy*cx
    det=np.maximum(vyy*vxx-vxy**2,1e-9); tr=vyy+vxx; l1=tr/2+np.sqrt(np.maximum(tr**2/4-det,0)); l2=np.maximum(tr/2-np.sqrt(np.maximum(tr**2/4-det,0)),1e-9)
    fill=a/(4*np.pi*np.sqrt(det)); elong=np.sqrt(l1/l2)
    # outer-boundary contrast quantile: q-quantile of w along boundary pixels
    # start index within sorted boundary list for each ok label: positions via cumulative counts of nb over labels
    cs=np.concatenate([[0],np.cumsum(nb)]); qi=(cs[idx]+np.floor(q*nb[idx]).astype(int)).clip(0,len(bw_s)-1)
    Q=bw_s[qi]
    return dict(a=a,cy=cy,cx=cx,fill=fill,elong=elong,nb=nb[idx].astype(float),Q=Q)
def extract(chans, w, amin=12, amax=4000, levels=32, q=0.25):
    out=[]
    for ci,u in enumerate(chans):
        qs=np.quantile(u.ravel()[::7],np.linspace(0.02,0.98,levels))
        for pol in (1,-1):
            for lv in qs:
                st=region_stats((u>=lv) if pol>0 else (u<=lv), w, amin, amax, q)
                if st is None: continue
                n=len(st['a'])
                out.append(np.column_stack([st['cy'],st['cx'],st['a'],st['fill'],st['elong'],st['nb'],st['Q'],np.full(n,ci),np.full(n,pol),np.full(n,lv)]))
    return np.concatenate(out) if out else np.zeros((0,10))
def score(R, q=0.25, ell=2.0, fill_min=0.8, elong_max=2.2):
    """log10 of P[ Binomial(n, e^-Q) >= (1-q) n ],  n = boundary length / ell"""
    n=np.maximum(np.round(R[:,5]/ell),1); k=np.ceil((1-q)*n)
    ls=binom.logsf(k-1,n,np.exp(-R[:,6]))/np.log(10)
    ok=(R[:,3]>=fill_min)&(R[:,4]<=elong_max)
    return np.where(ok,-ls,-np.inf)
def nms(R,s,maxn=300):
    o=np.argsort(-s); keep=[]
    req=np.sqrt(R[:,2]/np.pi)
    for i in o:
        if not np.isfinite(s[i]): break
        if all((R[i,0]-R[j,0])**2+(R[i,1]-R[j,1])**2>=max(req[i],req[j])**2 for j in keep): keep.append(i)
        if len(keep)>=maxn: break
    return np.array(keep,int)
