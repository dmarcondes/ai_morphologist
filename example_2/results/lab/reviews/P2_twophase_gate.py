"""A gate for 'two illuminants' taken from the lab's own model of them (an illumination edge is a step along ONE vector e in log
colour): at the frame's strongest edges, how chromatic and how collinear are the log-colour steps?  Per frame:
 chrom = median over the top 2% edge pixels of |chromatic part of the step| / |step|;  coll = share of the first eigenvalue of the
 scatter of the chromatic parts (2-D plane orthogonal to grey);  gate statistic G = chrom * coll.   No colour is named (no 'blue').
Printed by session, and again after a recolouring (channels permuted, x0.9 contrast, mean moved to green) as in the lab's test."""
import numpy as np
from scipy.ndimage import gaussian_filter as G
def stat(rgb):
    X=np.log1p(rgb.astype(float)/16); gy=np.stack([G(X[...,c],1.5,order=(1,0)) for c in range(3)],-1); gx=np.stack([G(X[...,c],1.5,order=(0,1)) for c in range(3)],-1)
    # dominant direction of the 3-channel gradient at each pixel: take the larger of the two components by norm (cheap proxy)
    use=(np.linalg.norm(gy,axis=-1)>=np.linalg.norm(gx,axis=-1))[...,None]; g=np.where(use,gy,gx); n=np.linalg.norm(g,axis=-1)
    k=n>=np.quantile(n,0.98); g=g[k]; g=g*np.sign(g.sum(1,keepdims=True)+1e-12)
    gc=g-g.mean(1,keepdims=True); chrom=np.median(np.linalg.norm(gc,axis=1)/np.linalg.norm(g,axis=1))
    ev=np.linalg.eigvalsh(gc.T@gc); coll=ev[-1]/ev.sum()
    return chrom,coll
def recolour(rgb):
    x=rgb[...,[2,0,1]].astype(float); m=x.mean((0,1)); x=(x-m)*0.9+m; x+= (np.array([-15,25,-10])); return np.clip(x,0,255)
R=[]
for i in range(1,218):
    rgb=np.load(f'data/f{i:04d}/rgb.npy'); a=stat(rgb); b=stat(recolour(rgb)); R.append((i,)+a+b)
R=np.array(R); np.save('/tmp/p2/gate.npy',R)
ses=np.where(R[:,0]<=75,0,np.where(R[:,0]<=158,1,2))
for nm,(c1,c2) in (('original',(1,2)),('recoloured',(3,4))):
    g=R[:,c1]*R[:,c2]
    for s,n in enumerate(('morning','noon','afternoon')):
        q=g[ses==s]; print(f'{nm:10s} {n:9s} chrom med {np.median(R[ses==s,c1]):.3f} coll med {np.median(R[ses==s,c2]):.3f} | G min {q.min():.3f} 5% {np.percentile(q,5):.3f} 50% {np.median(q):.3f} 95% {np.percentile(q,95):.3f} max {q.max():.3f}')
    thr=(g[ses==0].min()+g[ses!=0].max())/2; print(f'   gap between morning minimum and others maximum: {g[ses==0].min():.3f} vs {g[ses!=0].max():.3f}; morning frames below the others\' max: {(g[ses==0]<=g[ses!=0].max()).sum()}; others above morning min: {(g[ses!=0]>=g[ses==0].min()).sum()}')
