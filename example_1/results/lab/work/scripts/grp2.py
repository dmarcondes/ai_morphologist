import sys, json, pickle, numpy as np
sys.path.insert(0,'work/lab')
from tab3 import *; from evalreg import targets
t=np.load('work/gr_all.npy'); SA=np.load('work/gr_S.npy'); S=SA[:,0]; alive=SA[:,1]>0
allreg=pickle.load(open(sys.argv[1] if len(sys.argv)>1 else 'work/grp1.pkl','rb'))
ths=(-3,-2,-1,0,1,2,3,4.5,6)
print('TARGETS: w im k | n objects inside by S>=',ths,'| best region score inside (k,s,r)')
for wi in range(1,39):
    w=f'w{wi:02d}'
    for ii,im in enumerate(IM[:2]):
        n,dts=targets(w,im); m=(t[:,X['wi']]==wi)&(t[:,X['ii']]==ii)&alive; o=t[m]; s=S[m]
        rg=allreg[(w,im)]
        for k in range(n):
            ins=dts[k][o[:,0].astype(int),o[:,1].astype(int)]<=0
            rin=[r for r in rg if dts[k][int(r[0]),int(r[1])]<=2.0]
            b=max(rin,key=lambda r:r[2]) if rin else None
            print(w,im[:3],k,'|',' '.join(f'{int((ins&(s>=th)).sum()):3d}' for th in ths),'|',f'{b[2]:.1f} (k={b[5]:.0f},s={b[4]},r={b[3]}) nreg_in={len(rin)}' if b else 'none')
        out=[r for r in rg if all(dts[k][int(r[0]),int(r[1])]>2.0 for k in range(n))]
        if out:
            print('   outside:',' ; '.join(f'{r[2]:.1f}(k={r[5]:.0f},s={r[4]},r={r[3]})@({r[0]:.0f},{r[1]:.0f})' for r in sorted(out,key=lambda r:-r[2])[:6]))
