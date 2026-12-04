"""Selection among the lab's own options by the lab's own objective J (per frame, no target): counts by PROBLEM.md's rule."""
import sys, numpy as np
sys.path.insert(0,'reviews'); from P2_panel import match
fids=[f'f{i:04d}' for i in range(1,218)]; ses=lambda f: 0 if int(f[1:])<=75 else 1 if int(f[1:])<=158 else 2
D={f:{v:dict(np.load(f'/tmp/p2/jsel/{f}_{v}.npz')) for v in ('s0','s1','c0','c1')} for f in fids}
T={f:np.load(f'data/{f}/frame_target.npz',allow_pickle=True) for f in fids}
def count(choice,t=0.0):
    tot=np.zeros((3,3),int)
    for f in fids:
        o=D[f][choice[f]]['out']; k=o[:,2]>=t; b=T[f]['boxes']; c=[str(z) for z in T[f]['classes']]; tf,pu=match(b,o[k])
        for j in range(len(b)):
            if tf[j]<0: tot[ses(f),0 if c[j].startswith('ap') else 1]+=1
        tot[ses(f),2]+=(pu<0).sum()
    return tot
def atfa(choice,target):
    best=None
    for t in np.arange(-1.5,4.01,0.1):
        c=count(choice,t).sum(0)
        if best is None or abs(c[2]-target)<abs(best[2]-target): best=c
    return f'{best[0]}/{best[1]} @FA{best[2]}'
def pick(vs,key='J'): return {f:max(vs,key=lambda v: float(D[f][v][key])) for f in fids}
rules={'final (s0)':{f:'s0' for f in fids},'cov everywhere (c0)':{f:'c0' for f in fids},
 'two-phase forced everywhere (s1)':{f:'s1' for f in fids},
 'two-phase in morning by session label (s1|s0)':{f:('s1' if ses(f)==0 else 's0') for f in fids},
 'cov + two-phase in morning by session label (c1|c0)':{f:('c1' if ses(f)==0 else 'c0') for f in fids},
 'argmax J over {s0,s1}':pick(('s0','s1')),'argmax J over {c0,c1}':pick(('c0','c1')),'argmax J over all four':pick(('s0','s1','c0','c1'))}
for name,ch in rules.items():
    c=count(ch); s=c.sum(0)
    use=[[sum(1 for f in fids if ses(f)==k and ch[f]==v) for v in ('s0','s1','c0','c1')] for k in range(3)]
    print(f'{name:52s} {s[0]:3d}/{s[1]:3d}/{s[2]:3d} sum {s.sum():3d} | morn {c[0].tolist()} noon {c[1].tolist()} aft {c[2].tolist()} | misses at ~45/90/150 FA: {atfa(ch,45)}, {atfa(ch,90)}, {atfa(ch,150)} | frames using s0,s1,c0,c1 by session {use}')
# does J separate? difference J(s1)-J(s0) by session
for k,nm in enumerate(('morning','noon','afternoon')):
    d=np.array([float(D[f]['s1']['J'])-float(D[f]['s0']['J']) for f in fids if ses(f)==k]); d2=np.array([float(D[f]['c1']['J'])-float(D[f]['c0']['J']) for f in fids if ses(f)==k])
    print(nm,'J(two-phase)-J(one-phase): quantiles 10/50/90',np.percentile(d,[10,50,90]).round(1),' share >0:',(d>0).mean().round(2),'| with cov:',np.percentile(d2,[10,50,90]).round(1),(d2>0).mean().round(2))
