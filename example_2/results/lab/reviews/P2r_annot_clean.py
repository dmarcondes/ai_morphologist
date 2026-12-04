"""Reply to RESPONSE_2: my annotator measurements (P2_annot.py, P2_annot_law.py) redone without the eight layout sites that
referee S shows to have no object under them (morning:13,14,15,17,19,20,23; noon:19)."""
import pickle, numpy as np, sys
from scipy.optimize import minimize
from scipy.stats import rankdata
sys.path.insert(0,'work/r2/layout'); import layout_tools as lt
F=pickle.load(open('work/r2/runs/final_r2/full.pkl','rb')); Lb=pickle.load(open('work/r2/runs/final_r2/labels.pkl','rb'))
ghost={113,114,115,117,119,120,123,219}; ses=lambda f: 0 if int(f[1:])<=75 else 1 if int(f[1:])<=158 else 2
G={}
for f,O in F.items():
    g=np.zeros(len(O['y']),bool); k=np.nonzero(Lb[f]==1)[0]
    if len(k):
        cl=lt.classify_points(f,np.column_stack([O['y'][k],O['x'][k]])); g[k]=[s in ghost for s in cl['site']]
    G[f]=g
auc=lambda a,b: (rankdata(np.r_[a,b])[:len(a)].sum()-len(a)*(len(a)+1)/2)/(len(a)*len(b))
for cond,nm in ((lambda O:O['L']>=0,'answered'),(lambda O:O['L']>=-3,'L >= -3')):
    for s,n in enumerate(('morning','noon','afternoon')):
        b=np.concatenate([O['U'][(Lb[f]==2)&cond(O),0] for f,O in F.items() if ses(f)==s]); u=np.concatenate([O['U'][(Lb[f]==1)&cond(O),0] for f,O in F.items() if ses(f)==s]); uc=np.concatenate([O['U'][(Lb[f]==1)&cond(O)&~G[f],0] for f,O in F.items() if ses(f)==s])
        print(f'{nm:9s} {n:9s} unboxed {len(u)} (clean {len(uc)}): AUC boxed vs unboxed by v_V  all {auc(b,u):.2f}  without ghost sites {auc(b,uc):.2f}')
feats=lambda O: np.column_stack([np.ones(len(O['y'])),np.minimum(O['U'][:,0],20.),np.log(O['r'])])
for clean in (False,True):
    out=[]
    for h in range(3):
        def XY(test):
            X=[];y=[]
            for f,O in F.items():
                if (ses(f)==h)!=test: continue
                l=Lb[f]; k=((l==2)|(l==1))&(O['L']>=-3)
                if clean: k&=~G[f]
                X.append(feats(O)[k]); y.append((l[k]==2).astype(float))
            return np.vstack(X),np.concatenate(y)
        X,y=XY(False); w=minimize(lambda w: np.mean(np.logaddexp(0,-(2*y-1)*(X@w)))+1e-4*w@w,np.zeros(3)).x; Xh,yh=XY(True); p=1/(1+np.exp(-(Xh@w))); p0=y.mean()
        out.append(f'{-np.mean(yh*np.log(p)+(1-yh)*np.log(1-p)):.3f} vs const {-np.mean(yh*np.log(p0)+(1-yh)*np.log(1-p0)):.3f} (n={len(yh)}, boxed share {yh.mean():.2f})')
    print('law P(box | mine, v_V, ln r), held-out log-loss, morning/noon/afternoon,', 'WITHOUT ghost sites:' if clean else 'all sites:', ' ; '.join(out))
