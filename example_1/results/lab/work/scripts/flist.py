# flist.py tag smin : list regions outside targets on recent images with score >= smin
import sys, pickle, numpy as np
sys.path.insert(0,'work/lab')
from evalreg import targets
R=pickle.load(open(f'work/grp6_{sys.argv[1]}.pkl','rb')); smin=float(sys.argv[2]); L=[]
for (w,im),rg in R.items():
    if 'recent' not in im: continue
    n,dts=targets(w,im)
    for r in rg:
        if r[2]>=smin and all(dts[k][int(r[0]),int(r[1])]>2.0 for k in range(n)): L.append((r[2],w,im[:3],f'k{r[5]:.0f} s{r[4]:.0f} r{r[3]:.1f} @({r[0]:.0f},{r[1]:.0f})'))
for l in sorted(L,reverse=True): print(f'{l[0]:5.1f}',*l[1:])
