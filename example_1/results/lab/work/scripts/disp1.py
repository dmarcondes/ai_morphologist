# disp1.py : is the local null (binomial within D(c,20 mm)) dispersed enough? Per image, radius r and threshold s:
# Pearson dispersion D = sum_i (k_i-1-e_i)^2 / sum_i v_i over the particles i (centres), k_i = points in D(i,r),
# e_i = (m_i-1) p_i, v_i = (m_i-1) p_i (1-p_i), m_i = points in D(i,20), p_i = area ratio. D = 1 under the local null.
# Prints the median over images (all 152; and the 76 priors, where nothing was marked) of D for each (r, s).
import sys, pickle, numpy as np
from multiprocessing import Pool
from scipy.spatial import cKDTree
sys.path.insert(0,'operators/final')
from detect import C; import groups
SA=pickle.load(open('work/gr7_SA_Ksig.pkl','rb')); IM=['CC_recent','MLO_recent','CC_prior','MLO_prior']; WOMEN=[f'w{i:02d}' for i in range(1,39)]
RS=(1.0,2.0,4.0,8.0); SS=(-3.0,-1.5,0.0,1.5,3.0)
def one(key):
    w,im=key; z=np.load(f'work/gr7/{w}_{im}.npz'); o=z['o']; px=float(z['px']); off=z['off'].astype(float); q=float(z['q']); S,al=SA[key]
    Z=z['d']>=6.0; g=al&(S>=-3)&(o[:,C['dskin']]>=6.0); P=(o[g][:,:2]-off+0.5)*px; S=S[g]
    areas=groups.disc_areas(Z,q,RS+(20.0,)); iy=np.clip((P[:,0]/q).astype(int),0,Z.shape[0]-1); ix=np.clip((P[:,1]/q).astype(int),0,Z.shape[1]-1)
    out=np.full((len(RS),len(SS),2),np.nan)
    for b,s in enumerate(SS):
        ok=S>=s
        if ok.sum()<20: continue
        Q=P[ok]; tr=cKDTree(Q); m=np.array([len(v) for v in tr.query_ball_point(Q,20.0)]); aR=np.maximum(areas[20.0][iy,ix][ok],1.0)
        for a,r in enumerate(RS):
            k=np.array([len(v) for v in tr.query_ball_point(Q,r)]); p=np.minimum(np.maximum(areas[r][iy,ix][ok],1.0)/aR,1.0)
            e=(m-1)*p; v=(m-1)*p*(1-p); out[a,b]=(((k-1-e)**2).sum()/max(v.sum(),1e-9),ok.sum())
    return out
if __name__=='__main__':
    keys=[(w,im) for w in WOMEN for im in IM]
    with Pool(6) as p: R=np.array(p.map(one,keys))
    pri=np.array(['prior' in k[1] for k in keys])
    for name,sel in (('all images',np.ones(len(keys),bool)),('prior images',pri)):
        print(name,'| rows r =',RS,'| columns s =',SS,'| median D (upper quartile D) [median n]')
        for a,r in enumerate(RS):
            print(f'r={r:3.0f} ',' '.join(f'{np.nanmedian(R[sel,a,b,0]):5.2f} ({np.nanpercentile(R[sel,a,b,0],75):5.2f}) [{np.nanmedian(R[sel,a,b,1]):4.0f}]' for b in range(len(SS))))
