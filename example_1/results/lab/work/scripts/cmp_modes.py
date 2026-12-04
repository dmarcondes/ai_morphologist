# compare flank modes: paint-stroke recall vs candidates in paint-free images
import sys, numpy as np
sys.path.insert(0,'work/lab')
from det2 import candidates
from scipy import ndimage as ndi
from concurrent.futures import ProcessPoolExecutor
PAINT=[('w21','MLO_recent'),('w25','CC_recent'),('w15','CC_recent'),('w14','MLO_recent'),('w23','CC_recent'),('w11','CC_recent'),('w17','CC_recent'),('w28','CC_recent'),('w12','MLO_recent'),('w07','MLO_recent')]
CLEAN=[('w13','CC_prior'),('w04','MLO_recent'),('w06','CC_recent'),('w29','MLO_recent'),('w13','MLO_recent'),('w04','CC_prior'),('w06','MLO_prior'),('w29','CC_prior')]
def job(args):
    w,im,mode,rho=args
    a=np.load(f'data/{w}/{im}.npy'); c,m=candidates(a,mode=mode,rho=rho,n_oct=3)
    tg=np.load(f'data/{w}/{im}_target.npz')
    lab,n=ndi.label(ndi.binary_dilation(tg['mc_mask'],iterations=3)); hit=np.zeros(n+1)
    li=lab[c[:,0].astype(int),c[:,1].astype(int)]
    for l,u in zip(li,c[:,3]):
        if l>0: hit[l]=max(hit[l],u)
    ar=ndi.sum(tg['mc_mask'],lab,range(1,n+1)) if n else np.zeros(0)
    return hit[1:][ar>=10], c[li==0,3], c[li>0,3]
if __name__=='__main__':
    cfgs=[('mean',1.5),('min',1.5),('min',1.0),('min',0.5),('min',0.0),('mean',0.0)]
    with ProcessPoolExecutor(10) as ex:
        for mode,rho in cfgs:
            rp=list(ex.map(job,[(w,im,mode,rho) for w,im in PAINT])); rc=list(ex.map(job,[(w,im,mode,rho) for w,im in CLEAN]))
            h=np.concatenate([r[0] for r in rp]); fp=np.concatenate([r[1] for r in rc]); inpaint=np.concatenate([r[2] for r in rp])
            print(f'{mode} rho={rho}: strokes={len(h)}',' '.join(f'u>={q}: recall {np.mean(h>=q):.3f} n_in_paint {int((inpaint>=q).sum())} clean/img {np.sum(fp>=q)/len(CLEAN):.1f} |' for q in (4,5,6,7,8,10)),flush=True)
