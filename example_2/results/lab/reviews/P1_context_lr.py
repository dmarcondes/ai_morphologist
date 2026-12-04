"""What a full likelihood-ratio spatial prior would give, on the lab's own objects (work/tables/cands_final3.pkl, ob rows [y,x,L,radius]).
Model: mines form a quasi-regular pattern: a mine lies between RLO and RHI times d0 from its nearest neighbour, d0 = the frame's median
nearest-neighbour distance among the answered objects (L>=0). RLO, RHI = 0.55, 1.6 (the 5% and 99% points measured in P1_spacing.py).
Update (one pass, objects with L<0 only): inside the band Omega = {x: dist(x, answers)/d0 in [RLO,RHI]}: L' = L + ln(|frame|/|Omega|)
(exact log-likelihood ratio of the position: uniform on Omega for a mine against uniform on the frame for background); outside: not answered.
Variant B also demotes answered objects farther than RHI*d0 from every other answer by ln(share of frame outside the band) -- reported separately.
Frames with fewer than 4 answers are left as they are. Targets are used only to count errors."""
import pickle, numpy as np, os, sys, json
from scipy import ndimage as ndi
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from P1_panel import match, L as LAB
RLO,RHI=0.55,1.6
d=pickle.load(open(f'{LAB}/work/tables/cands_final3.pkl','rb'))
def count(pts,t):
    b=t['boxes']; at=np.array([str(c).startswith('at') for c in t['classes']])
    p,found,used=match(b,pts,0.0)
    return np.array([((found<0)&~at).sum(),((found<0)&at).sum(),(~used).sum()])
tot={k:np.zeros(3,int) for k in ['base','A','B']}; ses={}; bonus=[]
for i,x in d.items():
    t=np.load(f'{LAB}/data/{i}/frame_target.npz',allow_pickle=True); tod=json.load(open(f'{LAB}/data/{i}/frame.json'))['time_of_day']
    ob=x['ob']; pts=np.c_[ob[:,0],ob[:,1],ob[:,2]]
    base=count(pts,t); A=B=base
    ans=pts[pts[:,2]>=0]
    if len(ans)>=4:
        P=ans[:,:2]; D=np.hypot(*(P[:,None]-P[None]).transpose(2,0,1)); np.fill_diagonal(D,np.inf); nn=D.min(1); d0=np.median(nn)
        mask=np.ones((512,640),bool); mask[np.clip(P[:,0].astype(int),0,511),np.clip(P[:,1].astype(int),0,639)]=False
        dist=ndi.distance_transform_edt(mask)/d0; om=(dist>=RLO)&(dist<=RHI); bon=np.log(om.size/max(om.sum(),1)); bonus.append(bon)
        q=pts.copy(); neg=q[:,2]<0
        dq=dist[np.clip(q[:,0].astype(int),0,511),np.clip(q[:,1].astype(int),0,639)]
        inb=(dq>=RLO)&(dq<=RHI)
        q[neg&inb,2]+=bon; q[neg&~inb,2]=-99
        A=count(q,t)
        q2=q.copy(); iso=np.zeros(len(q),bool)
        idx=np.where(pts[:,2]>=0)[0]; iso[idx]=nn>RHI*d0
        q2[iso,2]+=np.log(max(1-om.mean(),1e-3))-np.log(1.0)-bon  # position likelihood ratio outside the band: mines (almost) never there: use -bon as a mild penalty
        B=count(q2,t)
    for k,v in [('base',base),('A',A),('B',B)]:
        tot[k]+=v; ses.setdefault((tod,k),np.zeros(3,int)); ses[(tod,k)]+=v
print('bonus ln(|frame|/|Omega|): median %.2f nats, IQR %.2f-%.2f'%(np.median(bonus),*np.percentile(bonus,[25,75])))
print('                         AP missed  AT missed  false   sum')
for k,n in [('base','lab objects, threshold 0'),('A','A: band prior, promote only'),('B','B: A + demote isolated answers')]:
    print('%-28s %s %d'%(n,tot[k],tot[k].sum()))
    for s in ['morning','noon','afternoon']: print('      %-10s %s'%(s,ses[(s,k)]))
