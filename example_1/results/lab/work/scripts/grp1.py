import sys, json, pickle, numpy as np
sys.path.insert(0,'work/lab')
from tab3 import *; from group import *; from evalreg import evaluate
t=np.load('work/gr_all.npy'); SA=np.load('work/gr_S.npy'); S=SA[:,0]; alive=SA[:,1]>0; areas,_=pickle.load(open('work/gr_meta.pkl','rb'))
smin=float(sys.argv[1]) if len(sys.argv)>1 else -3
allreg={}
for wi in range(1,39):
    w=f'w{wi:02d}'
    for ii,im in enumerate(IM):
        m=(t[:,X['wi']]==wi)&(t[:,X['ii']]==ii)&alive&(S>=smin)
        px=json.load(open(f'data/{w}/{im}.json'))['pixel_size_mm']
        rg=regions(t[m][:,:2]*px,S[m],areas[(w,im)])
        allreg[(w,im)]=[(r['cen'][0]/px,r['cen'][1]/px,-r['lp'],r['r'],r['s'],r['k']) for r in rg]
pickle.dump(allreg,open('work/grp1.pkl','wb'))
for eps in (0,2,3,4,6,8,10):
    ans={k:[(y,x,sc) for (y,x,sc,*_) in v if sc>=eps] for k,v in allreg.items() if 'recent' in k[1]}
    e=evaluate(ans,WOMEN)
    print('eps',eps,{k:e[k] for k in ('n_targets','regions_missed','regions_false')},'women missed',len(e['women_missed']),e['women_missed'],'false',len(e['women_false']),
      '| regions on priors:',sum(sum(1 for r in v if r[2]>=eps) for k,v in allreg.items() if 'prior' in k[1]))
