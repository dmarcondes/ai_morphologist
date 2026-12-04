import sys; sys.path.insert(0,'/lab/reviews')
from S1_C_common import *
from scipy.spatial import cKDTree
Sd={r['frame']:float(r['s']) for r in csv.DictReader(open('/tmp/S1/C_scale.tsv'),delimiter='\t')}
F={fid:load(fid) for fid in IDS}
# target-free scale: median NN distance among confident answers / 3.1 ; frames with <3 confident answers: global median of the estimate
Shat={}
for fid in IDS:
    b,c,m,th=F[fid]; A=m[m[:,2]>=0]
    if len(A)>=3: Shat[fid]=float(np.median(cKDTree(A[:,:2]).query(A[:,:2],2)[0][:,1]))/3.1
glob=np.median(list(Shat.values())); nfb=len(IDS)-len(Shat)
for fid in IDS: Shat.setdefault(fid,glob)
st=np.array([Sd[f] for f in IDS]); sh=np.array([Shat[f] for f in IDS]); r=sh/st
print('shat fallback frames',nfb,'ratio shat/s pct 5/25/50/75/95',np.percentile(r,[5,25,50,75,95]).round(2),
      'corr log',np.corrcoef(np.log(st),np.log(sh))[0,1].round(3), 'within 25%',np.mean(abs(r-1)<.25).round(2))
def rule(m,s,dlo,dhi,L0):
    A=m[m[:,2]>=0]
    if len(A)==0: return A
    C=m[(m[:,2]>=L0)&(m[:,2]<0)]; C=C[np.argsort(-C[:,2])]
    d=cKDTree(A[:,:2]).query(C[:,:2])[0] if len(C) else np.zeros(0)
    keep=list(A)
    for ci,di in zip(C,d):
        if not (dlo*s<=di<=dhi*s): continue
        K=np.array(keep)
        if np.min(np.hypot(K[:,0]-ci[0],K[:,1]-ci[1]))<1.0*s: continue
        keep.append(ci)
    return np.array(keep)
def evalr(S,dlo,dhi,L0):
    e=np.zeros(3,int); add=0
    for fid in IDS:
        b,c,m,th=F[fid]
        A=rule(m,S[fid],dlo,dhi,L0) if L0 is not None else m[m[:,2]>=0]
        add+=len(A)-(m[:,2]>=0).sum()
        e+=errors(A[:,:2],A[:,2],b,c)
    return e,add
out=open('/tmp/S1/C_rule_grid.tsv','w'); out.write('scale\tL0\tdlo\tdhi\tap_missed\tat_missed\tfalse\ttotal\tadded\n')
for name,S in [('target_s',Sd),('shat',Shat)]:
    e,a=evalr(S,0,0,None); print(name,'baseline',e,e.sum()); out.write(f'{name}\tbase\t-\t-\t'+'\t'.join(map(str,e))+f'\t{e.sum()}\t0\n')
    for L0 in [-1,-2,-3,-4]:
        for dlo,dhi in [(1.2,4.5),(1.2,6),(0,6)]:
            e,a=evalr(S,dlo,dhi,L0); print(name,L0,dlo,dhi,e,e.sum(),'added',a)
            out.write(f'{name}\t{L0}\t{dlo}\t{dhi}\t'+'\t'.join(map(str,e))+f'\t{e.sum()}\t{a}\n')
