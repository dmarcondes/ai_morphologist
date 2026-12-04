import pickle, numpy as np, sys
sys.path.insert(0,'work/lib'); sys.path.insert(0,'work/r2/layout'); import evalmines, layout_tools as lt
name=sys.argv[1]; cache=sys.argv[2]
C=pickle.load(open('work/r2/cache/%s.pkl'%cache,'rb'))['objs']; F=pickle.load(open('work/r2/runs/%s/fit.pkl'%name,'rb'))['fits']
U=np.concatenate([F[f]['U'] for f in sorted(F)]); L=np.concatenate([F[f]['L'] for f in sorted(F)]); bg=np.concatenate([C[f]['box']<0 for f in sorted(F)]); band=np.concatenate([C[f]['band'] for f in sorted(F)])
has=np.concatenate([C[f]['has'] for f in sorted(F)])
print('share of objects with a member peak of V / Th: %.2f / %.2f ; both: %.2f'%(has[:,0].mean(),has[:,1].mean(),has.all(1).mean()))
print('joint tail on background objects: P(uV>s,uT>t)/(P P)   [count]')
for s in [1,2,3,4,6]:
    print('  s=%d: '%s+'  '.join('t=%d: %.2f [%d]'%(t,((U[bg,0]>s)&(U[bg,1]>t)).mean()/max((U[bg,0]>s).mean()*(U[bg,1]>t).mean(),1e-12),((U[bg,0]>s)&(U[bg,1]>t)).sum()) for t in [1,2,3,4,6]))
ans=L>=0
print('answers %d; on a box-object %d; background answers %d'%(ans.sum(),(ans&~bg).sum(),(ans&bg).sum()))
print('background answers by evidence cell (uV, uT): counts / targets-objects in same cell')
for lo,hi in [(0,2),(2,4),(4,6),(6,9),(9,99)]:
    print('  uV %d-%d: '%(lo,hi)+'  '.join('uT %d-%d: %d/%d'%(a,b,(ans&bg&(U[:,0]>=lo)&(U[:,0]<hi)&(U[:,1]>=a)&(U[:,1]<b)).sum(),(ans&~bg&(U[:,0]>=lo)&(U[:,0]<hi)&(U[:,1]>=a)&(U[:,1]<b)).sum()) for a,b in [(0,2),(2,4),(4,6),(6,9),(9,99)]))
print('all objects by cell: background / in-box (share in box)')
for lo,hi in [(0,2),(2,4),(4,6),(6,9),(9,99)]:
    print('  uV %d-%d: '%(lo,hi)+'  '.join('uT %d-%d: %d/%d'%(a,b,(bg&(U[:,0]>=lo)&(U[:,0]<hi)&(U[:,1]>=a)&(U[:,1]<b)).sum(),(~bg&(U[:,0]>=lo)&(U[:,0]<hi)&(U[:,1]>=a)&(U[:,1]<b)).sum()) for a,b in [(0,2),(2,4),(4,6),(6,9),(9,99)]))
# far-tail background objects: where are they
rows=[]
for f in sorted(F):
    O=C[f]; u=F[f]['U']; m=(O['box']<0)&((u[:,0]>10)|(u[:,1]>10))
    if m.any() and lt.registered(f):
        cl=lt.classify_points(f,np.column_stack([O['y'][m],O['x'][m]]))
        for j,i in enumerate(np.nonzero(m)[0]): rows.append((f,int(O['y'][i]),int(O['x'][i]),O['r'][i],round(u[i,0],1),round(u[i,1],1),int(cl['site'][j]),bool(cl['boxed'][j]),round(float(cl['dist_at'][j]),2)))
print('background objects with u>10 in registered frames: %d; on an unboxed site %d; near a boxed site %d; off layout %d'%(len(rows),sum(r[6]>=0 and not r[7] for r in rows),sum(r[6]>=0 and r[7] for r in rows),sum(r[6]<0 for r in rows)))
for r in rows[:40]: print('   ',r)
