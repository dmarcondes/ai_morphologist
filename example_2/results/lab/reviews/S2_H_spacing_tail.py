"""Reviewer S round 2: how far from its nearest boxed neighbour does a box ever lie, in units of the frame's
median nearest-neighbour distance (frames with at least 5 boxes)? Boxes only."""
import numpy as np
D='/lab'; R=[]
for i in range(1,218):
    b=np.load(f'{D}/data/f{i:04d}/frame_target.npz',allow_pickle=True)['boxes'].astype(float)
    if len(b)<5: continue
    c=np.c_[(b[:,0]+b[:,2])/2,(b[:,1]+b[:,3])/2]; d=np.hypot(*(c[:,None]-c[None]).transpose(2,0,1)); np.fill_diagonal(d,1e9)
    nn=d.min(1); R+=list(nn/np.median(nn))
R=np.array(R); print('boxes',len(R),'rho percentiles 50 95 99 99.9 max:',np.round(np.percentile(R,[50,95,99,99.9,100]),2),'share >2: %.4f  >3: %.4f'%((R>2).mean(),(R>3).mean()))
