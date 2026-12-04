"""Concentric structure: does an object have visible ring evidence at the SAME centre in ANOTHER band of radii?
For each object of the lab's final operator (founder candidate f): partners = visible-peak candidates of another band whose
centre is within max(1.5, 0.3*min(r_f, r_j)) px. e2 = largest visible evidence of a partner (0 if none); e2out / e2in = same for
partners of a larger / smaller band. Step 1 (argv 'run'): run model.detect(return_all) on all frames (6 processes) -> /tmp/p2/conc/<fid>.npz
Step 2 (argv 'an'): AUC and held-out-session value among near-threshold objects; what-if count."""
import sys, os, numpy as np, pickle
sys.path.insert(0,'reviews')
OUT='/tmp/p2/conc'; os.makedirs(OUT,exist_ok=True)
def one(fid):
    import P2_thermal_common as C
    m=C.model(); rgb,lw,boxes,cls,meta=C.load(fid)
    out,D=m.detect(rgb,lw,return_all=True); T=D['T']; U=D['U']; fo=D['founder']; ob=D['ob']
    y,x,r,st,bd=T[:,0],T[:,1],T[:,2],T[:,3].astype(int),T[:,4].astype(int)
    vis=np.nonzero(st==0)[0]; E=np.zeros((len(fo),4))
    for k,f in enumerate(fo):
        j=vis[(bd[vis]!=bd[f])]; d=np.hypot(y[j]-y[f],x[j]-x[f]); ok=d<=np.maximum(1.5,0.3*np.minimum(r[f],r[j])); j=j[ok]
        if len(j):
            E[k,0]=U[j,0].max(); big=j[bd[j]>bd[f]]; sm=j[bd[j]<bd[f]]
            E[k,1]=U[big,0].max() if len(big) else 0; E[k,2]=U[sm,0].max() if len(sm) else 0
            E[k,3]=len(np.unique(bd[j][U[j,0]>=3]))
    np.savez(f'{OUT}/{fid}.npz',y=out[:,0],x=out[:,1],L=out[:,2],Ls=D['L_sensor'],E=E,U=U[fo],r=r[fo],band=bd[fo],stat=st[fo])
    return fid
if sys.argv[1]=='one':
    for f in sys.argv[2:]: one(f)
elif sys.argv[1]=='run':
    from multiprocessing import Pool
    os.environ['OMP_NUM_THREADS']='1'
    with Pool(6) as p:
        for i,f in enumerate(p.imap_unordered(one,[f'f{i:04d}' for i in range(1,218)])):
            if i%40==0: print(i,f,flush=True)
else:
    from scipy.optimize import minimize
    from scipy.stats import rankdata
    from P2_panel import match
    Lb=pickle.load(open('work/r2/runs/final_r2/labels.pkl','rb')); F=pickle.load(open('work/r2/runs/final_r2/full.pkl','rb'))
    ses=lambda f: 0 if int(f[1:])<=75 else 1 if int(f[1:])<=158 else 2
    D={}; bad=0
    for f in F:
        d=dict(np.load(f'{OUT}/{f}.npz')); key={(a,b):k for k,(a,b) in enumerate(zip(F[f]['y'],F[f]['x']))}
        idx=np.array([key.get((a,b),-1) for a,b in zip(d['y'],d['x'])]); bad+=(idx<0).sum()
        d['lab']=np.where(idx>=0,Lb[f][np.maximum(idx,0)],-9); D[f]=d
    print('objects not matched to the lab table:',bad)
    def auc(a,b): r=rankdata(np.r_[a,b]); return (r[:len(a)].sum()-len(a)*(len(a)+1)/2)/(len(a)*len(b))
    def pop(f,mine):
        d=D[f]; k=(d['Ls']>=-6)&(d['Ls']<=3)&np.isin(d['lab'],list(mine)+[0]); return k
    for mine,name in (((2,1),'mine = boxed or unboxed'),((2,),'mine = boxed only')):
        print('\n==',name)
        for col,cn in ((0,'e2 any other band'),(1,'e2 larger band'),(2,'e2 smaller band'),(3,'n other bands with v>=3')):
            row=[]
            for s in (None,0,1,2):
                a=[];b=[]
                for f in D:
                    if s is not None and ses(f)!=s: continue
                    d=D[f]; k=pop(f,mine); a.append(d['E'][k&np.isin(d['lab'],mine),col]); b.append(d['E'][k&(d['lab']==0),col])
                a=np.concatenate(a); b=np.concatenate(b); row.append(f'{auc(a,b):.3f}')
            print(f'AUC {cn:28s} all/morn/noon/aft:',row,' share >0 mines',(a>0).mean().round(2) if s==2 else '')
        a=np.concatenate([D[f]['E'][pop(f,mine)&np.isin(D[f]['lab'],mine),0] for f in D]); b=np.concatenate([D[f]['E'][pop(f,mine)&(D[f]['lab']==0),0] for f in D])
        print('share with a concentric partner (e2>0): mines',(a>0).mean().round(3),'non-mines',(b>0).mean().round(3),'| e2>=3: mines',(a>=3).mean().round(3),'non-mines',(b>=3).mean().round(3),'| e2>=5:',(a>=5).mean().round(3),(b>=5).mean().round(3))
        # held-out-session logistic: [Ls] vs [Ls, e2]
        def XY(fs,cols):
            X=[];Y=[]
            for f in fs:
                d=D[f]; k=pop(f,mine); X.append(np.column_stack([np.ones(k.sum()),d['Ls'][k]]+[np.minimum(d['E'][k,c],12) for c in cols])); Y.append(np.isin(d['lab'][k],mine).astype(float))
            return np.vstack(X),np.concatenate(Y)
        def fit(X,y): return minimize(lambda w: np.mean(np.logaddexp(0,-(2*y-1)*(X@w)))+1e-6*w@w,np.zeros(X.shape[1])).x
        W={}
        for cols in ([],[0],[1,2]):
            ll=0;n=0
            for h in range(3):
                Xt,yt=XY([f for f in D if ses(f)!=h],cols); w=fit(Xt,yt); Xh,yh=XY([f for f in D if ses(f)==h],cols); z=Xh@w
                ll+=np.logaddexp(0,-(2*yh-1)*z).sum(); n+=len(yh); W[(tuple(cols),h)]=w
            print('held-out log-loss, features Ls +',cols,':',round(ll/n,5))
        # what-if count: L' = L + w*(e2) + shift, weights from held-out fits ([0]); scan threshold
        def count(score,t):
            tot=np.zeros(3,int)
            for f in D:
                tg=np.load(f'data/{f}/frame_target.npz',allow_pickle=True); b=tg['boxes']; c=[str(z) for z in tg['classes']]
                s=score[f]; k=s>=t; tf,pu=match(b,np.column_stack([D[f]['y'][k],D[f]['x'][k],s[k]]))
                for j in range(len(b)):
                    if tf[j]<0: tot[0 if c[j].startswith('ap') else 1]+=1
                tot[2]+=(pu<0).sum()
            return tot
        s0={f:D[f]['L'] for f in D}; s1={f:D[f]['L']+W[((0,),ses(f))][2]*np.minimum(D[f]['E'][:,0],12) for f in D}
        for nm,sc in (('lab L',s0),("L + w*e2",s1)):
            best=min(((count(sc,t).sum(),t,count(sc,t).tolist()) for t in np.arange(-1,5.01,0.25)))
            print(nm,'at t=0:',count(sc,0).tolist(),'| best total over t:',best)
        print('weights w(e2) by held-out session:',[round(W[((0,),h)][2],3) for h in range(3)])
