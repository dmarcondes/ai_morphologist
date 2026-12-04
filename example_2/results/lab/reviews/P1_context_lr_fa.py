"""Of the answers promoted by the band prior (variant A of P1_context_lr.py) that find no box: how many lie on a mine site of the
session map (helper's /tmp/revP/map/maps.pkl; sites seen in >=2 frames) that is unboxed in that frame? z = x + i y; map = a z + b."""
import pickle, numpy as np, os, sys, json
from scipy import ndimage as ndi
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from P1_panel import match, L as LAB
RLO,RHI=0.55,1.6
d=pickle.load(open(f'{LAB}/work/tables/cands_final3.pkl','rb')); M=pickle.load(open('/tmp/revP/map/maps.pkl','rb'))
nfr={s:np.bincount(np.concatenate([v for v in M[s]['assign'].values()]),minlength=len(M[s]['sites'])) for s in M}
res=dict(new_hits=0,new_false=0,new_false_reg=0,on_site=0,old_false=0)
for i,x in d.items():
    t=np.load(f'{LAB}/data/{i}/frame_target.npz',allow_pickle=True); tod=json.load(open(f'{LAB}/data/{i}/frame.json'))['time_of_day']
    ob=x['ob']; pts=np.c_[ob[:,0],ob[:,1],ob[:,2]]; ans=pts[pts[:,2]>=0]
    if len(ans)<4: continue
    P=ans[:,:2]; D=np.hypot(*(P[:,None]-P[None]).transpose(2,0,1)); np.fill_diagonal(D,np.inf); d0=np.median(D.min(1))
    mask=np.ones((512,640),bool); mask[np.clip(P[:,0].astype(int),0,511),np.clip(P[:,1].astype(int),0,639)]=False
    dist=ndi.distance_transform_edt(mask)/d0; om=(dist>=RLO)&(dist<=RHI); bon=np.log(om.size/max(om.sum(),1))
    q=pts.copy(); neg=q[:,2]<0; dq=dist[np.clip(q[:,0].astype(int),0,511),np.clip(q[:,1].astype(int),0,639)]; inb=(dq>=RLO)&(dq<=RHI)
    q[neg&inb,2]+=bon; q[neg&~inb,2]=-99
    p,found,used=match(t['boxes'],q,0.0)
    newmask=np.array([not np.any((ans[:,0]==a)&(ans[:,1]==b)) for a,b in p[:,:2]])
    res['new_hits']+=int((newmask&used).sum()); nf=p[newmask&~used]; res['new_false']+=len(nf)
    G=M[tod]['G']
    if i in G and len(nf):
        a,b=G[i]; res['new_false_reg']+=len(nf)
        sites=M[tod]['sites'][nfr[tod]>=2]; zf=(sites-b)/a; at=1/abs(a)   # px per AT
        bz=(t['boxes'][:,1]+t['boxes'][:,3])/2+1j*(t['boxes'][:,0]+t['boxes'][:,2])/2
        for y,xx,_ in nf:
            dd=np.abs(zf-(xx+1j*y)); k=np.argmin(dd)
            if dd[k]<0.5*at and (len(bz)==0 or np.abs(bz-zf[k]).min()>0.5*at): res['on_site']+=1
print(res)
