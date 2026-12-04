"""alignment-cue variants experiment"""
import numpy as np
from scipy import ndimage as ndi
from feat import Conv, rmad, RADII
from feat2 import whiten
def tensor2(chans, sigma, wmode='rank'):
    Jxx=Jyy=Jxy=0
    for c in chans:
        gy=ndi.gaussian_filter(c,sigma,order=(1,0)); gx=ndi.gaussian_filter(c,sigma,order=(0,1))
        Jxx=Jxx+gx*gx; Jyy=Jyy+gy*gy; Jxy=Jxy+gx*gy
    tr=Jxx+Jyy; nrm=np.sqrt((Jxx-Jyy)**2+4*Jxy**2)+1e-12
    w=(np.argsort(np.argsort(tr.ravel())).reshape(tr.shape)/tr.size).astype(np.float32)
    if wmode=='log': w=np.minimum(-np.log(1-w+1e-6),5.0)
    if wmode=='sq': w=w**3
    return ((Jxx-Jyy)/nrm*w).astype(np.float32), (2*Jxy/nrm*w).astype(np.float32)
def ring(cv,F1,F2,r,bw=0.75,sector=None,ns=4,rot=0.0):
    def m(y,x,rr):
        k=(np.abs(rr-r)<=bw)
        if sector is not None:
            a=(np.arctan2(y,x)-rot)%(2*np.pi); k=k&(np.floor(a/(2*np.pi/ns)).astype(int)==sector)
        return k
    def k1(y,x,rr): return np.where(m(y,x,rr),(x*x-y*y)/np.maximum(rr*rr,1e-9),0.0)
    def k2(y,x,rr): return np.where(m(y,x,rr),(2*x*y)/np.maximum(rr*rr,1e-9),0.0)
    key=('n',r,bw,sector,ns,rot)
    if key not in cv.kc: cv.kc[key]=float(m(cv.yy,cv.xx,cv.rr).sum())
    return (cv.apply_raw(F1,('rc',)+key,k1)+cv.apply_raw(F2,('rs',)+key,k2))/max(cv.kc[key],1)
def fields(rgb, lwir=None, radii=RADII):
    H,W=rgb.shape[:2]; cv=Conv((H,W),int(2*radii.max())+4); Y=whiten(rgb); ch=[Y[...,c] for c in range(3)]
    def std(a): m,s=rmad(a); return (a-m)/s
    T={'A':tensor2(ch,1.0),'Alog':tensor2(ch,1.0,'log'),'Asq':tensor2(ch,1.0,'sq'),'As15':tensor2(ch,1.5)}
    FT={k:(cv.fft(v[0]),cv.fft(v[1])) for k,v in T.items()}
    out={k:[] for k in ['A','Alog','Asq','As15','Aq4min','Aq4m2','Aq6m2','Abw']}
    for r in radii:
        for k in ['A','Alog','Asq','As15']: out[k].append(std(ring(cv,FT[k][0],FT[k][1],r)))
        out['Abw'].append(std(ring(cv,FT['A'][0],FT['A'][1],r,bw=max(0.75,0.1*r))))
        q=np.stack([ring(cv,FT['A'][0],FT['A'][1],r,sector=s,ns=4,rot=np.pi/4) for s in range(4)]); q.sort(0)
        out['Aq4min'].append(std(q[0])); out['Aq4m2'].append(std(q[:2].mean(0)))
        q=np.stack([ring(cv,FT['A'][0],FT['A'][1],r,sector=s,ns=6) for s in range(6)]); q.sort(0)
        out['Aq6m2'].append(std(q[:3].mean(0)))
    return {k:np.stack(v).astype(np.float32) for k,v in out.items()}
