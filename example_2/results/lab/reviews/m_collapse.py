"""Reviewer M: the per-frame mixture in the frames where it degenerates (a_V=a_Th=1).
Traces EM from the lab's start and from other starts; compares the (penalised) log-likelihood reached;
counts what the operator would answer from each fixed point. Reads work/tables/cands_final3.pkl (lab's candidates).
usage: python3 reviews/m_collapse.py"""
import pickle, sys, importlib.util, numpy as np
sys.path.insert(0,'work/lib'); import evalmines
spec=importlib.util.spec_from_file_location('fm','operators/final/model.py'); m=importlib.util.module_from_spec(spec); sys.modules['fm']=m; spec.loader.exec_module(m)
P=m.PARAMS; D=pickle.load(open('work/tables/cands_final3.pkl','rb'))
def em(U,band,a0,pi0,iters=60,trace=False):
    n,K=U.shape; a=np.full(K,a0); nb=4; pi=np.full(nb,pi0); pn=P['prior_n']; tr=[]
    for it in range(iters):
        ll=np.log(a).sum()+((1-a)*U).sum(1); pr=pi[band]
        r=1/(1+(1-pr)/pr*np.exp(-np.clip(ll,-50,50)))
        a=np.minimum((r.sum()+pn)/((r[:,None]*U).sum(0)+pn/P['a0']),1.0)
        for b in range(nb):
            mm=band==b
            if mm.any(): pi[b]=np.clip((r[mm].sum()+0.5)/(mm.sum()+10),1e-4,0.3)
        tr.append((a.copy(),r.sum()))
    pr=pi[band]; lo=np.log(a).sum()+((1-a)*U).sum(1)+np.log(pr/(1-pr))
    # observed-data log-likelihood relative to the all-background model: sum log(1-pi+pi*LR)
    LL=np.log(1-pr+pr*np.exp(np.clip(np.log(a).sum()+((1-a)*U).sum(1),-50,50))).sum()
    return lo,a,pi,LL,tr
for f in ['f0164','f0191','f0192','f0195','f0196','f0197','f0019','f0141']:
    d=D[f]; U=d['U'][:,:2]; band=d['band']; c=d['cand']
    t=np.load('data/%s/frame_target.npz'%f,allow_pickle=True)
    print(f,'targets',len(t['boxes']),'| mean u on all candidates: V %.2f Th %.2f (Exp(1) would give 1.00)'%(U[:,0].mean(),U[:,1].mean()))
    for a0,pi0 in [(0.3,0.03),(0.3,0.003),(0.1,0.003),(0.1,0.03),(0.05,0.001)]:
        lo,a,pi,LL,tr=em(U,band,a0,pi0)
        ob=m.objects(c,lo,P); r=evalmines.count(ob[:,:3],0.0,t['boxes'],t['classes'])
        print('   start a=%.2f pi=%.3f -> a=[%.2f %.2f] sum(rho) first it %.1f, last %.1f; logLik gain over all-background %.2f; answers %d, missed %d, false %d'%(a0,pi0,a[0],a[1],tr[0][1],tr[-1][1],LL,len(r['kept']),r['ap_miss']+r['at_miss'],r['fa']))
# how often is a=1 a fixed point? start every frame AT the degenerate point a=0.999
stay=0
for f,d in D.items():
    lo,a,pi,LL,tr=em(d['U'][:,:2],d['band'],0.999,0.03)
    stay+= (a>=0.99).all()
print('frames in which EM started at a=0.999 stays degenerate: %d / %d'%(stay,len(D)))
