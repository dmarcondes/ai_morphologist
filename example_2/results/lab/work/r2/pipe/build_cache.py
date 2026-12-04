"""object tables of all dev frames for one statistics configuration: python3 build_cache.py NAME [nproc] [k=v ...]
-> work/r2/cache/NAME.pkl  {fid: object dict}"""
import os
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS']: os.environ[k]='1'
import sys, glob, json, pickle, numpy as np
from multiprocessing import Pool
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import m2
name=sys.argv[1]; nproc=int(sys.argv[2]) if len(sys.argv)>2 else 6
P=dict(m2.P2)
for a in sys.argv[3:]:
    k,v=a.split('='); P[k]=json.loads(v)
def work(fid):
    d='data/%s/'%fid; O=m2.sensor_objects(np.load(d+'rgb.npy'),np.load(d+'lwir.npy'),P)
    t=np.load(d+'frame_target.npz',allow_pickle=True); B=t['boxes']
    box=-np.ones(len(O['y']),int)
    for i,b in enumerate(B):
        m=(O['y']>=b[0]-2)&(O['y']<=b[2]+2)&(O['x']>=b[1]-2)&(O['x']<=b[3]+2)&(box<0); box[m]=i
    O['box']=box; return fid,O
if __name__=='__main__':
    fids=sorted(os.path.basename(p) for p in glob.glob('data/f*'))
    with Pool(nproc) as p: res=dict(p.map(work,fids,chunksize=2))
    pickle.dump(dict(objs=res,P=P),open('work/r2/cache/%s.pkl'%name,'wb'))
    n=[len(o['y']) for o in res.values()]; print('objects per frame: median %d (min %d, max %d)'%(np.median(n),min(n),max(n)))
    nb=[np.bincount(o['box'][o['box']>=0]) for o in res.values() if (o['box']>=0).any()]
    c=np.concatenate(nb); print('objects per box (boxes holding >=1 object): 1: %.2f  2: %.2f  >=3: %.2f ; boxes with none: see eval'%((c==1).mean(),(c==2).mean(),(c>=3).mean()))
