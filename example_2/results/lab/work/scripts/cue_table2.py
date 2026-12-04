"""Candidate lists per cue per frame (per-scale NMS), saved for offline separability analysis."""
import os
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS']: os.environ[k]='1'
import sys, glob, json, pickle, numpy as np
from multiprocessing import Pool
sys.path.insert(0,'work/lib'); import feat
def work(fid):
    d='data/%s/'%fid; rgb=np.load(d+'rgb.npy'); lw=np.load(d+'lwir.npy')
    F=feat.fields2(rgb,lw); F['zT']=np.abs(F['zT'])
    return fid,{k:feat.candidates(F[k]).astype(np.float32) for k in F}
if __name__=='__main__':
    fids=sorted(os.path.basename(p) for p in glob.glob('data/f*'))
    with Pool(8) as p: res=p.map(work,fids,chunksize=1)
    pickle.dump(dict(res),open('work/cue_table2.pkl','wb')); print('done')
