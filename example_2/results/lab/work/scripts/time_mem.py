"""time and peak memory of the final operator in one fresh single-thread process (first frame includes kernel building)"""
import os
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS']: os.environ[k]='1'
import sys, time, json, resource, importlib.util, numpy as np
spec=importlib.util.spec_from_file_location('operator_mod','operators/round1/operator.py'); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
out=[]
for fid in ['f0001','f0050','f0090','f0141','f0206','f0195']:
    d='data/%s/'%fid; unit={'id':'unit','images':{'rgb':np.load(d+'rgb.npy'),'lwir':np.load(d+'lwir.npy')},'meta':json.load(open(d+'frame.json'))}
    t=time.time(); r=m.run(unit); dt=time.time()-t
    out.append('%s: %.1f s, %d rows, %d answers, peak RSS %.0f MB'%(fid,dt,len(r['mines']),(r['mines'][:,2]>=r['threshold']).sum(),resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024))
# degenerate inputs
z={'id':'unit','images':{'rgb':np.zeros((512,640,3),np.uint8),'lwir':np.zeros((512,640,3),np.uint8)},'meta':{}}
r=m.run(z); out.append('all-zero frame: %d rows, %d answers'%(len(r['mines']),(r['mines'][:,2]>=r['threshold']).sum()))
rng=np.random.default_rng(0); z['images']={'rgb':rng.integers(0,256,(512,640,3),dtype=np.uint8),'lwir':rng.integers(0,256,(512,640,3),dtype=np.uint8)}
r=m.run(z); out.append('white-noise frame: %d rows, %d answers'%(len(r['mines']),(r['mines'][:,2]>=r['threshold']).sum()))
open('work/tables/time_mem.txt','w').write('\n'.join(out)+'\n'); print('\n'.join(out))
