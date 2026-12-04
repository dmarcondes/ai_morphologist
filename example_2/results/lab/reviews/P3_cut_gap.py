"""Exploratory: label-free per-frame cuts on the lab's own scores. Rule G(W): among the gaps between consecutive sorted scores whose
upper end is >= -W and lower end <= +W, cut at the largest (answer everything above); if none, cut at 0.  All W reported; nothing chosen."""
import numpy as np, os, sys
sys.path.insert(0,'/lab/reviews')
from P3_view import match
L='/lab'
def errs(boxes,cls,M,t):
    ans=M[M[:,2]>=t]; found,used=match(boxes,ans)
    return np.array([int(((found<0)&(cls=='ap')).sum()),int(((found<0)&(cls=='at')).sum()),int((used<0).sum())])
fr=[]
for f in sorted(os.listdir(f'{L}/data')):
    t=np.load(f'{L}/data/{f}/frame_target.npz',allow_pickle=True)
    fr.append((f,t['boxes'],np.array([str(c)[:2] for c in t['classes']]),np.load(f'{L}/organiser_runs/round_3/outputs/{f}.npz')['mines']))
sess=np.array([0 if f<='f0075' else (1 if f<='f0158' else 2) for f,_,_,_ in fr])
def gapcut(M,W):
    s=np.sort(M[:,2])[::-1]
    up=s[:-1]; lo=s[1:]; ok=(up>=-W)&(lo<=W)
    if not ok.any(): return 0.0
    g=np.where(ok,up-lo,-1); i=int(g.argmax()); return (up[i]+lo[i])/2
print('lab (threshold 0):',sum(errs(b,c,M,0.0) for _,b,c,M in fr))
for W in (1,1.5,2,3,4):
    cuts=np.array([gapcut(M,W) for _,_,_,M in fr]); E=np.array([errs(b,c,M,t) for (_,b,c,M),t in zip(fr,cuts)])
    print('G(%.1f): %s sum %d | by session %s | cut quartiles %s'%(W,E.sum(0),E.sum(),[int(E[sess==s].sum()) for s in range(3)],np.percentile(cuts,[25,50,75]).round(2)))
