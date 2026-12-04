"""Reviewer M: checks of the mixture step (report 4.5-4.6) on the lab's own candidates (work/tables/cands_final3.pkl).
 A. reproduce the final answer from the candidates (tail of detect()) -> must give 149/128/45
 B. what-if: EM start pi0; null re-ranked on the union of candidates (diagnostic only)
 C. law of the evidences at the targets: Exp(a)? independence of u_V, u_Th given 'mine'?
 D. fitted a_k against the a_k the targets of the frame would give (self-labelling bias)
 E. empirical frequency of targets over the (u_V, u_Th) plane among objects; context evidence
usage: python3 reviews/m_mixture.py > /tmp/revM/mixture_result.txt"""
import pickle, sys, json, importlib.util, functools, numpy as np
import multiprocessing; Pool=multiprocessing.get_context("fork").Pool
print=functools.partial(print,flush=True)
SEC=sys.argv[1] if len(sys.argv)>1 else 'ABCDE'
sys.path.insert(0,'work/lib'); import evalmines
spec=importlib.util.spec_from_file_location('fm','operators/final/model.py'); m=importlib.util.module_from_spec(spec); sys.modules['fm']=m; spec.loader.exec_module(m)
D=pickle.load(open('work/tables/cands_final3.pkl','rb')); F=sorted(D)
T={f:np.load('data/%s/frame_target.npz'%f,allow_pickle=True) for f in F}
def tail(c,U,band,P,ctx=True):
    lo,a,pi=m.mixture(U,band,P); ob=m.objects(c,lo,P); lo0=lo.copy()
    if ctx:
        uS,ok=m.context_evidence(c,ob,(512,640),P)
        if ok:
            rho=1/(1+np.exp(-np.clip(lo,-50,50))); pn=P['prior_n']
            aS=min((rho.sum()+pn)/((rho*uS).sum()+pn/P['a0']),1.0)
            lo=lo+np.log(aS)+(1-aS)*uS; ob=m.objects(c,lo,P)
    return ob,lo,a,pi,lo0
def _one(args):
    f,fn,P,ctx=args; d=D[f]; U=fn(d); ob,lo,a,pi,_=tail(d['cand'],U,d['band'],P,ctx)
    r=evalmines.count(ob[:,:3],0.0,T[f]['boxes'],T[f]['classes']); return r['ap_miss'],r['at_miss'],r['fa'],int((a>=0.99).all())
def score(fn,P=m.PARAMS,ctx=True,label=''):
    with Pool(4) as p: R=np.array(p.map(_one,[(f,fn,P,ctx) for f in F],chunksize=4))
    tot=R[:,:3].sum(0); deg=R[:,3].sum()
    print('%-58s AP missed %3d  AT missed %3d  false %3d  (sum %d)  frames with a_V=a_Th=1: %d'%(label,*tot,tot.sum(),deg)); return tot
def base(d): return d['U'][:,:2]
def rerank(d,R0=50):
    U=d['U'][:,:2].copy(); band=d['band']; out=U.copy()
    for b in range(4):
        mm=np.nonzero(band==b)[0]; N=len(mm)
        if N<3*R0: continue
        for k in range(2):
            u=U[mm,k]; o=np.argsort(-u,kind='stable'); rk=np.empty(N); rk[o]=np.arange(1,N+1)
            z=u<=0
            if z.any(): rk[z]=rk[z].mean()          # ties at u=0 get their mean rank
            unew=-np.log(rk/N); uR0=np.sort(u)[::-1][R0-1]; delta=-np.log(R0/N)-uR0
            out[mm,k]=np.where(rk<=R0,u+delta,unew)
    return out
def rerank100(d): return rerank(d,100)
if 'A' in SEC:
    print('== A/B. answers recomputed from the lab candidates')
    score(base,label='lab (start a=0.3, pi=0.03)')
    for p0 in [0.01,0.003,0.001]:
        P=dict(m.PARAMS); P['pi0']=p0; score(base,P,label='EM start pi0=%g'%p0)
    score(rerank,label='null re-ranked on the union (junction rank 50) [diagnostic]')
    score(rerank100,label='null re-ranked on the union (junction rank 100) [diagnostic]')
    P=dict(m.PARAMS); P['pi0']=0.003; score(rerank,P,label='  same (50) with EM start pi0=0.003')
    sh=[]
    for f in F:
        d=D[f]; U=d['U'][:,:2]; U2=rerank(d); sh.append((U2-U)[np.argsort(-U[:,0])[:10],0].mean())
    print('   shift applied to the top-10 u_V of a frame by the re-ranking: quartiles %s nats'%np.round(np.percentile(sh,[25,50,75]),2))
if 'C' not in SEC: sys.exit()
print('\n== C. law of the evidence at the targets (best candidate of each box by final log-odds; and max over candidates in the box)')
rows=[]
for f in F:
    d=D[f]; c=d['cand']; U=d['U']; lo=d['lo']; B=T[f]['boxes']; cl=[str(x) for x in T[f]['classes']]
    r=evalmines.count(d['ob'][:,:3],0.0,B,cl)
    for i,b in enumerate(B):
        mm=(c[:,0]>=b[0]-2)&(c[:,0]<=b[2]+2)&(c[:,1]>=b[1]-2)&(c[:,1]<=b[3]+2)
        if not mm.any(): rows.append((f,i,cl[i],0,0,0,0,-1,-1,int(r['taken'][i]),np.sqrt((b[2]-b[0]+1)*(b[3]-b[1]+1))/2,0,0,-99)); continue
        j=np.nonzero(mm)[0]; jb=j[np.argmax(lo[j])]; jv=j[np.argmax(U[j,0])]; jt=j[np.argmax(U[j,1])]
        rows.append((f,i,cl[i],U[jb,0],U[jb,1],U[jv,0],U[jt,1],d['band'][jv],d['band'][jt],int(r['taken'][i]),np.sqrt((b[2]-b[0]+1)*(b[3]-b[1]+1))/2,d['a'][0],d['a'][1],lo[jb]))
R=np.array([r[3:] for r in rows],float); fr=np.array([r[0] for r in rows]); cls=np.array([r[2] for r in rows])
uv,ut,mv,mt,bv,bt,found,half,aV,aT,lob=R.T
def expfit(u,name):
    q=[10,25,50,75,90]; mu=u.mean(); e=-mu*np.log(1-np.array(q)/100)
    print('  %-22s n=%d mean %.2f sd %.2f (Exp: sd=mean)  share u=0: %.2f | quantiles 10/25/50/75/90: %s | Exp(mean) would give %s'%(name,len(u),mu,u.std(),(u<=0).mean(),np.round(np.percentile(u,q),1),np.round(e,1)))
for nm,s in [('all targets',half>0),('half-size >= 11 px',half>=11),('6-11 px',(half>=6)&(half<11)),('< 6 px',half<6)]:
    expfit(uv[s],'u_V  '+nm); expfit(ut[s],'u_Th '+nm)
from scipy.stats import spearmanr
print('  Spearman(u_V,u_Th) over all targets: %.3f'%spearmanr(uv,ut)[0])
w=[]; 
for f in F:
    s=fr==f
    if s.sum()>=5: w.append(spearmanr(uv[s],ut[s])[0])
w=np.array(w); w=w[np.isfinite(w)]
print('  within-frame Spearman(u_V,u_Th) across the targets of a frame (frames with >=5 targets, n=%d): quartiles %s, share >0: %.2f'%(len(w),np.round(np.percentile(w,[25,50,75]),2),(w>0).mean()))
for nm,s in [('morning',np.array([int(f[1:])<=75 for f in fr])),('noon',np.array([76<=int(f[1:])<=158 for f in fr])),('afternoon',np.array([int(f[1:])>=159 for f in fr]))]:
    print('   %s: share of targets with u_Th=0 at their best candidate: %.2f; with u_V<1: %.2f; one-sensor targets (one u>6, other <1): %.2f'%(nm,(ut[s]<=0).mean(),(uv[s]<1).mean(),(((uv[s]>6)&(ut[s]<1))|((ut[s]>6)&(uv[s]<1))).mean()))
print('  cross-band: targets whose strongest u_V and strongest u_Th inside the box are at candidates of different bands: all %.2f, missed %.2f (n missed=%d)'%((bv!=bt).mean(),(bv!=bt)[found==0].mean(),(found==0).sum()))
ms=found==0
print('  missed targets: best-candidate (u_V,u_Th) medians (%.1f, %.1f); max over the box (%.1f, %.1f); missed with max_box u_V>=6 and max_box u_Th>=6: %d; of which best single candidate has both >=6: %d'%(np.median(uv[ms]),np.median(ut[ms]),np.median(mv[ms]),np.median(mt[ms]),((mv>=6)&(mt>=6)&ms).sum(),((uv>=6)&(ut>=6)&ms).sum()))
print('\n== D. fitted a_k of the frame against the value its targets would give (n/sum u over the best candidates of the boxes), frames with >=4 targets')
ra=[];rb=[]
for f in F:
    s=fr==f
    if s.sum()>=4:
        ra.append((D[f]['a'][0],s.sum()/max(uv[s].sum(),1e-9))); rb.append((D[f]['a'][1],s.sum()/max(ut[s].sum(),1e-9)))
ra=np.array(ra); rb=np.array(rb)
print('  a_V fitted: median %.3f; from targets: median %.3f; ratio fitted/targets quartiles %s'%(np.median(ra[:,0]),np.median(ra[:,1]),np.round(np.percentile(ra[:,0]/ra[:,1],[25,50,75]),2)))
print('  a_Th fitted: median %.3f; from targets: median %.3f; ratio quartiles %s'%(np.median(rb[:,0]),np.median(np.minimum(rb[:,1],1)),np.round(np.percentile(rb[:,0]/np.minimum(rb[:,1],1),[25,50,75]),2)))
print('\n== E. objects (founders): number that match a target / number of objects, over the (u_V, u_Th) plane; L = final log-odds')
bins=[0,1,3,6,9,12,99]; tab=np.zeros((6,6,2),int); ctxrows=[]
for f in F:
    d=D[f]; ob=d['ob']; c=d['cand']; U=d['U']; lo=d['lo']
    a,_=evalmines.match(ob[:,:3],T[f]['boxes'])
    # founder candidate of each object
    key={(float(y),float(x),round(float(l),6)):i for i,(y,x,l) in enumerate(zip(c[:,0],c[:,1],lo))}
    for k,(y,x,l,_) in enumerate(ob):
        i=key.get((float(y),float(x),round(float(l),6)))
        if i is None: continue
        iv=np.digitize(U[i,0],bins)-1; it=np.digitize(U[i,1],bins)-1; tab[iv,it,0]+=a[k]>=0; tab[iv,it,1]+=1
        if len(d['a'])>2:
            aS=d['a'][2]; pre=l-(np.log(aS)+(1-aS)*U[i,2]); ctxrows.append((pre,U[i,2],a[k]>=0,l))
print('  rows u_V in [0,1) [1,3) [3,6) [6,9) [9,12) [12,inf); columns u_Th likewise')
for i in range(6): print('   '+'  '.join('%4d/%-5d'%(tab[i,j,0],tab[i,j,1]) for j in range(6)))
C=np.array(ctxrows,float)
print('  context: objects with two-sensor log-odds in [-4,1): share that are targets, by u_S')
s=(C[:,0]>=-4)&(C[:,0]<1)
for lo_,hi_ in [(0,0.5),(0.5,1),(1,1.5),(1.5,2),(2,3),(3,9)]:
    q=s&(C[:,1]>=lo_)&(C[:,1]<hi_); print('    u_S in [%.1f,%.1f): %4d objects, targets %.3f'%(lo_,hi_,q.sum(),C[q,2].mean() if q.any() else 0))
flip_up=((C[:,0]<0)&(C[:,3]>=0)); flip_dn=((C[:,0]>=0)&(C[:,3]<0))
print('  objects moved across 0 by the context: up %d (targets %d), down %d (targets %d)'%(flip_up.sum(),C[flip_up,2].sum(),flip_dn.sum(),C[flip_dn,2].sum()))
