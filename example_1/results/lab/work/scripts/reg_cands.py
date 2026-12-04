import sys, numpy as np, json
sys.path.insert(0,'work/lab')
from tab import *; from det3 import COLS
ci={k:i for i,k in enumerate(COLS)}
cd=sys.argv[1] if len(sys.argv)>1 else 'work/cand3'
for w in WOMEN:
    for im in IM[:2]:
        tg=np.load(f'data/{w}/{im}_target.npz'); c=np.load(f'{cd}/{w}_{im}.npz')['c']
        lab,n=ndi.label(tg['region_mask'])
        if n==0: continue
        l=lab[c[:,0].astype(int),c[:,1].astype(int)]
        pm=ndi.binary_dilation(tg['mc_mask'],iterations=3)[c[:,0].astype(int),c[:,1].astype(int)]
        for k in range(1,n+1):
            s=c[l==k]; p=pm[l==k]; o=np.argsort(-s[:,ci['u']])[:14]
            print(w,im,f'reg{k}: n(u>=5)={int((s[:,ci["u"]]>=5).sum())} n(u>=8)={int((s[:,ci["u"]]>=8).sum())} top:',' '.join(f"{s[i,ci['u']]:.0f}{'p' if p[i] else ''}/o{int(s[i,ci['oct']])}" for i in o))
