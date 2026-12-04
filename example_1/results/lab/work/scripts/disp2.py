# disp2.py : clustering of the tissue grains relative to the local uniform null, first moment (local K-function ratio):
# disp2.py [all|fine|coarse] images... ; per image and radius r, at threshold s = -3: c2 = sum_i (k_i-1) / sum_i e_i - 1, e_i = (m_i-1) p_i (see disp1.py).
# c2 = 0 under the local null; under a Cox (doubly stochastic Poisson) process c2 = squared coefficient of variation of the
# intensity averaged over discs of radius r. Prints quartiles over the 76 prior images and the values of chosen images.
import sys, pickle, numpy as np
from multiprocessing import Pool
from scipy.spatial import cKDTree
sys.path.insert(0,'operators/final')
from detect import C; import groups
SA=pickle.load(open('work/gr7_SA_Ksig.pkl','rb')); IM=['CC_recent','MLO_recent','CC_prior','MLO_prior']; WOMEN=[f'w{i:02d}' for i in range(1,39)]
RS=groups.RADII; s0=-3.0; cls=sys.argv[1] if len(sys.argv)>1 else 'all'   # all | fine (octaves 0-1) | coarse (octaves 2-3)
def one(key):
    w,im=key; z=np.load(f'work/gr7/{w}_{im}.npz'); o=z['o']; px=float(z['px']); off=z['off'].astype(float); q=float(z['q']); S,al=SA[key]
    Z=z['d']>=6.0; g=al&(S>=s0)&(o[:,C['dskin']]>=6.0)&((cls=='all')|((o[:,2]<=1)==(cls=='fine'))); Q=(o[g][:,:2]-off+0.5)*px
    out=np.full(len(RS)+1,np.nan); out[-1]=len(Q)
    if len(Q)<20: return out
    areas=groups.disc_areas(Z,q,RS+(20.0,)); iy=np.clip((Q[:,0]/q).astype(int),0,Z.shape[0]-1); ix=np.clip((Q[:,1]/q).astype(int),0,Z.shape[1]-1)
    tr=cKDTree(Q); m=np.array([len(v) for v in tr.query_ball_point(Q,20.0)]); aR=np.maximum(areas[20.0][iy,ix],1.0)
    for a,r in enumerate(RS):
        k=np.array([len(v) for v in tr.query_ball_point(Q,r)]); p=np.minimum(np.maximum(areas[r][iy,ix],1.0)/aR,1.0)
        out[a]=(k-1).sum()/max(((m-1)*p).sum(),1e-9)-1
    return out
if __name__=='__main__':
    keys=[(w,im) for w in WOMEN for im in IM]
    with Pool(6) as p: R=np.array(p.map(one,keys))
    np.save(f'work/disp2_{cls}.npy',R)
    pri=np.array(['prior' in k[1] for k in keys])
    print('class',cls,'s =',s0,'radii',RS)
    for name,sel in (('prior images',pri),('recent images',~pri)):
        print(name,'n median %.0f'%np.nanmedian(R[sel,-1]))
        for qn in (25,50,75,90): print('  q%d'%qn,' '.join(f'{v:6.2f}' for v in np.nanpercentile(R[sel,:-1],qn,axis=0)))
        print('  pooled mean',' '.join(f'{v:6.2f}' for v in np.nanmean(R[sel,:-1],axis=0)))
    for k in sys.argv[2:]:
        w,im=k.split(':'); i=keys.index((w,im)); print(k,'n %.0f'%R[i,-1],' '.join(f'{v:6.2f}' for v in R[i,:-1]))
