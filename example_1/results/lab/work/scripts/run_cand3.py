import sys, os, numpy as np, time, json
sys.path.insert(0,'work/lab')
from det3 import candidates
w=sys.argv[1]; out=sys.argv[2] if len(sys.argv)>2 else 'work/cand3'; os.makedirs(out,exist_ok=True)
for im in ['CC_recent','MLO_recent','CC_prior','MLO_prior']:
    t0=time.time(); a=np.load(f'data/{w}/{im}.npy'); px=json.load(open(f'data/{w}/{im}.json'))['pixel_size_mm']
    c,m=candidates(a,px=px)
    np.savez_compressed(f'{out}/{w}_{im}.npz',c=c,mask8=m[::8,::8])
    print(w,im,len(c),round(time.time()-t0,1),flush=True)
