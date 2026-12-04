# tscores.py tag1 tag2 ... : best region score inside each target (within 2 mm) for each variant; '-' if none
import sys, pickle, numpy as np
sys.path.insert(0,'work/lab')
from evalreg import targets
R={tg:pickle.load(open(f'work/grp6_{tg}.pkl','rb')) for tg in sys.argv[1:]}
for wi in range(1,39):
    w=f'w{wi:02d}'
    for im in ['CC_recent','MLO_recent']:
        n,dts=targets(w,im)
        for k in range(n):
            out=[]
            for tg in sys.argv[1:]:
                rin=[r for r in R[tg][(w,im)] if min(range(n),key=lambda j:dts[j][int(r[0]),int(r[1])])==k and dts[k][int(r[0]),int(r[1])]<=2.0]
                b=max(rin,key=lambda r:r[2]) if rin else None
                out.append(f'{b[2]:5.1f}(k{b[5]:.0f},s{b[4]:.0f},r{b[3]:.0f})' if b else '      -       ')
            print(w,im[:3],k,' | '.join(out))
