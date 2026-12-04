"""triple along the threshold for a prediction file: python3 sweep2.py PRED.npz [thr...]"""
import sys, numpy as np, glob, os
sys.path.insert(0,'work/lib'); import evalmines
P=np.load(sys.argv[1]); thrs=[float(x) for x in sys.argv[2:]] or [-1,0,1,2,3,4,6]
fids=sorted(os.path.basename(p) for p in glob.glob('data/f*')); T={f:np.load('data/%s/frame_target.npz'%f,allow_pickle=True) for f in fids}
for th in thrs:
    a=b=c=0
    for f in fids:
        r=evalmines.count(P[f],th,T[f]['boxes'],T[f]['classes']); a+=r['ap_miss']; b+=r['at_miss']; c+=r['fa']
    print('L>=%4.1f: %d / %d / %d  (sum %d)'%(th,a,b,c,a+b+c))
