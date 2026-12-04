"""Experiment: variants of the circle-alignment cue, judged by same-scale / admissible-scale separability (subset of frames)."""
import os
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS']: os.environ[k]='1'
import sys, glob, json, pickle, numpy as np
from multiprocessing import Pool
from scipy import ndimage as ndi
sys.path.insert(0,'work/lib'); import feat
R=feat.RADII
def align(cv, gy, gx, r, K=8, signed=False, w=None, band=lambda r:0.75, rin=None):
    th=np.arctan2(gy,gx); per=2*np.pi if signed else np.pi; nb=K*(2 if signed else 1)
    ob=np.floor(((th%per)/per*nb)+0.5).astype(int)%nb
    out=0; bw=band(r)
    for k in range(nb):
        a=k*per/nb
        B=(ob==k).astype(np.float32)
        if w is not None: B=B*w
        def arc(y,x,rr,a=a):
            ang=np.arctan2(y,x)%per
            d=np.abs(((ang-a+per/2)%per)-per/2)
            if rin is None: rad=(np.abs(rr-r)<=bw)
            else: rad=(rr>=rin*r)&(rr<=r+bw)
            return rad&(d<=per/(2*nb))
        key=('arc',r,k,K,signed,bw,rin)
        if ('n',)+key not in cv.kc: cv.kc[('n',)+key]=arc(cv.yy,cv.xx,cv.rr).sum()
        out=out+cv.apply(cv.fft(B),key,arc)*cv.kc[('n',)+key]
    if signed:
        return out  # correlation with outward-pointing template; inward = use negated gradient
    return out
def variants(rgb):
    H,W=rgb.shape[:2]; cv=feat.Conv((H,W),int(2*R.max())+4)
    L=feat.lum(rgb); gy,gx=feat.grad(L,1.0); gm=np.hypot(gy,gx)
    rk=(np.argsort(np.argsort(gm.ravel())).reshape(gm.shape)/gm.size).astype(np.float32)
    # colour gradient: whitened channels, pick channel of max magnitude
    X=rgb.reshape(-1,3).astype(np.float64); mu=X[::9].mean(0); C=np.cov(X[::9].T); ev,U=np.linalg.eigh(C)
    Y=((rgb.astype(np.float64)-mu)@(U/np.sqrt(ev))).astype(np.float32)
    G=[feat.grad(Y[...,c],1.0) for c in range(3)]
    # Di Zenzo: dominant orientation of structure tensor summed over channels (no smoothing)
    Jxx=sum(g[1]**2 for g in G); Jyy=sum(g[0]**2 for g in G); Jxy=sum(g[0]*g[1] for g in G)
    thc=0.5*np.arctan2(2*Jxy,Jxx-Jyy); cgy,cgx=np.sin(thc),np.cos(thc); cm=np.sqrt(Jxx+Jyy)
    crk=(np.argsort(np.argsort(cm.ravel())).reshape(cm.shape)/cm.size).astype(np.float32)
    out={k:[] for k in ['A0','A1','A2','A2w','A3','A4','A5w','A4w']}
    def std(a): m,s=feat.rmad(a); return (a-m)/s
    for r in R:
        out['A0'].append(std(align(cv,gy,gx,r)))
        out['A1'].append(std(align(cv,gy,gx,r,w=rk)))
        out['A2'].append(std(align(cv,cgy,cgx,r)))
        out['A2w'].append(std(align(cv,cgy,cgx,r,w=crk)))
        o=align(cv,gy,gx,r,signed=True,w=rk); i=align(cv,-gy,-gx,r,signed=True,w=rk)
        out['A3'].append(std(np.maximum(o,i)))
        out['A4'].append(std(align(cv,gy,gx,r,band=lambda r:max(0.75,0.12*r))))
        out['A4w'].append(std(align(cv,cgy,cgx,r,w=crk,band=lambda r:max(0.75,0.12*r))))
        out['A5w'].append(std(align(cv,cgy,cgx,r,w=crk,rin=0.5)))
    return {k:np.stack(v).astype(np.float32) for k,v in out.items()}
def work(fid):
    rgb=np.load('data/%s/rgb.npy'%fid); F=variants(rgb)
    return fid,{k:feat.candidates(F[k]).astype(np.float32) for k in F}
if __name__=='__main__':
    fids=sorted(os.path.basename(p) for p in glob.glob('data/f*'))[::3]
    with Pool(9) as p: res=p.map(work,fids,chunksize=1)
    pickle.dump(dict(res),open('work/align_exp.pkl','wb')); print('done')
