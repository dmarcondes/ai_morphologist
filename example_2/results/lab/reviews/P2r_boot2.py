"""Reply to RESPONSE_2: the same paired block bootstrap for the directions I reported as refused (so that 'does not lower the
count' is replaced by a difference with its standard deviation). Thresholds re-chosen in each draw on both sides."""
import pickle, numpy as np, sys
from scipy.optimize import minimize
sys.path.insert(0,'reviews'); from P2_panel import match
fids=[f'f{i:04d}' for i in range(1,218)]; ses=np.array([0 if i<=75 else 1 if i<=158 else 2 for i in range(1,218)]); s_of=lambda f: 0 if int(f[1:])<=75 else 1 if int(f[1:])<=158 else 2
TG={f:np.load(f'data/{f}/frame_target.npz',allow_pickle=True) for f in fids}
F=pickle.load(open('work/r2/runs/final_r2/full.pkl','rb')); Lb=pickle.load(open('work/r2/runs/final_r2/labels.pkl','rb'))
TS=np.round(np.arange(-1.0,4.01,0.25),2)
def table(get):
    A=np.zeros((217,len(TS),3),int)
    for i,f in enumerate(fids):
        o=get(f); b=TG[f]['boxes']; c=[str(z) for z in TG[f]['classes']]
        for j,t in enumerate(TS):
            k=o[:,2]>=t; tf,pu=match(b,o[k])
            A[i,j,0]=sum(1 for q in range(len(b)) if tf[q]<0 and c[q].startswith('ap')); A[i,j,1]=sum(1 for q in range(len(b)) if tf[q]<0 and c[q].startswith('at')); A[i,j,2]=(pu<0).sum()
    return A
obj=lambda f,s: np.column_stack([F[f]['y'],F[f]['x'],s])
W=pickle.load(open('/tmp/p2/body/whatif.pkl','rb'))['RES4']; off=np.cumsum([0]+[len(F[f]['y']) for f in fids]); sl={f:slice(off[i],off[i+1]) for i,f in enumerate(fids)}
G=pickle.load(open('/tmp/p2/pattern/part2.pkl','rb'))
def hull_scores(delta=0.5,mine=(2,)):
    sc={}
    for h in range(3):
        num=den=0
        for f in fids:
            if s_of(f)==h or G.get(f) is None or G[f].get('hull') is None: continue
            na=(F[f]['L_sensor']<0)&(F[f]['L_sensor']>=-6)&np.isin(Lb[f],mine); num+=(G[f]['hull'][na]<=delta).sum(); den+=na.sum()
        p=num/den
        for f in fids:
            if s_of(f)!=h: continue
            O=F[f]
            if G.get(f) is None or G[f].get('hull') is None: sc[f]=O['L']; continue
            ins=G[f]['hull']<=delta; fi=np.clip(ins.mean(),0.01,0.99); e=np.where(ins,np.log(p/fi),np.log((1-p)/(1-fi))); sc[f]=O['L']+np.where(O['L_sensor']<0,e,0.0)
    return sc
def annot_scores():
    feats=lambda O: np.column_stack([np.ones(len(O['y'])),np.minimum(O['U'][:,0],20.),np.log(O['r'])]); sc={}
    for h in range(3):
        X=[];y=[]
        for f in fids:
            if s_of(f)==h: continue
            l=Lb[f]; k=((l==2)|(l==1))&(F[f]['L']>=-3); X.append(feats(F[f])[k]); y.append((l[k]==2).astype(float))
        X=np.vstack(X); y=np.concatenate(y); w=minimize(lambda w: np.mean(np.logaddexp(0,-(2*y-1)*(X@w)))+1e-4*w@w,np.zeros(3)).x
        for f in fids:
            if s_of(f)!=h: continue
            p=1/(1+np.exp(-(feats(F[f])@w))); pm=1/(1+np.exp(-F[f]['L'])); pb=np.clip(pm*p,1e-9,1-1e-9); sc[f]=np.log(pb/(1-pb))
    return sc
hs=hull_scores(); an=annot_scores()
tabs={'lab':table(lambda f: obj(f,F[f]['L'])),
 'body cue c5y (weights for boxed or unboxed)':table(lambda f: obj(f,W[('A (mine = label 2 or 1)','global best1 c5y')][sl[f]])),
 'body cue c5y (weights for boxed only)':table(lambda f: obj(f,W[('B (mine = label 2)','global best1 c5y')][sl[f]])),
 'hull of the anchors (0.5 d0, boxed only)':table(lambda f: obj(f,hs[f])),
 'annotator factor (v_V, ln r)':table(lambda f: obj(f,an[f])),
 'two-illuminant alternative, ungated (orders sum)':table(lambda f: np.load(f'/tmp/p2/alt/{f}_s.npz')['out']),
 'two-illuminant alternative, ungated (orders cov)':table(lambda f: np.load(f'/tmp/p2/alt/{f}_c.npz')['out'])}
rng=np.random.default_rng(1); blocks=[]
for s in range(3):
    idx=np.nonzero(ses==s)[0]; blocks.append([idx[i:i+10] for i in range(0,len(idx),10)])
draws=[np.concatenate([np.concatenate([b[j] for j in rng.integers(0,len(b),len(b))]) for b in blocks]) for _ in range(2000)]
ti=lambda t: int(np.argmin(np.abs(TS-t))); B=tabs['lab']
for name,A in list(tabs.items())[1:]:
    a=A.sum(0); b=B.sum(0); db=[];dm=[]
    for dr in draws:
        a_=A[dr].sum(0); b_=B[dr].sum(0); db.append(a_.sum(1).min()-b_.sum(1).min())
        fa=a_[:,2][::-1]; ms=a_[:,:2].sum(1)[::-1]; dm.append(np.interp(b_[ti(0.5),2],fa,ms)-b_[ti(0.5),:2].sum())
    db=np.array(db,float); dm=np.array(dm,float)
    print(f'{name:50s} at t=0 {a[ti(0)].tolist()}; best total {a.sum(1).min()} vs {b.sum(1).min()} | best totals, re-chosen per draw: {db.mean():+.1f} sd {db.std():.1f} | misses at the lab\'s answers on no box (lab at +0.5): {dm.mean():+.1f} sd {dm.std():.1f}')
