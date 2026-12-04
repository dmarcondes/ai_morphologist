# grp6.py tag absorb local dmin : regions for all images with detector v4 -> work/grp6_<tag>.pkl ; evaluation at several eps
import sys, json, pickle, numpy as np
sys.path.insert(0,'work/lab')
from tab4 import *; import group2, pipe; from evalreg import evaluate
tag=sys.argv[1]; absorb=sys.argv[2]; local=sys.argv[3]=='1'; dmin=float(sys.argv[4])
if len(sys.argv)>5 and sys.argv[5]=='fine':
    group2.RADII=(1.0,1.4,2.0,3.0,4.5,7.0,10.0); group2.THS=(-3.0,-2.0,-1.0,0.0,1.0,2.0,3.0,4.5,6.0,9.0,13.0)
t=np.load('work/gr6_all.npy')
allreg={}; SA=np.zeros((len(t),2))
for wi in range(1,39):
    w=f'w{wi:02d}'
    for ii,im in enumerate(IM):
        m=np.nonzero((t[:,X['wi']]==wi)&(t[:,X['ii']]==ii))[0]; o=t[m]
        S,alive,_=pipe.particles(o,X,absorb); SA[m,0]=S; SA[m,1]=alive
        px=json.load(open(f'data/{w}/{im}.json'))['pixel_size_mm']
        z=np.load(f'work/mask16/{w}_{im}.npz'); Z=z['d']>=dmin; q=float(z['q'])
        g=alive&(S>=-3)&(o[:,X['dskin']]>=dmin)
        rg=group2.regions(o[g][:,:2]*px,S[g],Z,q,local=local)
        allreg[(w,im)]=[(r['cen'][0]/px,r['cen'][1]/px,-r['lp'],r['r'],r['s'],r['k']) for r in rg]
pickle.dump(allreg,open(f'work/grp6_{tag}.pkl','wb')); np.save(f'work/gr6_SA_{tag}.npy',SA)
for eps in (0,1,2,3,4,6,8,10):
    ans={k:[(y,x,sc) for (y,x,sc,*_) in v if sc>=eps] for k,v in allreg.items() if 'recent' in k[1]}
    e=evaluate(ans,WOMEN)
    print(tag,'eps',eps,'missed',e['regions_missed'],'false',e['regions_false'],'women missed',len(e['women_missed']),e['women_missed'],'false',len(e['women_false']),
      '| regions on priors:',sum(sum(1 for r in v if r[2]>=eps) for k,v in allreg.items() if 'prior' in k[1]))
