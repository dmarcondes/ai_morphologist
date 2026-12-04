# temp3.py tag eps tol : recent regions with score>=eps, and prior regions (score>=0) of the same view within tol mm (nipple-relative)
import sys, json, pickle, numpy as np
sys.path.insert(0,'work/lab')
from evalreg import targets; from geom import nipple
tag=sys.argv[1]; eps=float(sys.argv[2]); tol=float(sys.argv[3])
R=pickle.load(open(f'work/grp6_{tag}.pkl','rb'))
def rel(w,im,r):
    px=json.load(open(f'data/{w}/{im}.json'))['pixel_size_mm']; z=np.load(f'work/mask16/{w}_{im}.npz'); nip,side=nipple(z['d']>0,float(z['q']))
    return np.array([r[0]*px-nip[0],(r[1]*px-nip[1])*side])
for wi in range(1,39):
    w=f'w{wi:02d}'
    for v in ['CC','MLO']:
        n,dts=targets(w,v+'_recent'); pri=[(rel(w,v+'_prior',r),r) for r in R[(w,v+'_prior')]]
        for r in R[(w,v+'_recent')]:
            if r[2]<eps: continue
            p=rel(w,v+'_recent',r); near=[(q[2],np.hypot(*(p-pq)),q[5],q[4]) for pq,q in pri if np.hypot(*(p-pq))<=tol]
            ist=any(dts[k][int(r[0]),int(r[1])]<=2 for k in range(n))
            if near: print(w,v,'TARGET' if ist else 'false ',f'recent {r[2]:4.1f} k{r[5]:.0f} s{r[4]:.0f} r{r[3]:.1f} | prior:',' ; '.join(f'{a:4.1f} d{d:4.1f} k{k:.0f} s{s:.0f}' for a,d,k,s in near))
