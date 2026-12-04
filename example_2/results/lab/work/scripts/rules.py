"""offline evaluation of combination rules on candidate tables. python3 rules.py ctab.pkl"""
import sys, pickle, numpy as np, glob, os, json
sys.path.insert(0,'work/lib'); import evalmines
EDGES=[0,3.5,7.0,13.5,99]
def pot(v,k0=25,k1=150):
    s=np.sort(v)[::-1]; n=len(s)
    if n<k0+8: return None
    k1=min(k1,n-1); beta=max((s[k0]-s[k1])/np.log(k1/k0),1e-6)
    return np.log(k0)-(v-s[k0])/beta
def band_scores(r,stat,edges=EDGES,nmin=60,k0=25,k1=150):
    """per-band POT with merging of sparse bands (largest first); returns log10 NFA"""
    b=np.digitize(r,edges)-1; groups=[]; cur=np.zeros(len(r),bool)
    for j in range(len(edges)-2,-1,-1):
        cur=cur|(b==j)
        if cur.sum()>=nmin: groups.append(cur); cur=np.zeros(len(r),bool)
    if cur.any():
        if groups: groups[-1]=groups[-1]|cur
        else: groups.append(cur)
    out=np.zeros(len(r))
    for g in groups:
        ln=pot(stat[g],k0,k1); out[g]=(ln+np.log(len(groups)))/np.log(10) if ln is not None else 0.0
    return out
def nms(c,score):
    o=np.argsort(-score); keep=[]
    for i in o:
        if keep:
            K=c[keep]; d2=(c[i,0]-K[:,0])**2+(c[i,1]-K[:,1])**2
            if (d2<np.maximum(c[i,2],K[:,2])**2).any(): continue
        keep.append(i)
    return np.array(keep,int)
_T={}
def targets(f):
    if f not in _T: t=np.load('data/%s/frame_target.npz'%f,allow_pickle=True); _T[f]=(t['boxes'],t['classes'])
    return _T[f]
def evaluate(tab,stat_fn,thrs=(-0.5,0,0.5,1,1.5,2,3),label='',verbose=True,**kw):
    preds={}
    for f,c in tab.items():
        st=stat_fn(c); sc=-band_scores(c[:,2],st,**kw); k=nms(c,sc); preds[f]=np.column_stack([c[k,0],c[k,1],sc[k]])
    res=[]
    for th in thrs:
        a=b=fa=0
        for f,m in preds.items():
            B,C=targets(f); r=evalmines.count(m,th,B,C); a+=r['ap_miss']; b+=r['at_miss']; fa+=r['fa']
        res.append((th,a+b+fa,a,b,fa))
    if verbose: print('%-28s'%label+' | '.join('%4.1f:%4d(%3d,%3d,%3d)'%r for r in res))
    return preds,res
if __name__=='__main__':
    tab=pickle.load(open(sys.argv[1],'rb'))
    E=lambda c:c[:,3:9]   # A,C,E,M,T,TA
    print('rule                        thr:total(ap_miss,at_miss,fa)')
    evaluate(tab,lambda c:E(c).sum(1),label='sum6')
    evaluate(tab,lambda c:c[:,3],label='A')
    evaluate(tab,lambda c:c[:,3]+c[:,7]+c[:,8],label='A+T+TA')
    evaluate(tab,lambda c:c[:,3]+c[:,4],label='A+C')
    evaluate(tab,lambda c:c[:,3]+c[:,4]+c[:,7]+c[:,8],label='A+C+T+TA')
    evaluate(tab,lambda c:2*c[:,3]+c[:,4]+c[:,7]+c[:,8],label='2A+C+T+TA')
    def decor(c,idx=(3,4,5,6,7,8)):
        Z=c[:,list(idx)]; S=np.cov(Z.T)+1e-3*np.eye(len(idx)); w=np.linalg.solve(S,np.ones(len(idx))); w=np.maximum(w,0); return Z@w
    evaluate(tab,decor,label='decorrelated sum6')
    evaluate(tab,lambda c:decor(c,(3,4,7,8)),label='decorrelated A,C,T,TA')
    if next(iter(tab.values())).shape[1]>9:
        evaluate(tab,lambda c:c[:,9],label='Rg')
        evaluate(tab,lambda c:c[:,3]+c[:,9],label='A+Rg')
        evaluate(tab,lambda c:c[:,3]+c[:,9]+c[:,7]+c[:,8],label='A+Rg+T+TA')
        evaluate(tab,lambda c:c[:,3]+c[:,4]+c[:,9]+c[:,7]+c[:,8],label='A+C+Rg+T+TA')
