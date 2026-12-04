import sys, numpy as np
sys.path.insert(0,'work/lab')
from tab2 import *; import score; from score import merge_octaves
t=np.load('work/obj_all.npy')
clean=np.isin(t[:,X['wi']],[int(w[1:]) for w in CLEAN]); p=t[:,X['paint']]>0
def run(cells,save=False):
    score.TL=cells
    S=np.zeros(len(t)); alive=np.zeros(len(t),bool); fitrows=[]
    for wi in range(1,39):
        for ii in range(4):
            m=(t[:,X['wi']]==wi)&(t[:,X['ii']]==ii); o=t[m]
            s,sl,fits=score.score(o); pre=s>=-3
            al=np.zeros(len(o),bool); al[pre]=merge_octaves(o[pre],s[pre])
            S[m]=s; alive[m]=al; fitrows.append([wi,ii]+[fits[(k,L)][j] for k in range(3) for L in cells for j in (0,1)])
    if save: np.save('work/obj_S.npy',np.c_[S,alive]); np.save('work/obj_fits.npy',np.array(fitrows))
    f=np.array(fitrows); print('cells',cells); print(' b medians per cell (oct x L):',np.round(np.median(f[:,3::2],0),2))
    for th in [-2,-1,0,1,2,3,4,6,8,10]:
        q=alive&(S>=th)
        print(f' S>={th:3d}: clean/img {(q&clean).sum()/16:7.1f}  painted {(q&p).sum():5d}  other-unpainted/img {(q&~p&~clean).sum()/136:7.1f}')
run(('T8','T15','T30'))
run(('T8a16', 'T15a16', 'T30a16'))
run(('T8', 'T15', 'T30', 'T8a16', 'T15a16', 'T30a16', 'T8a32', 'T15a32', 'T30a32'),save=True)
