"""White top-hat of luminance (opening by a disc of radius R, R = 0.8 x frame's median box size) in the frames with the
smallest mines: rank of each box among the frame's top-hat maxima (non-maximum suppression at R)."""
import numpy as np, sys
from scipy.ndimage import grey_opening, maximum_filter, gaussian_filter
from skimage.morphology import disk
sys.path.insert(0,'reviews'); from P2_panel import load, match
for fid in sys.argv[1:]:
    rgb,lw,boxes,cls,pts=load(fid); tf,pu=match(boxes,pts)
    lum=gaussian_filter(rgb.astype(float).mean(2),0.7)
    sz=np.median(np.sqrt((boxes[:,2]-boxes[:,0]+1)*(boxes[:,3]-boxes[:,1]+1))); R=int(round(0.8*sz))
    th=lum-grey_opening(lum,footprint=disk(R))
    mx=(th==maximum_filter(th,size=2*R+1))&(th>0); ys,xs=np.nonzero(mx); v=th[ys,xs]; o=np.argsort(-v); ys,xs,v=ys[o],xs[o],v[o]
    ranks=[]
    for j,b in enumerate(boxes):
        ins=np.nonzero((ys>=b[0]-2)&(ys<=b[2]+2)&(xs>=b[1]-2)&(xs<=b[3]+2))[0]
        ranks.append((int(ins[0])+1 if len(ins) else -1, 'found' if tf[j]>=0 else 'MISSED'))
    print(fid,'box size',round(sz,1),'R',R,'n maxima',len(v),'ranks of boxes:',ranks)
