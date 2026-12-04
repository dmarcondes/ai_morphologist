# temp1.py tag tol : for each recent region (targets and false) the best prior region within tol mm in nipple-relative coordinates
import sys, json, pickle, numpy as np
sys.path.insert(0,'work/lab')
from evalreg import targets; from geom import nipple
tag=sys.argv[1]; tol=float(sys.argv[2])
R=pickle.load(open(f'work/grp6_{tag}.pkl','rb'))
def rel(w,im,r):
    px=json.load(open(f'data/{w}/{im}.json'))['pixel_size_mm']; z=np.load(f'work/mask16/{w}_{im}.npz'); nip,side=nipple(z['d']>0,float(z['q']))
    return np.array([r[0]*px-nip[0],(r[1]*px-nip[1])*side])
rows=[]
for wi in range(1,39):
    w=f'w{wi:02d}'
    for v in ['CC','MLO']:
        n,dts=targets(w,v+'_recent'); pri=[(rel(w,v+'_prior',r),r[2]) for r in R[(w,v+'_prior')]]
        for r in R[(w,v+'_recent')]:
            p=rel(w,v+'_recent',r); near=[(s,np.hypot(*(p-q))) for q,s in pri if np.hypot(*(p-q))<=tol]
            ps=max(near)[0] if near else -1
            ist=any(dts[k][int(r[0]),int(r[1])]<=2 for k in range(n))
            rows.append((ist,r[2],ps)); print(w,v,'TARGET' if ist else 'false ',f'recent {r[2]:5.1f}  prior {ps:5.1f}')
rows=np.array(rows)
for nm,m in [('targets',rows[:,0]==1),('false',rows[:,0]==0)]:
    x=rows[m]; print(nm,'n',len(x),'with prior region:',(x[:,2]>=0).sum(),' prior>=recent-1:',(x[:,2]>=x[:,1]-1).sum())
