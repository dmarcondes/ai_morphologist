"""offline: per-frame unsupervised Lehmann mixture over calibrated cue evidences. python3 mix.py ctab.pkl"""
import sys, pickle, numpy as np
sys.path.insert(0,'work/lib'); sys.path.insert(0,'work/scripts'); import evalmines, rules
def unit_exp(r, z, edges=rules.EDGES, nmin=60, k0=25, k1=150):
    """u=-ln p, p = candidate-level null tail probability of z within its scale band: rank/n in the bulk,
    POT-extrapolated above rank k0. Under H0, u ~ Exp(1)."""
    b=np.digitize(r,edges)-1; groups=[]; cur=np.zeros(len(r),bool)
    for j in range(len(edges)-2,-1,-1):
        cur=cur|(b==j)
        if cur.sum()>=nmin: groups.append(cur); cur=np.zeros(len(r),bool)
    if cur.any():
        if groups: groups[-1]=groups[-1]|cur
        else: groups.append(cur)
    u=np.zeros(len(r))
    for g in groups:
        v=z[g]; n=len(v); s=np.sort(v)[::-1]
        rank=n-np.searchsorted(s[::-1],v,side='left')      # number of values >= v
        lnp=np.log(np.maximum(rank,1)/n)
        if n>=k0+8:
            kk=min(k1,n-1); beta=max((s[k0]-s[kk])/np.log(kk/k0),1e-6)
            top=v>s[k0]; lnp[top]=np.log(k0/n)-(v[top]-s[k0])/beta
        u[g]=-lnp
    return u
def em(U, iters=50, pi0=0.03, a0=0.3, prior_n=2.0):
    """U (n,K) unit-exponential under H0. H1: u_k ~ Exp(rate a_k), a_k<=1. returns posterior, params"""
    n,K=U.shape; a=np.full(K,a0); pi=pi0
    for _ in range(iters):
        ll=np.log(a).sum()+((1-a)*U).sum(1)
        r=1/(1+(1-pi)/pi*np.exp(-np.clip(ll,-50,50)))
        # M-step with weak priors (prior_n pseudo-mines with u=1/a0)
        sr=r.sum()+prior_n
        a=np.minimum(sr/((r[:,None]*U).sum(0)+prior_n/a0),1.0)
        pi=np.clip((r.sum()+0.5)/(n+10),1e-4,0.3)
    ll=np.log(a).sum()+((1-a)*U).sum(1)
    return ll+np.log(pi/(1-pi)),a,pi
def run(tab,cols,thrs=(-2,-1,0,1,2,3,5),label=''):
    preds={}; As=[]
    for f,c in tab.items():
        U=np.column_stack([unit_exp(c[:,2],fn(c)) for fn in cols])
        lo,a,pi=em(U); As.append(np.concatenate([a,[pi]]))
        k=rules.nms(c,lo); preds[f]=np.column_stack([c[k,0],c[k,1],lo[k]])
    res=[]
    for th in thrs:
        x=y=z=0
        for f,m in preds.items():
            B,C=rules.targets(f); r=evalmines.count(m,th,B,C); x+=r['ap_miss']; y+=r['at_miss']; z+=r['fa']
        res.append((th,x+y+z,x,y,z))
    print('%-22s'%label+' | '.join('%4.1f:%4d(%3d,%3d,%3d)'%r for r in res))
    return preds,np.array(As)
if __name__=='__main__':
    tab=pickle.load(open(sys.argv[1],'rb'))
    A=lambda c:c[:,3]; C=lambda c:c[:,4]; E=lambda c:c[:,5]; M=lambda c:c[:,6]; T=lambda c:c[:,7]; TA=lambda c:c[:,8]; Rg=lambda c:c[:,9]
    print('thr = posterior log-odds; total(ap_miss,at_miss,fa)')
    run(tab,[A],label='A')
    p,As=run(tab,[A,T],label='A,T'); 
    fid=sorted(tab); blocks=[(0,75,'morn'),(75,158,'noon'),(158,217,'afte')]
    print('   median a_A,a_T,pi by session:',{n:np.round(np.median(As[a:b],0),2).tolist() for a,b,n in blocks})
    run(tab,[A,lambda c:c[:,7]+c[:,8]],label='A,T+TA')
    run(tab,[A,C,T],label='A,C,T')
    run(tab,[A,C,lambda c:c[:,7]+c[:,8]],label='A,C,T+TA')
    run(tab,[A,C,Rg,lambda c:c[:,7]+c[:,8]],label='A,C,Rg,T+TA')
    run(tab,[A,C,E,M,T,TA],label='all6')
    run(tab,[lambda c:2*c[:,3]+c[:,4],lambda c:c[:,7]+c[:,8]],label='2A+C | T+TA')

def resid(y,X):
    """residual of y after robust linear regression on columns X (Huber-like via 2 passes of trimmed LS)"""
    Xd=np.column_stack([np.ones(len(y))]+list(X)); w=np.ones(len(y))
    for _ in range(3):
        b=np.linalg.lstsq(Xd*w[:,None],y*w,rcond=None)[0]; e=y-Xd@b
        s=1.4826*np.median(np.abs(e-np.median(e)))+1e-9; w=np.where(np.abs(e)<2.5*s,1.0,0.0)
    return e
def run2(tab,builder,thrs=(-1,0,1,2,3),label=''):
    preds={}; As=[]
    for f,c in tab.items():
        U=builder(c); lo,a,pi=em(U); As.append(np.concatenate([a,[pi]]))
        k=rules.nms(c,lo); preds[f]=np.column_stack([c[k,0],c[k,1],lo[k]])
    res=[]
    for th in thrs:
        x=y=z=0
        for f,m in preds.items():
            B,C=rules.targets(f); r=evalmines.count(m,th,B,C); x+=r['ap_miss']; y+=r['at_miss']; z+=r['fa']
        res.append((th,x+y+z,x,y,z))
    print('%-26s'%label+' | '.join('%4.1f:%4d(%3d,%3d,%3d)'%r for r in res)+'  med a:'+str(np.round(np.median(np.array(As),0),2).tolist()))
    return preds,np.array(As)
if __name__=='__main__':
    ue=lambda c,z:unit_exp(c[:,2],z)
    def b1(c):
        A=c[:,3]; C=c[:,4]; Th=c[:,7]+c[:,8]; return np.column_stack([ue(c,A),ue(c,resid(C,[A])),ue(c,Th)])
    def b2(c):
        A=c[:,3]; C=c[:,4]; Th=c[:,7]+c[:,8]; return np.column_stack([ue(c,A),ue(c,resid(C,[A])),ue(c,resid(Th,[A,C]))])
    def b3(c):
        A=c[:,3]; C=c[:,4]; Rg=c[:,9]; Th=c[:,7]+c[:,8]; return np.column_stack([ue(c,A),ue(c,resid(C,[A])),ue(c,resid(Rg,[A,C])),ue(c,resid(Th,[A,C,Rg]))])
    def b4(c):
        A=c[:,3]; C=c[:,4]; T=c[:,7]; TA=c[:,8]; return np.column_stack([ue(c,A),ue(c,resid(C,[A])),ue(c,resid(T,[A,C])),ue(c,resid(TA,[A,C,T]))])
    def b5(c):
        A=c[:,3]; C=c[:,4]; E=c[:,5]; M=c[:,6]; T=c[:,7]; TA=c[:,8]
        return np.column_stack([ue(c,A),ue(c,resid(C,[A])),ue(c,resid(E,[A,C])),ue(c,resid(M,[A,C,E])),ue(c,resid(T,[A,C,E,M])),ue(c,resid(TA,[A,C,E,M,T]))])
    def b6(c):
        A=c[:,3]; Th=c[:,7]+c[:,8]; return np.column_stack([ue(c,A),ue(c,resid(Th,[A]))])
    print('--- sequentially decorrelated cues (residual of each cue on the previous ones among the frame candidates)')
    run2(tab,b6,label='A, Th|A')
    run2(tab,b1,label='A, C|A, Th')
    run2(tab,b2,label='A, C|A, Th|A,C')
    run2(tab,b3,label='A, C|A, Rg|.., Th|..')
    run2(tab,b4,label='A, C|A, T|.., TA|..')
    run2(tab,b5,label='all six sequential')
    print('--- union (Bonferroni min-p) of visible detectors, then mixture with thermal')
    def mk(cols,th=lambda c:c[:,7]+c[:,8]):
        def b(c):
            U=np.column_stack([ue(c,c[:,j]) for j in cols]); V=np.maximum(U.max(1)-np.log(len(cols)),0)
            return np.column_stack([V,ue(c,th(c))])
        return b
    run2(tab,mk([3]),label='V=A')
    run2(tab,mk([3,4]),label='V=A|C')
    run2(tab,mk([3,9]),label='V=A|Rg')
    run2(tab,mk([3,4,9]),label='V=A|C|Rg')
    run2(tab,mk([3,4,5,6,9]),label='V=A|C|E|M|Rg')
    def mk2(cols):
        def b(c):
            U=np.column_stack([ue(c,c[:,j]) for j in cols]); V=np.maximum(U.max(1)-np.log(len(cols)),0)
            T=np.column_stack([ue(c,c[:,7]),ue(c,c[:,8])]); Tm=np.maximum(T.max(1)-np.log(2),0)
            return np.column_stack([V,Tm])
        return b
    run2(tab,mk2([3,4,9]),label='V=A|C|Rg, Th=T|TA')
