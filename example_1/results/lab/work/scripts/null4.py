import sys, numpy as np, pickle
sys.path.insert(0,'work/lab')
from tab3 import *; import score
t,areas,sarea=load(); np.save('work/gr_all.npy',t); pickle.dump((areas,sarea),open('work/gr_meta.pkl','wb'))
key=t[:,X['wi']]*4+t[:,X['ii']]
clean=np.isin(t[:,X['wi']],[int(w[1:]) for w in CLEAN]); p=t[:,X['paint']]>0
big=np.nonzero(sarea>=10)[0]; print('strokes area>=10:',len(big))
def run(cells,save=False):
    S=np.zeros(len(t)); alive=np.zeros(len(t),bool); fr=[]
    for kk in np.unique(key):
        m=key==kk; o=t[m]; s,sl,fits=score.score(o,X,cells); pre=s>=-4
        al=np.zeros(len(o),bool); al[pre]=score.merge_octaves(o[pre],s[pre]); S[m]=s; alive[m]=al
        fr.append([fits[(k,L)][j] for k in range(4) for L in cells for j in (0,1)])
    if save: np.save('work/gr_S.npy',np.c_[S,alive]); np.save('work/gr_fits.npy',np.array(fr))
    f=np.array(fr); print('cells',cells,' b med:',np.round(np.median(f[:,1::2],0),2),' N med:',np.median(f[:,0::2],0))
    for th in [-3,-2,-1,0,1,2,3,4,6,8]:
        q=alive&(S>=th); hit=np.unique(t[q&p,X['stroke']]).astype(int)
        print(f' S>={th:3d}: clean/img {(q&clean).sum()/16:7.1f}  painted grains {(q&p).sum():5d} strokes>=10px hit {np.isin(big,hit).mean():.3f} other-unp/img {(q&~p&~clean).sum()/136:7.1f}')
run(('T8','T15','T30'),save=True)
run(('T8','T15','T30','T60'))
run(('T30',))
run(('dyn',))
run(('W',))
