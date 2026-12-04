import os
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS']: os.environ[k]='1'
import sys, glob, pickle, numpy as np
from multiprocessing import Pool
sys.path.insert(0,'work/lib'); import ctab
def work(fid):
    d='data/%s/'%fid; return fid,ctab.build(np.load(d+'rgb.npy'),np.load(d+'lwir.npy'))
if __name__=='__main__':
    fids=sorted(os.path.basename(p) for p in glob.glob('data/f*'))
    with Pool(9) as p: res=p.map(work,fids,chunksize=1)
    pickle.dump(dict(res),open(sys.argv[1],'wb')); print('n cands per frame median',np.median([len(v) for _,v in res]))
