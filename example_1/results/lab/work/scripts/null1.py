import sys, numpy as np
sys.path.insert(0,'work/lab')
from tab2 import *
t=load(); np.save('work/obj_all.npy',t)
clean=np.isin(t[:,X['wi']],[int(w[1:]) for w in CLEAN]); p=t[:,X['paint']]>0
ths=[3,4,5,6,7,8,10,12,15,20]
for k in range(3):
    for L in ('T8','T15','T30'):
        v=t[:,X[L]]; ok=t[:,X['oct']]==k
        nc=[(v[ok&clean]>=h).sum()/16 for h in ths]
        npnt=[(v[ok&p]>=h).sum() for h in ths]
        nun=[(v[ok&~p&~clean]>=h).sum()/136 for h in ths]
        print(f'oct{k} {L}: clean/img', ' '.join(f'{x:7.1f}' for x in nc)); print(f'          painted tot', ' '.join(f'{x:7d}' for x in npnt)); print(f'      other unp/img ', ' '.join(f'{x:7.1f}' for x in nun))
print('thresholds',ths)
