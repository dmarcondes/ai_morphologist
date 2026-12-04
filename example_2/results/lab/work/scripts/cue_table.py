"""Oracle-scale separability of each exploratory cue: for each target, best standardised value in its box at its
own scale, and the number of background local maxima (any scale) above it in the same frame."""
import sys, glob, os, json, numpy as np
from multiprocessing import Pool
from scipy import ndimage as ndi
sys.path.insert(0,'work/lib'); import feat
CUES=['zC','zS','zT','zAr','zAt']
def work(fid):
    d='data/%s/'%fid; rgb=np.load(d+'rgb.npy'); lw=np.load(d+'lwir.npy')
    t=np.load(d+'frame_target.npz',allow_pickle=True); B=t['boxes']; C=[str(c) for c in t['classes']]
    F=feat.fields(rgb,lw); F['zT']=np.abs(F['zT'])
    rows=[]; bgtop={}
    mask=np.ones(rgb.shape[:2],bool)
    for b in B:
        r=int(max(b[2]-b[0],b[3]-b[1])/2)+2
        mask[max(0,b[0]-r):b[2]+r+1,max(0,b[1]-r):b[3]+r+1]=False
    for k in CUES:
        z=F[k]; zm=z.max(0)
        pk=(zm==ndi.maximum_filter(zm,9))&mask; bg=np.sort(zm[pk])[::-1]; bgtop[k]=bg[:60]
        for i,b in enumerate(B):
            rb=np.sqrt((b[2]-b[0]+1)*(b[3]-b[1]+1))/2
            si=int(np.argmin(np.abs(np.log(feat.RADII/(0.9*rb)))))
            sub=z[max(0,si-1):si+2,b[0]:b[2]+1,b[1]:b[3]+1]
            best=float(sub.max()); rows.append((fid,k,C[i],rb,best,int((bg>best).sum())))
    return rows,(fid,bgtop)
if __name__=='__main__':
    fids=sorted(os.path.basename(p) for p in glob.glob('data/f*'))
    with Pool(10) as p: res=p.map(work,fids)
    import pickle; pickle.dump(res,open('work/cue_table.pkl','wb'))
