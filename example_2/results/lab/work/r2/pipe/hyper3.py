"""Hyper-parameters of the mine law across the dev frames (run of run3.py): per frame with >= 4 targets, maximum
likelihood of the zero-inflated Lehmann law on the evidences of its target objects; across-frame law summarised as a
Gamma prior for a_k and a shrinkage prior for q_k. python3 hyper3.py RUN -> work/r2/cache/prior_RUN.pkl"""
import sys, pickle, numpy as np
run=sys.argv[1]; D=pickle.load(open('work/r2/runs/%s/fit.pkl'%run,'rb')); res=D['res']; lab=D['lab']
def ml(u,um=None,iters=200):
    a=0.2; q=0.8; um=np.zeros(len(u)) if um is None else um; e=np.maximum(u-um,0)
    for _ in range(iters):
        sh=np.where(u>0,q*a*np.exp((1-a)*e+um),0.0); tau=sh/(sh+1-q)
        a=min(max(tau.sum()/max((tau*e).sum(),1e-9),1e-3),1.0); q=min(max(tau.mean(),0.02),0.999)
    return a,q
K=next(iter(res.values()))['U'].shape[1]; rows=[]
for f in sorted(res):
    m=lab[f]==2
    if m.sum()<4: continue
    U=res[f]['U'][m]; um=res[f]['par'].get('um'); UM=um[res[f]['band'][m]] if um is not None else np.zeros_like(U)
    rows.append([m.sum()]+[v for k in range(K) for v in ml(U[:,k],UM[:,k])])
R=np.array(rows,float); w=R[:,0]; out=['frames used: %d'%len(R)]; prior={'a':[],'q':[]}
for k in range(K):
    for j,nm in [(1+2*k,'a'),(2+2*k,'q')]:
        mu=np.average(R[:,j],weights=w); sd=np.sqrt(np.average((R[:,j]-mu)**2,weights=w))
        if nm=='a': prior['a'].append(((mu/sd)**2,mu/sd**2)); out.append('a_%d: mean %.3f sd %.3f quartiles %s -> Gamma(shape %.2f, rate %.2f)'%(k,mu,sd,np.round(np.percentile(R[:,j],[25,50,75]),3).tolist(),(mu/sd)**2,mu/sd**2))
        else:
            kk=max(mu*(1-mu)/max(sd**2,1e-6)-1,1.0); prior['q'].append((1+mu*kk,1+(1-mu)*kk)); out.append('q_%d: mean %.3f sd %.3f quartiles %s -> shrink to %.3f, weight %.1f'%(k,mu,sd,np.round(np.percentile(R[:,j],[25,50,75]),3).tolist(),mu,kk))
band=np.concatenate([res[f]['band'][lab[f]==2] for f in sorted(res)]); U=np.concatenate([res[f]['U'][lab[f]==2] for f in sorted(res)])
for b in range(4):
    if (band==b).sum()>10: out.append('  pooled targets band %d (n=%d): '%(b,(band==b).sum())+'  '.join('stat %d a %.3f q %.2f'%((k,)+ml(U[band==b,k])) for k in range(K)))
pickle.dump(prior,open('work/r2/cache/prior_%s.pkl'%run,'wb')); open('work/r2/tables/hyper_%s.txt'%run,'w').write('\n'.join(out)+'\n'); print('\n'.join(out))
