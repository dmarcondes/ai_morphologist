# per-image object scores (3 cells), save; null survival N0(s): clean-women mean vs all-image median vs priors median
import sys, numpy as np
sys.path.insert(0,'work/lab')
from tab2 import *; import score; from score import merge_octaves
t=np.load('work/obj_all.npy'); S=np.zeros(len(t)); alive=np.zeros(len(t),bool)
key=t[:,X['wi']]*4+t[:,X['ii']]
for kk in np.unique(key):
    m=key==kk; o=t[m]; s,sl,fits=score.score(o); pre=s>=-3
    al=np.zeros(len(o),bool); al[pre]=merge_octaves(o[pre],s[pre]); S[m]=s; alive[m]=al
np.save('work/obj_S.npy',np.c_[S,alive])
clean=np.isin(t[:,X['wi']],[int(w[1:]) for w in CLEAN])
ths=np.arange(-3,12.01,0.5); rows=[]
cnt=np.array([[(alive&(key==kk)&(S>=th)).sum() for th in ths] for kk in np.unique(key)])
isclean=np.array([int(kk//4) in [int(w[1:]) for w in CLEAN] for kk in np.unique(key)]); isprior=np.array([int(kk%4)>=2 for kk in np.unique(key)])
print('s      cleanmean  allmedian  allq25  priormedian  allmean')
for j,th in enumerate(ths):
    print(f'{th:5.1f} {cnt[isclean,j].mean():9.2f} {np.median(cnt[:,j]):9.1f} {np.quantile(cnt[:,j],.25):7.1f} {np.median(cnt[isprior,j]):9.1f} {cnt[:,j].mean():9.2f}')
np.save('work/null_counts.npy',cnt)
