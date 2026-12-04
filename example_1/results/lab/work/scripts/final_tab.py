# final_tab.py [smin=0] : from the cached final pipeline (work/grp7_KsigD.pkl): (1) per target region, the best group within 2 mm
# (score, k particles, threshold s, radius r mm); (2) the groups outside every target on recent images with score >= smin;
# (3) the groups on prior images with score >= smin.
import sys, pickle, numpy as np
sys.path.insert(0,'work/lab')
from evalreg import targets
R=pickle.load(open('work/grp7_KsigD.pkl','rb')); smin=float(sys.argv[1]) if len(sys.argv)>1 else 0.0
print('== targets: best group within 2 mm')
for wi in range(1,39):
    w=f'w{wi:02d}'
    for im in ['CC_recent','MLO_recent']:
        n,dts=targets(w,im)
        for k in range(n):
            rin=[r for r in R[(w,im)] if min(range(n),key=lambda j:dts[j][int(round(r[0])),int(round(r[1]))])==k and dts[k][int(round(r[0])),int(round(r[1]))]<=2.0]
            b=max(rin,key=lambda r:r[2]) if rin else None
            print(w,im[:3],k,f'{b[2]:5.2f} k{b[5]:.0f} s{b[4]:.1f} r{b[3]:.1f} @({b[0]:.0f},{b[1]:.0f})' if b else '  -')
for name,key in (('false groups on recent images','recent'),('groups on prior images','prior')):
    L=[]
    for (w,im),rg in R.items():
        if key not in im: continue
        n,dts=targets(w,im) if key=='recent' else (0,[])
        for r in rg:
            if r[2]>=smin and all(dts[k][int(round(r[0])),int(round(r[1]))]>2.0 for k in range(n)): L.append((r[2],w,im[:3],f'k{r[5]:.0f} s{r[4]:.1f} r{r[3]:.1f} @({r[0]:.0f},{r[1]:.0f})'))
    print('==',name,'with score >=',smin,':',len(L))
    for l in sorted(L,reverse=True): print(f'{l[0]:5.2f}',*l[1:])
