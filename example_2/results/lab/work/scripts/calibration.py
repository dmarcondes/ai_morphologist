"""Checks of the model's probabilistic claims on the dev frames (targets used for validation only).
 (1) background evidence law: for candidates outside every target box, P(u > t) vs exp(-t), per statistic and band;
 (2) independence of the two sensors on background: P(uV>s, uT>t) vs product;
 (3) reliability of the posterior: fraction of objects that are targets, by posterior bin;
 (4) estimated mixture parameters by session.
Reads work/tables/cands_final.pkl (from error_table.py). Writes work/tables/calibration.txt"""
import pickle, numpy as np, json, sys
sys.path.insert(0,'work/lib'); import evalmines
SUF=sys.argv[1] if len(sys.argv)>1 else ''
D=pickle.load(open('work/tables/cands_final%s.pkl'%SUF,'rb')); out=[]
U=np.concatenate([d['U'] for d in D.values()]); inb=np.concatenate([d['inbox'] for d in D.values()]); band=np.concatenate([d['band'] for d in D.values()])
bg=~inb
out.append('(1) background candidates (outside all boxes): n=%d.  P(u>t) observed / exp(-t)'%bg.sum())
for j,name in enumerate(['V (visible rim)','Th (thermal)','S (context)']):
    out.append('  '+name)
    for b in [None,0,1,2,3]:
        m=bg if b is None else bg&(band==b)
        out.append('    band %s n=%6d: '%('all' if b is None else b,m.sum())+'  '.join('t=%d: %.4f/%.4f'%(t,(U[m,j]>t).mean(),np.exp(-t)) for t in [1,2,3,4,5,6,8]))
out.append('    expected number of background candidates per frame with u_V>t (obs): '+'  '.join('t=%d: %.2f'%(t,(U[bg,0]>t).sum()/len(D)) for t in [6,8,10,12]))
out.append('(2) independence of V and Th on background: P(uV>s,uT>t) / [P(uV>s)P(uT>t)]')
for s in [1,2,3,4]:
    out.append('    s=%d: '%s+'  '.join('t=%d: %.2f'%(t,((U[bg,0]>s)&(U[bg,1]>t)).mean()/max((U[bg,0]>s).mean()*(U[bg,1]>t).mean(),1e-12)) for t in [1,2,3,4]))
out.append('    Spearman-type correlation of ranks (uV,uT) on background: %.3f'%np.corrcoef(np.argsort(np.argsort(U[bg,0])),np.argsort(np.argsort(U[bg,1])))[0,1])
out.append('(3) reliability: objects by posterior probability; fraction matched to a target (one object per target)')
rows=[]
for f,d in D.items():
    t=np.load('data/%s/frame_target.npz'%f,allow_pickle=True); ob=d['ob']
    a,_=evalmines.match(ob[:,:3],t['boxes']); rows.append(np.column_stack([ob[:,2],a>=0]))
R=np.concatenate(rows); p=1/(1+np.exp(-R[:,0]))
for lo,hi in [(0,0.01),(0.01,0.05),(0.05,0.2),(0.2,0.4),(0.4,0.6),(0.6,0.8),(0.8,0.95),(0.95,0.99),(0.99,0.999),(0.999,1.01)]:
    m=(p>=lo)&(p<hi)
    out.append('    posterior in [%.3f,%.3f): n=%6d mean posterior=%.3f fraction targets=%.3f'%(lo,hi,m.sum(),p[m].mean() if m.any() else 0,R[m,1].mean() if m.any() else 0))
out.append('(4) mixture parameters per frame: median [a_V,a_Th,a_S] and pi by band, by session')
for name,(a,b) in {'morning':(1,75),'noon':(76,158),'afternoon':(159,217)}.items():
    A=[D['f%04d'%i]['a'] for i in range(a,b+1)]; A3=np.array([x for x in A if len(x)==3]); Pi=np.array([D['f%04d'%i]['pi'] for i in range(a,b+1)])
    out.append('    %-9s a=%s (frames with context: %d/%d)  pi=%s'%(name,np.round(np.median(A3,0),2).tolist(),len(A3),len(A),np.round(np.median(Pi,0),4).tolist()))
open('work/tables/calibration%s.txt'%SUF,'w').write('\n'.join(out)+'\n'); print('\n'.join(out))
