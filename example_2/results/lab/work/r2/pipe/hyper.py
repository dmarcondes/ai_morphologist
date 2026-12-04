"""Hyper-parameters of the mine law, estimated across the dev frames (explicit model, parameters estimated from data):
for each frame with >= 4 target objects, the zero-inflated Lehmann law is fitted by maximum likelihood to the
evidences of its target objects (a_k, q_k); the across-frame law of each parameter is summarised by a Beta
distribution (moments). Output: work/r2/cache/prior_<RUN>.pkl and a text table.
python3 hyper.py CACHE RUN"""
import sys, pickle, numpy as np
sys.path.insert(0,'work/r2/pipe'); import labels
cache,run=sys.argv[1:3]
C=pickle.load(open('work/r2/cache/%s.pkl'%cache,'rb'))['objs']; F=pickle.load(open('work/r2/runs/%s/fit.pkl'%run,'rb'))['fits']
lab=labels.label_objects(C,{f:F[f]['L'] for f in F})
def ml(u,iters=200):
    a=0.2; q=0.8
    for _ in range(iters):
        sh=q*a*np.exp((1-a)*u); tau=sh/(sh+1-q)
        a=min(max(tau.sum()/max((tau*u).sum(),1e-9),1e-3),1.0); q=min(max(tau.mean(),0.02),0.999)
    return a,q
rows=[]
for f in sorted(F):
    m=lab[f]==2
    if m.sum()<4: continue
    U=F[f]['U'][m]; band=C[f]['band'][m]
    aV,qV=ml(U[:,0]); aT,qT=ml(U[:,1])
    rows.append((f,m.sum(),aV,qV,aT,qT))
R=np.array([r[1:] for r in rows],float); w=R[:,0]
def beta_moments(x,w,strength_cap=None):
    mu=np.average(x,weights=w); var=np.average((x-mu)**2,weights=w); var=max(var,1e-5)
    k=mu*(1-mu)/var-1; k=max(k,2.0)
    if strength_cap: k=min(k,strength_cap)
    return mu*k,(1-mu)*k
out=['frames used: %d'%len(rows)]
prior={'a':[],'q':[]}
def wstats(x): mu=np.average(x,weights=w); return mu,np.sqrt(np.average((x-mu)**2,weights=w))
for j,name in [(1,'a_V'),(3,'a_Th')]:
    mu,sd=wstats(R[:,j]); shape=(mu/sd)**2; rate=mu/sd**2; prior['a'].append((shape,rate))
    out.append('%s: mean %.3f sd %.3f quartiles %s -> Gamma(shape %.2f, rate %.2f)'%(name,mu,sd,np.round(np.percentile(R[:,j],[25,50,75]),3).tolist(),shape,rate))
for j,name in [(2,'q_V'),(4,'q_Th')]:
    mu,sd=wstats(R[:,j]); k=max(mu*(1-mu)/max(sd**2,1e-6)-1,1.0); prior['q'].append((1+mu*k,1+(1-mu)*k))
    out.append('%s: mean %.3f sd %.3f quartiles %s -> shrinkage to %.3f with weight %.1f objects'%(name,mu,sd,np.round(np.percentile(R[:,j],[25,50,75]),3).tolist(),mu,k))
# by session, for the report
for s,(a,b) in {'morning':(1,75),'noon':(76,158),'afternoon':(159,217)}.items():
    m=np.array([a<=int(r[0][1:])<=b for r in rows]); out.append('  %s (n=%d): median a_V %.3f q_V %.2f a_Th %.3f q_Th %.2f'%(s,m.sum(),np.median(R[m,1]),np.median(R[m,2]),np.median(R[m,3]),np.median(R[m,4])))
# pooled q_Th by band (targets)
allU=np.concatenate([F[f]['U'][lab[f]==2] for f in sorted(F)]); allb=np.concatenate([C[f]['band'][lab[f]==2] for f in sorted(F)])
for b in range(4):
    if (allb==b).sum()>10: a_,q_=ml(allU[allb==b,1]); out.append('  pooled over frames, band %d (n=%d): a_Th %.3f q_Th %.2f ; a_V %.3f q_V %.2f'%((b,(allb==b).sum(),a_,q_)+ml(allU[allb==b,0])))
pickle.dump(prior,open('work/r2/cache/prior_%s.pkl'%run,'wb')); open('work/r2/tables/hyper_%s.txt'%run,'w').write('\n'.join(out)+'\n'); print('\n'.join(out))
