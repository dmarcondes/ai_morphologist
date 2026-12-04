"""Null law of the regularity test of the spacing law (operators/final/model.py _spacing_unit: cv of the anchors'
nearest-neighbour distances < 0.5). Points uniform in the 512x640 frame; share of configurations that pass, by n.
Also points with a hard core (no two closer than c px), a closer model of independent clutter objects that do not overlap."""
import numpy as np
rng=np.random.default_rng(0); H,W=512,640
def cv(p):
    d=np.hypot(p[:,0][:,None]-p[:,0][None],p[:,1][:,None]-p[:,1][None]); np.fill_diagonal(d,np.inf); nn=d.min(1)
    return nn.std()/nn.mean()
def sample(n,core):
    pts=[]
    while len(pts)<n:
        q=rng.uniform([0,0],[H,W])
        if all(np.hypot(*(q-np.array(x)))>=core for x in pts): pts.append(q)
    return np.array(pts)
print('n  pass(uniform)  pass(core 20px)  pass(core 40px)  median cv uniform')
for n in [4,5,6,8,10,13,16,20,25]:
    r=[]
    for core in [0,20,40]:
        c=np.array([cv(sample(n,core)) for _ in range(2000)]); r.append(((c<0.5).mean(),np.median(c)))
    print('%2d  %.2f  %.2f  %.2f  %.2f'%(n,r[0][0],r[1][0],r[2][0],r[0][1]))
