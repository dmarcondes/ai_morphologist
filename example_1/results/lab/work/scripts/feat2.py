import sys, numpy as np
sys.path.insert(0,'work/lab')
from tab2 import *
t=np.load('work/obj_all.npy'); SA=np.load('work/obj_S.npy'); S=SA[:,0]
clean=np.isin(t[:,X['wi']],[int(w[1:]) for w in CLEAN]); p=t[:,X['paint']]>0
def q(v): return ' '.join(f'{x:6.2f}' for x in np.quantile(v,[.1,.25,.5,.75,.9])) if len(v) else ''
for k in (0,1):
  for lo,hi in ((5,6),(6,7),(7,9),(9,12)):
    base=(t[:,X['oct']]==k)&(t[:,X['T8']]>=lo)&(t[:,X['T8']]<hi)
    print(f'--- oct{k} T8 in [{lo},{hi}): clean n={int((base&clean).sum())} painted n={int((base&p).sum())}')
    for name,v in (('F8',t[:,X['F8']]),('F15',t[:,X['F15']]),('F30',t[:,X['F30']]),('T30-T8',t[:,X['T30']]-t[:,X['T8']]),('len',t[:,X['len']]),('wid',t[:,X['wid']]),('area',t[:,X['area']]),('vol/T30',t[:,X['vol']]/t[:,X['T30']]),('W-T30',t[:,X['W']]-t[:,X['T30']])):
        print(f'   {name:8s} clean {q(v[base&clean])} | painted {q(v[base&p])}')
