"""calibration of a fitted run against the layout labels: python3 calib2.py CACHE RUN
(1) non-mine objects (off the layout): observed/nominal P(u>t) by statistic and band; (2) joint tail;
(3) reliability with three outcomes: target, physical mine without box, non-mine."""
import sys, pickle, numpy as np
sys.path.insert(0,'work/r2/pipe'); import labels
cache,run=sys.argv[1:3]
C=pickle.load(open('work/r2/cache/%s.pkl'%cache,'rb'))['objs']; F=pickle.load(open('work/r2/runs/%s/fit.pkl'%run,'rb'))['fits']
lab=labels.label_objects(C,{f:F[f]['L'] for f in F}); fs=sorted(F)
U=np.concatenate([F[f]['U'] for f in fs]); L=np.concatenate([F[f]['L'] for f in fs]); l=np.concatenate([lab[f] for f in fs]); band=np.concatenate([C[f]['band'] for f in fs])
out=[]; nm=l==0
out.append('(1) non-mine objects n=%d: observed/nominal P(u>t) (count)'%nm.sum())
for k in range(U.shape[1]):
    for b in [None,0,1,2,3]:
        m=nm if b is None else nm&(band==b)
        out.append('   stat %d band %s: '%(k,'all' if b is None else b)+'  '.join('t=%d: %.2f (%d)'%(t,(U[m,k]>t).mean()/np.exp(-t),(U[m,k]>t).sum()) for t in [2,4,6,8,10,12]))
out.append('(2) joint tail of non-mine objects P(uV>s,uT>t)/(P P) [count]')
for s in [2,3,4,6]: out.append('   s=%d: '%s+'  '.join('t=%d: %.2f [%d]'%(t,((U[nm,0]>s)&(U[nm,1]>t)).mean()/max((U[nm,0]>s).mean()*(U[nm,1]>t).mean(),1e-12),((U[nm,0]>s)&(U[nm,1]>t)).sum()) for t in [2,3,4,6]))
p=1/(1+np.exp(-np.clip(L,-50,50))); known=l>=0
out.append('(3) reliability in registered frames: posterior bin: n | mean posterior | target | unboxed physical mine | other object of a boxed mine | non-mine')
for lo,hi in [(0.05,0.2),(0.2,0.4),(0.4,0.6),(0.6,0.8),(0.8,0.95),(0.95,0.99),(0.99,1.01)]:
    m=known&(p>=lo)&(p<hi); n=max(m.sum(),1)
    out.append('   [%.2f,%.2f): %5d | %.2f | %.2f | %.2f | %.2f | %.2f'%(lo,hi,m.sum(),p[m].mean() if m.any() else 0,(l[m]==2).sum()/n,(l[m]==1).sum()/n,(l[m]==3).sum()/n,(l[m]==0).sum()/n))
ans=known&(L>=0); out.append('answers in registered frames: %d = target %d + unboxed mine %d + other-in-box %d + non-mine %d'%(ans.sum(),(ans&(l==2)).sum(),(ans&(l==1)).sum(),(ans&(l==3)).sum(),(ans&(l==0)).sum()))
out.append('non-mine answers by evidence: uV<2: %d ; uT<2: %d ; both>=4: %d'%((ans&(l==0)&(U[:,0]<2)).sum(),(ans&(l==0)&(U[:,1]<2)).sum(),(ans&(l==0)&(U[:,0]>=4)&(U[:,1]>=4)).sum()))
open('work/r2/runs/%s/calib2.txt'%run,'w').write('\n'.join(out)+'\n'); print('\n'.join(out))
