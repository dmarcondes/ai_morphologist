import pickle,numpy as np,sys
sys.path.insert(0,'reviews'); from P2_panel import match
d=pickle.load(open('work/r2/runs/final_r2/full.pkl','rb')); l=pickle.load(open('work/r2/runs/final_r2/labels.pkl','rb'))
ap=at=fa=0
for f in sorted(d):
    t=np.load(f'data/{f}/frame_target.npz',allow_pickle=True); B=t['boxes']; C=[str(c) for c in t['classes']]
    o=d[f]; s=o['L']>=0; pts=np.c_[o['y'][s],o['x'][s],o['L'][s]]
    tf,pu=match(B,pts)
    ap+=sum(1 for j in range(len(B)) if tf[j]<0 and C[j].startswith('ap')); at+=sum(1 for j in range(len(B)) if tf[j]<0 and C[j].startswith('at')); fa+=(pu<0).sum()
print(ap,at,fa)
r=np.concatenate([d[f]['r'] for f in d]); print(np.unique(np.round(r,2))[:40], len(np.unique(r)))
Ls=np.concatenate([d[f]['L_sensor'] for f in d]); lab=np.concatenate([l[f] for f in d])
P=(Ls>=-6)&(Ls<=3); import collections; print(collections.Counter(lab[P].tolist()))
