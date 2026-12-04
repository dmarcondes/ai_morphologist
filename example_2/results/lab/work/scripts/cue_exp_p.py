"""like cue_exp_gen but candidates ranked on per-scale tail log-p (cross-scale comparable): module out step"""
import os
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS']: os.environ[k]='1'
import sys, glob, pickle, importlib, numpy as np
from multiprocessing import Pool
sys.path.insert(0,'work/lib'); import feat, feat2
mod=importlib.import_module(sys.argv[1])
def work(fid):
    d='data/%s/'%fid; F=mod.fields(np.load(d+'rgb.npy'),np.load(d+'lwir.npy'))
    return fid,{k:feat.candidates(np.stack([feat2.tail_logp(v[si]) for si in range(len(v))])).astype(np.float32) for k,v in F.items()}
if __name__=='__main__':
    fids=sorted(os.path.basename(p) for p in glob.glob('data/f*'))[::int(sys.argv[3])]
    with Pool(9) as p: res=p.map(work,fids,chunksize=1)
    pickle.dump(dict(res),open(sys.argv[2],'wb'))
