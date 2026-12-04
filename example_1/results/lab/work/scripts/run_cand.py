import sys, os, numpy as np, time
sys.path.insert(0,'work/lab')
from det2 import candidates
w=sys.argv[1]; os.makedirs('work/cand',exist_ok=True)
for im in ['CC_recent','MLO_recent','CC_prior','MLO_prior']:
    t0=time.time(); a=np.load(f'data/{w}/{im}.npy'); c,m=candidates(a)
    np.savez_compressed(f'work/cand/{w}_{im}.npz',c=c,mask8=m[::8,::8])
    print(w,im,len(c),round(time.time()-t0,1),flush=True)
