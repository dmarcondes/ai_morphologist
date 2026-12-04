"""Annotator law in the operator's own evidence: P(box | mine, v_V, r), fitted on two sessions, applied to the third.
Decision: answer iff P(mine) * P(seen | mine) >= 1/2.  Diagnostic only (uses layouts via the lab's labels)."""
import pickle, numpy as np, sys
from scipy.optimize import minimize
sys.path.insert(0,'reviews'); from P2_panel import match
F=pickle.load(open('work/r2/runs/final_r2/full.pkl','rb')); Lb=pickle.load(open('work/r2/runs/final_r2/labels.pkl','rb'))
ses=lambda f: 0 if int(f[1:])<=75 else 1 if int(f[1:])<=158 else 2
def feats(O,which):
    c=[np.ones(len(O['y']))]
    if 'v' in which: c.append(np.minimum(O['U'][:,0],20.))
    if 'r' in which: c.append(np.log(O['r']))
    if 't' in which: c.append(np.minimum(O['U'][:,1],20.))
    return np.column_stack(c)
def fit(X,y):
    f=lambda w: np.mean(np.logaddexp(0,-(2*y-1)*(X@w)))+1e-4*w@w
    return minimize(f,np.zeros(X.shape[1])).x
def count(score):
    tot=np.zeros((3,5),int)
    for f,O in F.items():
        t=np.load(f'data/{f}/frame_target.npz',allow_pickle=True); b=t['boxes']; cls=[str(c) for c in t['classes']]
        s=score[f]; k=s>=0; pts=np.column_stack([O['y'][k],O['x'][k],s[k]]); lab=Lb[f][k]
        tf,pu=match(b,pts)
        for j in range(len(b)):
            if tf[j]<0: tot[ses(f),0 if cls[j].startswith('ap') else 1]+=1
        fa=pu<0; tot[ses(f),2]+=fa.sum(); tot[ses(f),3]+=(fa&(lab==1)).sum(); tot[ses(f),4]+=(fa&(lab==0)).sum()
    return tot
base=count({f:O['L'] for f,O in F.items()}); print('lab L>=0      ',base.sum(0),'by session',base[:,:3].tolist())
for thr in (0.5,1.0): 
    c=count({f:O['L']-thr for f,O in F.items()}); print(f'lab L>={thr}   ',c.sum(0))
for which in ('v','vr','vrt'):
    sc={}; ll=[]
    for held in range(3):
        X=[];y=[]
        for f,O in F.items():
            if ses(f)==held: continue
            l=Lb[f]; k=((l==2)|(l==1))&(O['L']>=-3); X.append(feats(O,which)[k]); y.append((l[k]==2).astype(float))
        X=np.vstack(X); y=np.concatenate(y); w=fit(X,y)
        # held-out log-loss vs constant
        Xh=[];yh=[]
        for f,O in F.items():
            if ses(f)!=held: continue
            l=Lb[f]; k=((l==2)|(l==1))&(O['L']>=-3); Xh.append(feats(O,which)[k]); yh.append((l[k]==2).astype(float))
            p=1/(1+np.exp(-(feats(O,which)@w))); pm=1/(1+np.exp(-O['L'])); pb=np.clip(pm*p,1e-9,1-1e-9); sc[f]=np.log(pb/(1-pb))
        Xh=np.vstack(Xh); yh=np.concatenate(yh); ph=1/(1+np.exp(-(Xh@w))); p0=y.mean()
        ll.append((round(-np.mean(yh*np.log(ph)+(1-yh)*np.log(1-ph)),3), round(-np.mean(yh*np.log(p0)+(1-yh)*np.log(1-p0)),3), np.round(w,2).tolist()))
    c=count(sc); print(f'P(mine)P(seen|{which}) >= 1/2',c.sum(0),'by session',c[:,:3].tolist(),'| held-out logloss model/const, w:',ll)
print('columns: AP missed, AT missed, answers on no box, of which on unboxed mine, on no mine')
