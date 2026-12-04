"""Nearest-neighbour law of the mines in the frame's own unit, from the boxes alone: rho = NN distance of a box centre / median NN distance
of the frame's boxes (frames with >= 4 boxes). Also the pattern's own unit against the mine size: d0 / (median AT box size - 4)."""
import numpy as np, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from P1_panel import L
R=[]; U=[]
for i in sorted(os.listdir(f'{L}/data')):
    t=np.load(f'{L}/data/{i}/frame_target.npz',allow_pickle=True); b=t['boxes']
    if len(b)<4: continue
    P=np.c_[(b[:,0]+b[:,2])/2,(b[:,1]+b[:,3])/2]; D=np.hypot(*(P[:,None]-P[None]).transpose(2,0,1)); np.fill_diagonal(D,np.inf); nn=D.min(1); d0=np.median(nn)
    R+=list(nn/d0)
    at=np.array([str(c).startswith('at') for c in t['classes']])
    if at.any(): U.append(d0/(np.median(np.sqrt((b[at,2]-b[at,0]+1)*(b[at,3]-b[at,1]+1)))-4))
R=np.array(R); U=np.array(U)
print('boxes in frames with >=4 boxes: %d ; rho quantiles 1/5/25/50/75/95/99: %s'%(len(R),np.round(np.percentile(R,[1,5,25,50,75,95,99]),2)))
print('share of boxes with rho in [0.55,1.6]: %.3f'%((R>=0.55)&(R<=1.6)).mean())
print('d0/(AT size - 4 px): median %.2f, IQR %.2f-%.2f, 5-95%% %.2f-%.2f (n=%d frames)'%(np.median(U),*np.percentile(U,[25,75,5,95]),len(U)))
