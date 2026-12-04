"""How much of the error is ranking and how much is the cut? Per frame, answer the top-n objects by the lab's final log-odds:
(a) n = number of boxes (oracle count); (b) n = lab's own (L>=0); (c) n = boxes+1, boxes-1. Counts by PROBLEM.md's rule."""
import pickle, numpy as np, sys
sys.path.insert(0,'reviews'); from P2_panel import match
F=pickle.load(open('work/r2/runs/final_r2/full.pkl','rb')); Lb=pickle.load(open('work/r2/runs/final_r2/labels.pkl','rb'))
def count(nfun):
    tot=np.zeros(5,int)
    for f,O in F.items():
        tg=np.load(f'data/{f}/frame_target.npz',allow_pickle=True); b=tg['boxes']; c=[str(z) for z in tg['classes']]
        o=np.argsort(-O['L']); n=nfun(f,O,len(b)); k=o[:max(n,0)]
        tf,pu=match(b,np.column_stack([O['y'][k],O['x'][k],O['L'][k]])); lab=Lb[f][k]
        for j in range(len(b)):
            if tf[j]<0: tot[0 if c[j].startswith('ap') else 1]+=1
        fa=pu<0; tot[2]+=fa.sum(); tot[3]+=(fa&(lab==1)).sum(); tot[4]+=(fa&(lab==0)).sum()
    return tot.tolist()
print('lab (L>=0)            ',count(lambda f,O,nb:(O['L']>=0).sum()))
print('top-n, n = boxes      ',count(lambda f,O,nb:nb))
print('top-n, n = boxes - 1  ',count(lambda f,O,nb:nb-1))
print('top-n, n = boxes + 1  ',count(lambda f,O,nb:nb+1))
# how wrong is the lab's count per frame?
d=np.array([(O['L']>=0).sum()-len(np.load(f'data/{f}/frame_target.npz',allow_pickle=True)['boxes']) for f,O in F.items()])
print('lab answers minus boxes per frame: quantiles 5/25/50/75/95',np.percentile(d,[5,25,50,75,95]),' share exact:',(d==0).mean().round(2),' |d|<=1:',(np.abs(d)<=1).mean().round(2))
print('columns: AP missed, AT missed, answers on no box, of which on unboxed mine, on no mine')
