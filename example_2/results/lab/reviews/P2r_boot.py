"""Reply to RESPONSE_2: paired block bootstrap (blocks of ten consecutive frames within a session, 2,000 draws, as reviews/m2_boot.py)
of my own what-if differences, at the threshold and at matched numbers of answers on no box.
Sources: /tmp/p2/jsel (lab's switches re-run), work/r2/runs/final_r2/full.pkl, /tmp/p2/scale/fr (dome maxima at the target-free scale)."""
import pickle, numpy as np, sys
sys.path.insert(0,'reviews'); from P2_panel import match
fids=[f'f{i:04d}' for i in range(1,218)]; ses=np.array([0 if i<=75 else 1 if i<=158 else 2 for i in range(1,218)])
TG={f:np.load(f'data/{f}/frame_target.npz',allow_pickle=True) for f in fids}
F=pickle.load(open('work/r2/runs/final_r2/full.pkl','rb'))
TS=np.round(np.arange(-1.0,3.01,0.25),2)
def table(get):
    """(217, len(TS), 3) per-frame [AP missed, AT missed, answers on no box] at each threshold"""
    A=np.zeros((217,len(TS),3),int)
    for i,f in enumerate(fids):
        o=get(f); b=TG[f]['boxes']; c=[str(z) for z in TG[f]['classes']]
        for j,t in enumerate(TS):
            k=o[:,2]>=t; tf,pu=match(b,o[k])
            A[i,j,0]=sum(1 for q in range(len(b)) if tf[q]<0 and c[q].startswith('ap')); A[i,j,1]=sum(1 for q in range(len(b)) if tf[q]<0 and c[q].startswith('at')); A[i,j,2]=(pu<0).sum()
    return A
lab=lambda f: np.column_stack([F[f]['y'],F[f]['x'],F[f]['L']])
jl=lambda v: (lambda f: np.load(f'/tmp/p2/jsel/{f}_{v(f)}.npz')['out'])
# dome evidence at the lab's objects (rank evidence of F1 at AT scale, R_est), as in P2_dome_alt.py
E={}
for f in fids:
    O=F[f]; d=np.load(f'/tmp/p2/scale/fr/{f}.npz'); y,x,v=d['est_AT_F1_y'],d['est_AT_F1_x'],d['est_AT_F1_v']; R=float(d['R_est'])
    o=np.argsort(-v); y,x=y[o],x[o]; ev=-np.log((np.arange(len(o))+1)/len(o)); e=np.zeros(len(O['y']))
    for k in range(len(e)):
        j=np.nonzero(np.hypot(y-O['y'][k],x-O['x'][k])<=max(2,0.6*R))[0]
        if len(j): e[k]=ev[j[0]]
    E[f]=e
W={0:0.337,1:0.228,2:0.396}; s_of=lambda f: 0 if int(f[1:])<=75 else 1 if int(f[1:])<=158 else 2
tabs={'lab':table(lab),
 'cov+two-phase(morning label)':table(jl(lambda f:'c1' if s_of(f)==0 else 'c0')),
 'two-phase(morning label)':table(jl(lambda f:'s1' if s_of(f)==0 else 's0')),
 'cov':table(jl(lambda f:'c0')),
 'dome additive (held-out w)':table(lambda f: np.column_stack([F[f]['y'],F[f]['x'],F[f]['L']+W[s_of(f)]*E[f]])),
 'ring-or-dome, morning':table(lambda f: np.column_stack([F[f]['y'],F[f]['x'],F[f]['L']+((1-F[f]['par']['a'][0])*np.maximum(0,E[f]-F[f]['U'][:,0]) if s_of(f)==0 else 0)]))}
np.save('/tmp/p2/boot_tabs.npy',tabs,allow_pickle=True)
rng=np.random.default_rng(1); blocks=[]
for s in range(3):
    idx=np.nonzero(ses==s)[0]; blocks.append([idx[i:i+10] for i in range(0,len(idx),10)])
draws=[]
for _ in range(2000):
    draws.append(np.concatenate([np.concatenate([b[j] for j in rng.integers(0,len(b),len(b))]) for b in blocks]))
ti=lambda t: int(np.argmin(np.abs(TS-t)))
def report(name,ref='lab'):
    A=tabs[name]; B=tabs[ref]; tot=lambda X: X.sum(0)   # (T,3)
    a=tot(A); b=tot(B); ja=int(np.argmin(a.sum(1))); jb=int(np.argmin(b.sum(1)))
    out=[f'{name} vs {ref}: at t=0 {a[ti(0)].tolist()} vs {b[ti(0)].tolist()}; best total {a[ja].sum()} (t={TS[ja]}) vs {b[jb].sum()} (t={TS[jb]})']
    d0=[];dbest=[];dfix=[];dm=[]
    for dr in draws:
        a_=A[dr].sum(0); b_=B[dr].sum(0)
        d0.append(a_[ti(0)].sum()-b_[ti(0)].sum())
        dfix.append(a_[ja].sum()-b_[jb].sum())                        # thresholds fixed at the full-sample optima
        dbest.append(a_.sum(1).min()-b_.sum(1).min())                   # thresholds re-chosen in each draw (both sides)
        fa_ref=b_[ti(0.5),2]; j=int(np.argmin(np.abs(a_[:,2]-fa_ref)))  # matched answers on no box: reference at t=0.5
        # linear interpolation of the variant's misses at the reference's number of answers on no box
        fa=a_[:,2][::-1]; ms=a_[:,:2].sum(1)[::-1]; dm.append(np.interp(fa_ref,fa,ms)-b_[ti(0.5),:2].sum())
    for lab_,d in (('difference of totals at t=0',d0),('difference of totals, thresholds fixed at full-sample optima',dfix),('difference of best totals, thresholds re-chosen per draw',dbest),('difference of misses at the reference\'s answers on no box (reference at t=0.5)',dm)):
        d=np.array(d,float); out.append(f'   {lab_}: mean {d.mean():+.1f}, sd {d.std():.1f}, share of draws < 0: {(d<0).mean():.2f}')
    print('\n'.join(out))
for n in list(tabs)[1:]: report(n)
# D4: the lab's own score at +0.5 against 0
A=tabs['lab']; d=np.array([A[dr].sum(0)[ti(0.5)].sum()-A[dr].sum(0)[ti(0)].sum() for dr in draws],float)
print(f'lab at t=0.5 vs lab at t=0: {A.sum(0)[ti(0.5)].tolist()} vs {A.sum(0)[ti(0)].tolist()}; difference of totals mean {d.mean():+.1f}, sd {d.std():.1f}, share < 0: {(d<0).mean():.2f}')
