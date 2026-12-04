"""False alarms on mine-free ground. For every dev frame whose left or right half holds no target box (30 px margin),
build a frame from that half and its mirror image (both sensors) and run the final operator: any answer is a false
alarm, unless it is an unboxed mine. Output: work/tables/minefree.txt"""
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
    d='data/%s/'%fid; b=np.load(d+'frame_target.npz',allow_pickle=True)['boxes']
    tod=json.load(open(d+'frame.json'))['time_of_day']
    side=None
    if len(b)==0 or b[:,1].min()>350: side='L'
    elif b[:,3].max()<290: side='R'
    if side is None: return None
    out=[]
    for name in ('rgb','lwir'):
        im=np.load(d+name+'.npy'); h=im[:,:320] if side=='L' else im[:,320:]
        out.append(np.concatenate([h,h[:,::-1]],1))
    ob=_m.detect(out[0],out[1]); a=ob[ob[:,2]>=0]
    return fid,tod,side,len(a),[(int(y),int(x),round(float(s),1)) for y,x,s in a[:,:3]]
if __name__=='__main__':
    fids=sorted(os.path.basename(p) for p in glob.glob('data/f*'))
    with Pool(3) as p: res=[r for r in p.map(work,fids) if r is not None]
    lines=['mine-free mirrored half-frames: %d frames, %d answers in total (each real object appears twice by the mirror)'%(len(res),sum(r[3] for r in res))]
    for tod in ['morning','noon','afternoon']:
        rr=[r for r in res if r[1]==tod]; lines.append('  %-9s frames %3d  answers %3d  frames with an answer %3d'%(tod,len(rr),sum(r[3] for r in rr),sum(r[3]>0 for r in rr)))
    for r in res:
        if r[3]: lines.append('  %s %s half=%s answers: %s'%(r[0],r[1],r[2],r[4]))
    open('work/tables/minefree.txt','w').write('\n'.join(lines)+'\n'); print('\n'.join(lines))
