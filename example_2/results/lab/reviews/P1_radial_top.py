"""For the morning frames: what are the strongest maxima of the radial-symmetry share (P1_radial.py)? Share of the top-3 / top-5 / top-10 maxima
of a frame that lie in a target box (+2 px), and how many of the remaining ones lie on a session-map mine site with no box (if registered)."""
import numpy as np, os, sys, json, pickle
from scipy import ndimage as ndi
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from P1_panel import L
from P1_radial import sym_map
M=pickle.load(open('/tmp/revP/map/maps.pkl','rb'))['morning']
nfr=np.bincount(np.concatenate(list(M['assign'].values())),minlength=len(M['sites']))
def run(i):
    rgb=ndi.gaussian_filter(np.load(f'{L}/data/{i}/rgb.npy').astype(float),(0.7,0.7,0))
    t=np.load(f'{L}/data/{i}/frame_target.npz',allow_pickle=True); b=t['boxes']; at=np.array([str(c).startswith('at') for c in t['classes']])
    if not at.any(): return None
    sz=np.sqrt((b[:,2]-b[:,0]+1)*(b[:,3]-b[:,1]+1)); R0=(np.median(sz[at])-4)/2
    if R0<3.5: return None
    S=np.max([sym_map(rgb,R0*f) for f in (0.8,1.0,1.25)],0); nm=int(round(R0))
    ys,xs=np.nonzero(S==ndi.maximum_filter(S,2*nm+1)); o=np.argsort(-S[ys,xs])[:10]; ys,xs=ys[o],xs[o]
    inbox=np.array([np.any((y>=b[:,0]-2)&(y<=b[:,2]+2)&(x>=b[:,1]-2)&(x<=b[:,3]+2)) for y,x in zip(ys,xs)])
    onsite=np.zeros(len(ys),bool)
    if i in M['G']:
        a,c=M['G'][i]; zf=(M['sites'][nfr>=2]-c)/a; px=1/abs(a)
        onsite=np.array([np.abs(zf-(x+1j*y)).min()<0.5*px for y,x in zip(ys,xs)])
    return inbox, onsite&~inbox, int(at.sum())
if __name__=='__main__':
    from multiprocessing import Pool
    ids=['f%04d'%k for k in range(1,76)]
    with Pool(4) as p: res=[r for r in p.map(run,ids) if r is not None]
    print('morning frames:',len(res),' AT boxes per frame (median):',np.median([r[2] for r in res]))
    for k in (3,5,10):
        ib=sum(r[0][:k].sum() for r in res); os_=sum(r[1][:k].sum() for r in res); n=sum(len(r[0][:k]) for r in res)
        print('top-%2d maxima per frame: %4d, in a box %4d (%.2f), on an unboxed mine site %3d, elsewhere %4d'%(k,n,ib,ib/n,os_,n-ib-os_))
