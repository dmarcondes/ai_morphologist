"""generic cue experiment: python3 cue_exp.py <out.pkl> <step>  -- singles and Fisher combos of feat2 cues"""
import os
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS']: os.environ[k]='1'
import sys, glob, json, pickle, numpy as np
from multiprocessing import Pool
sys.path.insert(0,'work/lib'); import feat, feat2
COMBOS=[('C',),('A',),('T',),('TA',),('C','A'),('C','A','T'),('C','A','T','TA'),('C','A','TA')]
def work(fid):
    d='data/%s/'%fid; F=feat2.fields(np.load(d+'rgb.npy'),np.load(d+'lwir.npy'))
    return fid,{'+'.join(c):feat.candidates(feat2.fisher(F,list(c)) if len(c)>1 else F[c[0]]).astype(np.float32) for c in COMBOS}
if __name__=='__main__':
    fids=sorted(os.path.basename(p) for p in glob.glob('data/f*'))[::int(sys.argv[2])]
    with Pool(9) as p: res=p.map(work,fids,chunksize=1)
    pickle.dump(dict(res),open(sys.argv[1],'wb'))
