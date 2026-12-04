import sys, json, time, numpy as np
sys.path.insert(0,'work/lab')
from det6 import grains
od=sys.argv[2] if len(sys.argv)>2 else 'work/gr6'
for w in sys.argv[1].split(','):
    for im in ['CC_recent','MLO_recent','CC_prior','MLO_prior']:
        a=np.load(f'data/{w}/{im}.npy'); px=json.load(open(f'data/{w}/{im}.json'))['pixel_size_mm']
        t0=time.time(); o,A=grains(a,px=px); np.savez_compressed(f'{od}/{w}_{im}.npz',o=o,area=A); print(w,im,len(o),round(A),round(time.time()-t0,1),flush=True)
