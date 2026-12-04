import numpy as np, glob
from scipy import ndimage as ndi
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
rng=np.random.default_rng(0)
S=[]
for d in sorted(glob.glob('data/f*')):
    lw=np.load(d+'/lwir.npy').astype(float)
    # local range over 5x5 in all channels
    rngc=sum(ndi.maximum_filter(lw[...,c],5)-ndi.minimum_filter(lw[...,c],5) for c in range(3))
    m=rngc<=12
    P=lw[m]
    if len(P)>3000: P=P[rng.choice(len(P),3000,replace=False)]
    S.append(P)
S=np.concatenate(S); np.save('work/lwir_flat_sample.npy',S); print(len(S))
fig,ax=plt.subplots(1,3,figsize=(18,6))
for a,(i,j,n) in zip(ax,[(0,2,'R-B'),(0,1,'R-G'),(1,2,'G-B')]):
    a.scatter(S[:,i],S[:,j],s=1,c=S/255.,alpha=0.3); a.set_title(n); a.set_facecolor('0.5')
plt.savefig('work/fig/pal_scatter.png',dpi=70)
