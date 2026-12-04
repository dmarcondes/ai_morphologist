"""Sparse second component of the background law (compact non-mine objects), pooled over the dev frames:
density of the evidence u of a non-mine object (off the session layout) = (1-eps) exp(-u) + eps b exp(-b u).
Maximum likelihood per statistic. python3 hyper_bg.py CACHE RUN -> prints, writes work/r2/tables/hyper_bg_RUN.txt"""
import sys, pickle, numpy as np
sys.path.insert(0,'work/r2/pipe'); import labels
cache,run=sys.argv[1:3]
C=pickle.load(open('work/r2/cache/%s.pkl'%cache,'rb'))['objs']; F=pickle.load(open('work/r2/runs/%s/fit.pkl'%run,'rb'))['fits']
lab=labels.label_objects(C,{f:F[f]['L'] for f in F}); fs=sorted(F)
U=np.concatenate([F[f]['U'] for f in fs]); l=np.concatenate([lab[f] for f in fs]); out=[]; eps=[]; bs=[]
for k,name in enumerate(['V','Th']):
    u=U[l==0,k]; e=1e-3; b=0.3
    for _ in range(500):
        r=e*b*np.exp(-b*u); r=r/(r+(1-e)*np.exp(-u)); e=r.mean(); b=min(max(r.sum()/max((r*u).sum(),1e-9),1e-3),1.0)
    eps.append(float(e)); bs.append(float(b))
    out.append('%s: n=%d eps=%.2e b=%.3f | fitted/observed counts above t: '%(name,len(u),e,b)+'  '.join('t=%d: %.1f/%d'%(t,len(u)*((1-e)*np.exp(-t)+e*np.exp(-b*t)),(u>t).sum()) for t in [6,8,10,12,15]))
out.append('bg_eps=%s bg_b=%s'%(np.round(eps,6).tolist(),np.round(bs,3).tolist()))
open('work/r2/tables/hyper_bg_%s.txt'%run,'w').write('\n'.join(out)+'\n'); print('\n'.join(out))
