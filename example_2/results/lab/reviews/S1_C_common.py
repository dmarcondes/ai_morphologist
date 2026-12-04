import numpy as np, csv, os
ROOT='/lab'
IDS=['f%04d'%i for i in range(1,218)]
H,W=512,640
def session(fid):
    i=int(fid[1:]); return 'morning' if i<=75 else ('noon' if i<=158 else 'afternoon')
def load(fid):
    t=np.load(f'{ROOT}/data/{fid}/frame_target.npz')
    o=np.load(f'{ROOT}/organiser_runs/round_1/outputs/{fid}.npz')
    m=o['mines'].reshape(-1,3).astype(float)
    return t['boxes'].astype(float), np.array(t['classes']), m, float(o['threshold'])
def box_dist(pts,boxes):
    """distance from points (n,2 y,x) to boxes (m,4 inclusive); 0 inside"""
    if len(pts)==0 or len(boxes)==0: return np.zeros((len(pts),len(boxes)))
    y=pts[:,0:1]; x=pts[:,1:2]
    dy=np.maximum(np.maximum(boxes[None,:,0]-y, y-boxes[None,:,2]),0)
    dx=np.maximum(np.maximum(boxes[None,:,1]-x, x-boxes[None,:,3]),0)
    return np.hypot(dy,dx)
def match(pts,scores,boxes,tol=2.0):
    """greedy by descending score; each point takes the nearest unmatched box within tol.
    returns tgt_of_pt (-1 none), pt_of_tgt (-1 none)"""
    D=box_dist(pts,boxes); n,m=D.shape
    tp=-np.ones(n,int); pt=-np.ones(m,int)
    for i in np.argsort(-scores,kind='stable'):
        if m==0: break
        c=np.where((D[i]<=tol)&(pt<0))[0]
        if len(c):
            j=c[np.argmin(D[i,c])]; tp[i]=j; pt[j]=i
    return tp,pt
def errors(pts,scores,boxes,classes):
    tp,pt=match(pts,scores,boxes)
    ap=np.array([c.startswith('ap') for c in classes],bool)
    return int(((pt<0)&ap).sum()), int(((pt<0)&~ap).sum()), int((tp<0).sum())
def gm(b): return np.sqrt((b[:,2]-b[:,0]+1)*(b[:,3]-b[:,1]+1))
def interior(b): return (b[:,0]>0)&(b[:,1]>0)&(b[:,2]<H-1)&(b[:,3]<W-1)
def frame_scale(boxes,classes):
    """median gm of interior AT boxes; fallback: interior AP median*2.5? -> returns (s, source)"""
    at=np.array([c.startswith('at') for c in classes],bool)
    inn=interior(boxes) if len(boxes) else np.zeros(0,bool)
    if (at&inn).any(): return float(np.median(gm(boxes[at&inn]))),'AT_interior'
    if at.any(): return float(np.median(gm(boxes[at]))),'AT_border'
    return np.nan,'none'
