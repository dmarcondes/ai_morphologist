# tv1.py tag : two-view probe. nipple distance of every recent region (score>=0) in CC and MLO; pairs with |delta| ; targets flagged
import sys, json, pickle, numpy as np
sys.path.insert(0,'work/lab')
from evalreg import targets; from geom import nipple
tag=sys.argv[1]; R=pickle.load(open(f'work/grp6_{tag}.pkl','rb'))
def nd(w,im,y,x):
    px=json.load(open(f'data/{w}/{im}.json'))['pixel_size_mm']; z=np.load(f'work/mask16/{w}_{im}.npz'); nip,side=nipple(z['d']>0,float(z['q']))
    return float(np.hypot(y*px-nip[0],x*px-nip[1]))
print('target regions: nipple distance CC vs MLO (centroids of region_mask components)')
from scipy import ndimage as ndi
for wi in range(1,39):
    w=f'w{wi:02d}'; T={}
    for v in ('CC','MLO'):
        rm=np.load(f'data/{w}/{v}_recent_target.npz')['region_mask']; lab,n=ndi.label(rm)
        T[v]=[nd(w,v+'_recent',*c) for c in ndi.center_of_mass(rm,lab,range(1,n+1))]
    if T['CC'] or T['MLO']: print(' ',w,'CC',np.round(T['CC'],1),'MLO',np.round(T['MLO'],1))
print('regions (score>=0): view score nippledist T/f')
for wi in range(1,39):
    w=f'w{wi:02d}'; L=[]
    for v in ('CC','MLO'):
        n,dts=targets(w,v+'_recent')
        for r in R[(w,v+'_recent')]:
            ist=any(dts[k][int(r[0]),int(r[1])]<=2 for k in range(n))
            L.append(f"{v}:{r[2]:.1f}@{nd(w,v+'_recent',r[0],r[1]):.0f}{'T' if ist else 'f'}")
    if L: print(' ',w,' '.join(L))
