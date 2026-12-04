"""Run an operator on all dev frames in parallel; save predictions and a summary.
usage: python3 work/scripts/run_op.py <operator_dir> <run_name> [nproc]"""
import sys, os, json, time, glob, importlib.util, numpy as np
from multiprocessing import Pool
sys.path.insert(0,'work/lib'); import evalmines
opdir=sys.argv[1]; name=sys.argv[2]; nproc=int(sys.argv[3]) if len(sys.argv)>3 else 10
def load_op():
    sys.path.append('tools/library')
    spec=importlib.util.spec_from_file_location('operator_mod',opdir+'/operator.py'); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
_op=None
def work(fid):
    global _op
    if _op is None: _op=load_op()
    d='data/%s/'%fid
    unit={'id':'unit','images':{'rgb':np.load(d+'rgb.npy'),'lwir':np.load(d+'lwir.npy')},'meta':json.load(open(d+'frame.json'))}
    t0=time.time(); out=_op.run(unit); dt=time.time()-t0
    return fid, np.asarray(out['mines'],float).reshape(-1,3), float(out['threshold']), dt
if __name__=='__main__':
    fids=sorted(os.path.basename(p) for p in glob.glob('data/f*'))
    with Pool(nproc) as p: res=p.map(work,fids,chunksize=2)
    os.makedirs('work/runs/'+name,exist_ok=True)
    np.savez('work/runs/%s/pred.npz'%name, **{f:m for f,m,_,_ in res}, **{f+'_thr':np.array(t) for f,_,t,_ in res})
    tot=dict(ap_miss=0,at_miss=0,fa=0,n_ap=0,n_at=0); bytod={}
    allm=[]  # (score, is_tp) over all candidate rows for diagnostic sweep
    lines=[]
    for f,m,thr,dt in res:
        t=np.load('data/%s/frame_target.npz'%f,allow_pickle=True); tod=json.load(open('data/%s/frame.json'%f))['time_of_day']
        c=evalmines.count(m,thr,t['boxes'],t['classes'])
        for k in tot: tot[k]+=c[k]; bytod.setdefault(tod,dict(ap_miss=0,at_miss=0,fa=0,n_ap=0,n_at=0))[k]+=c[k]
        lines.append('%s %s thr=%.3f n=%d ap_miss=%d/%d at_miss=%d/%d fa=%d t=%.1fs'%(f,tod[:4],thr,len(m),c['ap_miss'],c['n_ap'],c['at_miss'],c['n_at'],c['fa'],dt))
    tmax=max(r[3] for r in res)
    s='TOTAL err=%d  ap_miss=%d/%d at_miss=%d/%d fa=%d  max_time=%.1fs'%(tot['ap_miss']+tot['at_miss']+tot['fa'],tot['ap_miss'],tot['n_ap'],tot['at_miss'],tot['n_at'],tot['fa'],tmax)
    for k,v in bytod.items(): s+='\n  %-9s err=%d ap_miss=%d/%d at_miss=%d/%d fa=%d'%(k,v['ap_miss']+v['at_miss']+v['fa'],v['ap_miss'],v['n_ap'],v['at_miss'],v['n_at'],v['fa'])
    open('work/runs/%s/summary.txt'%name,'w').write(s+'\n'+'\n'.join(lines)+'\n')
    print(s)
