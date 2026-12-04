"""diagnostic only: error counts of a saved run as a function of threshold (NOT used to set thresholds).
python3 sweep.py run_name [thr ...]"""
import sys, numpy as np, glob, os, json
sys.path.insert(0,'work/lib'); import evalmines
name=sys.argv[1]; P=np.load('work/runs/%s/pred.npz'%name)
fids=sorted(os.path.basename(p) for p in glob.glob('data/f*'))
T={f:np.load('data/%s/frame_target.npz'%f,allow_pickle=True) for f in fids}
thrs=[float(x) for x in sys.argv[2:]] or list(np.arange(-1,12.1,1.0))
print('thr    err  ap_miss at_miss  fa')
for th in thrs:
    a=b=c=0
    for f in fids:
        r=evalmines.count(P[f],th,T[f]['boxes'],T[f]['classes']); a+=r['ap_miss']; b+=r['at_miss']; c+=r['fa']
    print('%5.1f %5d %6d %6d %5d'%(th,a+b+c,a,b,c))
