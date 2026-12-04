"""Checks made while answering the round-1 reviews (reports/RESPONSE_1.md). Output: work/tables/rebuttal1_checks.txt
Uses the stored final run (work/tables/cands_final3.pkl, errors_final3.tsv, work/runs/final_r1d) and one run of the
delivered operator with a constant thermal image."""
import os
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS']: os.environ[k]='1'
import sys, glob, csv, pickle, importlib.util, numpy as np
sys.path.insert(0,'work/lib'); import evalmines
out=[]
D=pickle.load(open('work/tables/cands_final3.pkl','rb'))
deg=[f for f,d in D.items() if d['a'][0]>=0.99 and d['a'][1]>=0.99]
out.append('(1) frames whose fit ends at a_V = a_Th = 1 (no answer): %d: %s'%(len(deg),' '.join(deg)))
out.append('    top u_V of those frames: '+' '.join('%s %.1f'%(f,D[f]['U'][:,0].max()) for f in deg))
out.append('    frames with a_Th >= 0.99: %d;  with a_V >= 0.5: %d'%(sum(d['a'][1]>=0.99 for d in D.values()),sum(d['a'][0]>=0.5 for d in D.values())))
out.append('    candidates with u_V exactly 0: median share per frame %.2f; mean of u_V per frame: median %.2f (range %.2f-%.2f)'%(np.median([(d['U'][:,0]==0).mean() for d in D.values()]),np.median([d['U'][:,0].mean() for d in D.values()]),min(d['U'][:,0].mean() for d in D.values()),max(d['U'][:,0].mean() for d in D.values())))
P=np.load('work/runs/final_r1d/pred.npz'); rows=[]
for f in sorted(D):
    t=np.load('data/%s/frame_target.npz'%f,allow_pickle=True); c=evalmines.count(P[f],0,t['boxes'],t['classes']); rows.append((len(t['boxes']),c['taken'].sum()))
rows=np.array(rows)
out.append('(2) recall by number of boxes in the frame: '+'; '.join('%d-%d boxes: %d frames, recall %.2f'%(lo,hi,((rows[:,0]>=lo)&(rows[:,0]<=hi)).sum(),rows[(rows[:,0]>=lo)&(rows[:,0]<=hi),1].sum()/rows[(rows[:,0]>=lo)&(rows[:,0]<=hi),0].sum()) for lo,hi in [(1,3),(4,5),(6,8),(9,99)]))
E=list(csv.DictReader(open('work/tables/errors_final3.tsv'),delimiter='\t'))
h=[r for r in E if r['id'][0]=='F' and r['frame'] in ('f0160','f0161','f0162','f0163')]
out.append('(3) answers on the hole of f0160-f0163: '+'; '.join('%s u_V=%s u_Th=%s'%(r['frame'],r['u_V'],r['u_Th']) for r in h))
fa=[r for r in E if r['id'][0]=='F']
out.append('    false answers with u_V < 1: %d of %d; with u_Th < 1: %d'%(sum(float(r['u_V'])<1 for r in fa),len(fa),sum(float(r['u_Th'])<1 for r in fa)))
m=[r for r in E if r['frame']=='f0196' and r['id'][0]=='M']
out.append('(4) f0196 missed mines: '+'; '.join('u_V=%s L=%s'%(r['u_V'],r['log_odds']) for r in m))
spec=importlib.util.spec_from_file_location('op','operators/round1/operator.py'); op=importlib.util.module_from_spec(spec); spec.loader.exec_module(op)
r=op.run({'id':'unit','images':{'rgb':np.load('data/f0019/rgb.npy'),'lwir':np.full((512,640,3),128,np.uint8)},'meta':{}})
out.append('(5) f0019 with a constant thermal image: %d answers, largest score %.3g'%((r['mines'][:,2]>=r['threshold']).sum(),r['mines'][:,2].max()))
open('work/tables/rebuttal1_checks.txt','w').write('\n'.join(out)+'\n'); print('\n'.join(out))
