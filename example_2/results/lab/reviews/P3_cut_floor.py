"""How much of the error is the cut and how much the ranking?  For each frame, with the lab's own scores (organiser run, round 3):
errors at the lab's threshold 0, at the best single global threshold, and at the best threshold chosen per frame (oracle cut:
the floor of any rule that only decides where to cut each frame's ranked list). Also session-wise global thresholds."""
import numpy as np, os, sys
sys.path.insert(0,'/lab/reviews')
from P3_view import match
L='/lab'
fr=[]
for f in sorted(os.listdir(f'{L}/data')):
    t=np.load(f'{L}/data/{f}/frame_target.npz',allow_pickle=True); boxes=t['boxes']; cls=np.array([str(c)[:2] for c in t['classes']])
    M=np.load(f'{L}/organiser_runs/round_3/outputs/{f}.npz')['mines']
    fr.append((f,boxes,cls,M))
def errs(boxes,cls,M,t):
    ans=M[M[:,2]>=t]; found,used=match(boxes,ans)
    return int(((found<0)&(cls=='ap')).sum()),int(((found<0)&(cls=='at')).sum()),int((used<0).sum())
grid=np.arange(-6,6.01,0.25)
E=np.array([[errs(b,c,M,t) for t in grid] for f,b,c,M in fr])   # frames x thresholds x 3
tot=E.sum(2)
i0=int(np.argmin(np.abs(grid)))
print('lab threshold 0      :',E[:,i0].sum(0),'sum',tot[:,i0].sum())
g=tot.sum(0); ig=int(g.argmin()); print('best global threshold %.2f:'%grid[ig],E[:,ig].sum(0),'sum',g[ig])
ib=tot.argmin(1); best=E[np.arange(len(fr)),ib]
print('oracle cut per frame :',best.sum(0),'sum',best.sum())
sess=np.array([0 if f<='f0075' else (1 if f<='f0158' else 2) for f,_,_,_ in fr])
for s,n in enumerate(('morning','noon','afternoon')):
    m=sess==s; gs=tot[m].sum(0); k=int(gs.argmin())
    print('%-9s lab %s sum %d | best session threshold %.2f: %s sum %d | oracle per frame %s sum %d'%(n,E[m][:,i0].sum(0),tot[m][:,i0].sum(),grid[k],E[m][:,k].sum(0),gs[k],best[m].sum(0),best[m].sum()))
tb=grid[ib]
print('oracle per-frame threshold: quartiles',np.percentile(tb,[10,25,50,75,90]),' frames with oracle errors 0:',int((tot.min(1)==0).sum()),'of',len(fr),'(lab: %d)'%int((tot[:,i0]==0).sum()))
# how the oracle threshold relates to frame-level observables
nb=np.array([len(b) for _,b,_,_ in fr]); 
at=np.array([np.median([max(x[2]-x[0],x[3]-x[1])+1 for x,c in zip(b,cl) if c=='at']) if (cl=='at').any() else np.nan for _,b,cl,_ in fr])
ok=~np.isnan(at)
from scipy.stats import spearmanr
print('rank corr oracle threshold vs frame AT size: %.2f ; vs number of boxes: %.2f'%(spearmanr(tb[ok],at[ok])[0],spearmanr(tb,nb)[0]))
np.save('/tmp/P3/cut_floor_E.npy',E)
