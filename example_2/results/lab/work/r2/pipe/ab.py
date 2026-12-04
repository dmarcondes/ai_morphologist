"""A/B between the round-1 chain and the round-2 pieces, on the cached peak tables (cache o3).
variants: law = r1 | m3A (round-2 list law, weights 1) ; unit = cand (r1 mixture on candidates, r1 object rule)"""
import sys, pickle, numpy as np
sys.path.insert(0,'work/r2/pipe'); import m3, run3
B=m3.B
C=pickle.load(open('work/r2/cache/o3.pkl','rb')); P=C['P']
def r1_law(v, z, P):
    vs=np.sort(v)[::-1]; n=len(vs); k0=P['k0']; k1=int(min(P['k1_max'],max(k0+15,round(P['tail_frac']*n)))) if False else int(min(150,max(k0+15,round(0.3*n))))
    rank=n-np.searchsorted(vs[::-1],z,side='left'); lnN=np.log(np.clip(rank,1,n))
    if n>k1+5:
        beta=max((vs[k0]-vs[k1])/np.log(k1/k0),1e-6); top=z>vs[k0]; lnN[top]=np.log(k0)-(z[top]-vs[k0])/beta
    return np.maximum(np.log(n)-lnN,0)
def cand_U(O, law):
    T=O['pk']; K=O['K']; U=np.zeros((len(T),K))
    for b in range(4):
        inb=T[:,4]==b
        for k in range(K):
            sel=inb&(T[:,3]==k)
            if sel.sum()<5: continue
            if law=='r1': U[inb,k]=r1_law(T[sel,5+k],T[inb,5+k],P)
            else: U[inb,k]=m3.apply_law(m3.fit_law(T[sel,5+k],np.ones(sel.sum()),P),T[inb,5+k])
    return U
def run(law, mix='r1'):
    res={}
    for f,O in C['objs'].items():
        T=O['pk']; U=cand_U(O,law); band=T[:,4].astype(int)
        lo,a,pi=B.mixture(U,band,B.PARAMS)
        ob=B.objects(T[:,:3],lo,B.PARAMS)
        res[f]=dict(y=ob[:,0],x=ob[:,1],L=ob[:,2],U=np.zeros((len(ob),2)),par=dict(a=a,q=np.ones((4,2))))
    txt,_,_=run3.evaluate(res,full=False); print('law=%s unit=candidates r1-mixture r1-objects (no context)\n'%law+txt)
run('r1'); run('m3A')
