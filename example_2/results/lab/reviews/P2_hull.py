"""Extent of the pattern as evidence: is an object inside the convex hull of the frame's anchors (dilated by delta*d0)?
Mine (non-anchor): inside with probability p_in (from the other two sessions' labelled objects); background: inside with the
share f_in of the frame's own objects that are inside (target-free). e_hull = ln(p_in/f_in) or ln((1-p_in)/(1-f_in)). Diagnostic."""
import pickle, numpy as np, sys
sys.path.insert(0,'reviews'); from P2_panel import match
F=pickle.load(open('work/r2/runs/final_r2/full.pkl','rb')); Lb=pickle.load(open('work/r2/runs/final_r2/labels.pkl','rb')); G=pickle.load(open('/tmp/p2/pattern/part2.pkl','rb'))
ses=lambda f: 0 if int(f[1:])<=75 else 1 if int(f[1:])<=158 else 2
def count(score,t=0.0):
    tot=np.zeros((3,5),int)
    for f,O in F.items():
        tg=np.load(f'data/{f}/frame_target.npz',allow_pickle=True); b=tg['boxes']; c=[str(z) for z in tg['classes']]
        s=score[f]; k=s>=t; tf,pu=match(b,np.column_stack([O['y'][k],O['x'][k],s[k]])); lab=Lb[f][k]
        for j in range(len(b)):
            if tf[j]<0: tot[ses(f),0 if c[j].startswith('ap') else 1]+=1
        fa=pu<0; tot[ses(f),2]+=fa.sum(); tot[ses(f),3]+=(fa&(lab==1)).sum(); tot[ses(f),4]+=(fa&(lab==0)).sum()
    return tot
base={f:O['L'] for f,O in F.items()}
def best(sc): return min((count(sc,t).sum(0)[:3].sum(),round(t,2),count(sc,t).sum(0).tolist()) for t in np.arange(-1,3.01,0.25))
print('lab L: t=0',count(base).sum(0).tolist(),'by session',count(base)[:,:3].tolist(),'| best',best(base))
for delta in (0.0,0.25,0.5):
    for mineset,nm in (((2,1),'mines boxed or not'),((2,),'boxed only')):
        sc={}
        for h in range(3):
            num=0;den=0
            for f in G:
                if ses(f)==h or G[f] is None or G[f].get('hull') is None: continue
                na=(F[f]['L_sensor']<0)&(F[f]['L_sensor']>=-6)&np.isin(Lb[f],mineset); num+=(G[f]['hull'][na]<=delta).sum(); den+=na.sum()
            p_in=num/den
            for f,O in F.items():
                if ses(f)!=h: continue
                if f not in G or G[f] is None or G[f].get('hull') is None: sc[f]=O['L']; continue
                ins=G[f]['hull']<=delta; f_in=np.clip(ins.mean(),0.01,0.99); e=np.where(ins,np.log(p_in/f_in),np.log((1-p_in)/(1-f_in)))
                sc[f]=O['L']+np.where(O['L_sensor']<0,e,0.0)
            if h==0: pm=p_in
        c=count(sc)
        print(f'delta {delta} ({nm}): p_in(held-out morning)={pm:.2f} | t=0 {c.sum(0).tolist()} by session {c[:,:3].tolist()} | best {best(sc)}')
print('columns: AP missed, AT missed, answers on no box, of which on unboxed mine, on no mine')
