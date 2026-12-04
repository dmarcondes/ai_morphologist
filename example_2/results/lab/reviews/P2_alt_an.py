"""Counts for the ungated two-illuminant alternative (reviews/P2_alt_run.py) against the lab's final operator and its
session-gated variants (from /tmp/p2/jsel). False answers split with the lab's session layouts (analysis only)."""
import sys, numpy as np
sys.path.insert(0,'reviews'); sys.path.insert(0,'work/r2/layout'); from P2_panel import match; import layout_tools as lt
fids=[f'f{i:04d}' for i in range(1,218)]; ses=lambda f: 0 if int(f[1:])<=75 else 1 if int(f[1:])<=158 else 2
T={f:np.load(f'data/{f}/frame_target.npz',allow_pickle=True) for f in fids}
def get(f,src):
    if src in ('s0','s1','c0','c1'): return np.load(f'/tmp/p2/jsel/{f}_{src}.npz')['out']
    return np.load(f'/tmp/p2/alt/{f}_{src[-1]}.npz')['out']
def count(choice,t=0.0,split=False):
    tot=np.zeros((3,6),int)
    for f in fids:
        o=get(f,choice(f)); o=o[o[:,2]>=t]; b=T[f]['boxes']; c=[str(z) for z in T[f]['classes']]; tf,pu=match(b,o)
        for j in range(len(b)):
            if tf[j]<0: tot[ses(f),0 if c[j].startswith('ap') else 1]+=1
        fa=o[pu<0]; tot[ses(f),2]+=len(fa)
        if split and len(fa):
            if not lt.registered(f): tot[ses(f),5]+=len(fa)
            else:
                cl=lt.classify_points(f,fa[:,:2]); on=(cl['site']>=0)&~cl['boxed']; tot[ses(f),3]+=on.sum(); tot[ses(f),4]+=(~on).sum()
    return tot
def atfa(choice,target):
    best=None
    for t in np.arange(-1.5,4.01,0.1):
        c=count(choice,t).sum(0)
        if best is None or abs(c[2]-target)<abs(best[2]-target): best=c
    return f'{best[0]}/{best[1]}@{best[2]}'
rules={'final (s0)':lambda f:'s0','cov (c0)':lambda f:'c0','two-phase by session label (s1|s0)':lambda f:'s1' if ses(f)==0 else 's0',
 'cov + two-phase by session label (c1|c0)':lambda f:'c1' if ses(f)==0 else 'c0','ALT ungated, orders sum':lambda f:'alt_s','ALT ungated, orders cov':lambda f:'alt_c'}
for name,ch in rules.items():
    c=count(ch,0,True); s=c.sum(0); mn=min((count(ch,t).sum(0)[:3].sum(),round(t,2)) for t in np.arange(-0.5,2.01,0.25))
    print(f'{name:42s} {s[0]}/{s[1]}/{s[2]} sum {s[:3].sum()} (no-box: {s[3]} unboxed mine, {s[4]} no mine, {s[5]} unreg) | morn {c[0,:3].tolist()} noon {c[1,:3].tolist()} aft {c[2,:3].tolist()} | misses at ~45/90/150 no-box: {atfa(ch,45)}, {atfa(ch,90)}, {atfa(ch,150)} | min total {mn}')
