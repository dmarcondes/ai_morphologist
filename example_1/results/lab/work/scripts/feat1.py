import sys, numpy as np
sys.path.insert(0,'work/lab')
from tab import *; from det3 import COLS
T=load(); n=len(COLS); ci={k:i for i,k in enumerate(COLS)}
wi=T[:,n].astype(int); paint=T[:,n+2]>0
clean=np.isin(wi,[WOMEN.index(w) for w in CLEAN])
u=T[:,ci['u']]; c=T[:,ci['c']]; d=T[:,ci['dhalf']]; el=T[:,ci['elong']]; sh=T[:,ci['sharp']]; oc=T[:,ci['oct']]
print('N cand',len(T),'paint',paint.sum(),'clean',clean.sum())
for name,s in (('PAINT',paint&(u>=5)),('CLEAN',clean&(u>=5))):
    print(name,'u>=5 n=',s.sum())
    cb=[0,5,8,12,18,27,40,60,1e9]; db=[0,0.15,0.2,0.25,0.3,0.4,0.5,0.7,1.0,9]
    H=np.histogram2d(c[s],d[s],bins=[cb,db])[0].astype(int)
    print('   c\\d(mm) '+' '.join(f'{x:>5}' for x in db[1:]))
    for i in range(len(cb)-1): print(f'   c<{cb[i+1]:<6g}',' '.join(f'{v:5d}' for v in H[i]))
for name,s in (('PAINT',paint&(u>=5)),('CLEAN',clean&(u>=5))):
    print(name,'quantiles 10/25/50/75/90: elong',np.quantile(el[s],[.1,.25,.5,.75,.9]).round(2),'sharp',np.quantile(sh[s],[.1,.25,.5,.75,.9]).round(3),'c',np.quantile(c[s],[.1,.25,.5,.75,.9]).round(1),'d',np.quantile(d[s],[.1,.25,.5,.75,.9]).round(2))
    for o in (0,1,2): print('   oct',o,'n',(s&(oc==o)).sum(),'sharp med',np.median(sh[s&(oc==o)]).round(3),'c med',np.median(c[s&(oc==o)]).round(1),'elong med',np.median(el[s&(oc==o)]).round(2))
