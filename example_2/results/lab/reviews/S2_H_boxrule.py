"""Reviewer S round 2: what an annotator law is worth in the answer rule (diagnosis on dev, leave one session out).
P(box | mine, r) is estimated from the operator's own objects that lie on a real mine (in a box, or on a layout
site without a box, ghost sites excluded), as a logistic law in log r, on two sessions; on the third the answer
rule becomes sigmoid(L) * P(box | mine, r) >= 1/2, L the operator's final log-odds. Input: lab's full.pkl."""
import pickle, numpy as np, sys
from scipy.optimize import minimize
D='/lab'
sys.path.insert(0,D+'/work/r2/layout'); import layout_tools as lt
GHOST={'morning:13','morning:14','morning:15','morning:17','morning:19','morning:20','morning:23','noon:19'}
full=pickle.load(open(D+'/work/r2/runs/final_r2/full.pkl','rb'))
def sess(f): i=int(f[1:]); return 0 if i<=75 else (1 if i<=158 else 2)
def bdist(pts,boxes):
    y=pts[:,0:1]; x=pts[:,1:2]
    dy=np.maximum(np.maximum(boxes[None,:,0]-y,y-boxes[None,:,2]),0); dx=np.maximum(np.maximum(boxes[None,:,1]-x,x-boxes[None,:,3]),0)
    return np.hypot(dy,dx)
def errors(pts,sc,boxes,ap):
    n=len(pts); m=len(boxes); tp=-np.ones(n,int); pt=-np.ones(m,int)
    if m and n:
        Dm=bdist(pts,boxes)
        for i in np.argsort(-sc,kind='stable'):
            c=np.where((Dm[i]<=2)&(pt<0))[0]
            if len(c): j=c[np.argmin(Dm[i,c])]; tp[i]=j; pt[j]=i
    return int(((pt<0)&ap).sum()), int(((pt<0)&~ap).sum()), int((tp<0).sum())
F={}
for fid,v in full.items():
    t=np.load(f'{D}/data/{fid}/frame_target.npz',allow_pickle=True); boxes=t['boxes'].astype(float)
    ap=np.array([str(c).startswith('ap') for c in t['classes']],bool)
    k=v['L']>=-4; pts=np.c_[v['y'][k],v['x'][k]]; L=v['L'][k]; r=v['r'][k]
    inbox=np.zeros(len(pts),bool); unb=np.zeros(len(pts),bool)
    if len(boxes) and len(pts): inbox=(bdist(pts,boxes)<=2).any(1)
    if lt.registered(fid) and len(pts):
        c=lt.classify_points(fid,pts)
        unb=np.array([(s>=0) and (not b) and (lt.site_label(int(s)) not in GHOST) for s,b in zip(c['site'],c['boxed'])])&~inbox
    F[fid]=dict(pts=pts,L=L,r=r,inbox=inbox,unb=unb,boxes=boxes,ap=ap,s=sess(fid))
def fit(X,y,w=None):
    f=lambda b: np.sum(np.logaddexp(0,X@b)-y*(X@b))+1e-3*b@b
    return minimize(f,np.zeros(X.shape[1])).x
tot0=np.zeros(3,int); tot1=np.zeros(3,int)
for held in range(3):
    lr=[];yy=[]
    for fid,d in F.items():
        if d['s']==held: continue
        m=(d['inbox']|d['unb'])&(d['L']>=-2)
        lr+=list(np.log(d['r'][m])); yy+=list(d['inbox'][m].astype(float))
    X=np.c_[np.ones(len(lr)),lr]; b=fit(X,np.array(yy))
    e0=np.zeros(3,int); e1=np.zeros(3,int)
    for fid,d in F.items():
        if d['s']!=held: continue
        a=d['L']>=0; e0+=errors(d['pts'][a],d['L'][a],d['boxes'],d['ap'])
        pb=1/(1+np.exp(-(b[0]+b[1]*np.log(d['r'])))); pm=1/(1+np.exp(-d['L'])); s=pm*pb
        a=s>=0.5; e1+=errors(d['pts'][a],s[a],d['boxes'],d['ap'])
    pr=lambda r: 1/(1+np.exp(-(b[0]+b[1]*np.log(r))))
    print(['morning','noon','afternoon'][held],'law fitted on the other two: P(box|mine,r) at r=2,3,4,6,10: '+' '.join('%.2f'%pr(x) for x in (2,3,4,6,10)),'| n',len(yy),
          '| delivered',tuple(e0),'sum',e0.sum(),'| with the law',tuple(e1),'sum',e1.sum())
    tot0+=e0; tot1+=e1
print('all: delivered',tuple(tot0),tot0.sum(),'| with the law (held-out)',tuple(tot1),tot1.sum())
