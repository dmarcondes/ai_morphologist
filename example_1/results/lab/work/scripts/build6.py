# build6.py : all grains of detector v4 -> work/gr6_all.npy (+paint columns), work/gr6_S.npy [S, alive(octave merge)], work/gr6_meta.pkl
import sys, numpy as np, pickle
sys.path.insert(0,'work/lab')
from tab4 import *; import score
t,areas,sarea=load(); np.save('work/gr6_all.npy',t); pickle.dump((areas,sarea),open('work/gr6_meta.pkl','wb'))
key=t[:,X['wi']]*4+t[:,X['ii']]
S=np.zeros(len(t)); alive=np.zeros(len(t),bool)
for kk in np.unique(key):
    m=key==kk; o=t[m]; s,sl,fits=score.score(o,X); pre=s>=-4
    al=np.zeros(len(o),bool); al[pre]=score.merge_octaves(o[pre],s[pre]); S[m]=s; alive[m]=al
np.save('work/gr6_S.npy',np.c_[S,alive])
clean=np.isin(t[:,X['wi']],[int(w[1:]) for w in CLEAN]); p=t[:,X['paint']]>0
big=np.nonzero(sarea>=10)[0]; print('strokes area>=10:',len(big))
for th in [-3,-1,0,1,3,6]:
    q=alive&(S>=th); hit=np.unique(t[q&p,X['stroke']]).astype(int)
    print(f' S>={th:3d}: clean/img {(q&clean).sum()/16:7.1f}  painted grains {(q&p).sum():5d} strokes>=10px hit {np.isin(big,hit).mean():.3f}')
