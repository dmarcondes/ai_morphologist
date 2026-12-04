"""Registration residual between the visible and the thermal image, measured on the mines themselves: for each
target box, offset between the position of the maximum of the visible statistic and of the thermal statistic
(same band, search window +-10 px around the box centre). Output work/tables/reg_offset.txt"""
import os
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS']: os.environ[k]='1'
import sys, glob, json, importlib.util, numpy as np
from multiprocessing import Pool
def load():
    spec=importlib.util.spec_from_file_location('final_model','operators/round1/model.py'); m=importlib.util.module_from_spec(spec); sys.modules['final_model']=m; spec.loader.exec_module(m); return m
_m=None
def work(fid):
    global _m
    if _m is None: _m=load()
    P=_m.PARAMS; d='data/%s/'%fid; V,Th=_m.statistics(np.load(d+'rgb.npy'),np.load(d+'lwir.npy'))
    t=np.load(d+'frame_target.npz',allow_pickle=True); rows=[]
    for b,c in zip(t['boxes'],t['classes']):
        rb=np.sqrt((b[2]-b[0]+1)*(b[3]-b[1]+1))/2; cy=int((b[0]+b[2])//2); cx=int((b[1]+b[3])//2)
        if cy<14 or cx<14 or cy>497 or cx>625: continue
        j=int(np.clip(np.digitize(0.9*rb,[P['radii'][a] for a,_ in P['bands']])-1,0,3)); a,bb=P['bands'][j]
        Mv=V[a:bb].max(0)[cy-10:cy+11,cx-10:cx+11]; Mt=Th[a:bb].max(0)[cy-10:cy+11,cx-10:cx+11]
        iv=np.unravel_index(Mv.argmax(),Mv.shape); it=np.unravel_index(Mt.argmax(),Mt.shape)
        rows.append((fid,str(c),rb,Mv.max(),Mt.max(),it[0]-iv[0],it[1]-iv[1]))
    return rows
if __name__=='__main__':
    fids=sorted(os.path.basename(p) for p in glob.glob('data/f*'))[::3]
    with Pool(3) as p: res=p.map(work,fids)
    rows=[r for rr in res for r in rr]; out=[]
    strong=[r for r in rows if r[3]>12 and r[4]>25]
    dy=np.array([r[5] for r in strong]); dx=np.array([r[6] for r in strong])
    out.append('targets with strong evidence in both images (V>12, Th>25 nats at field level): n=%d'%len(strong))
    out.append('offset thermal-visible (px): dy median %.1f IQR [%.1f,%.1f]; dx median %.1f IQR [%.1f,%.1f]; |offset| median %.1f, 90%% %.1f'%(np.median(dy),*np.percentile(dy,[25,75]),np.median(dx),*np.percentile(dx,[25,75]),np.median(np.hypot(dy,dx)),np.percentile(np.hypot(dy,dx),90)))
    out.append('per-frame median offsets (frames with >=3 strong targets): frame dy dx n')
    for f in sorted(set(r[0] for r in strong)):
        s=[r for r in strong if r[0]==f]
        if len(s)>=3: out.append('  %s %5.1f %5.1f %d   (spread: %.1f)'%(f,np.median([r[5] for r in s]),np.median([r[6] for r in s]),len(s),np.mean([np.hypot(r[5]-np.median([q[5] for q in s]),r[6]-np.median([q[6] for q in s])) for r in s])))
    open('work/tables/reg_offset.txt','w').write('\n'.join(out)+'\n'); print('\n'.join(out))
