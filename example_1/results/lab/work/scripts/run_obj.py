import sys, json, time, numpy as np
sys.path.insert(0,'work/lab')
from det4 import objects
w=sys.argv[1]
import os; os.makedirs('work/obj',exist_ok=True)
for im in ['CC_recent','MLO_recent','CC_prior','MLO_prior']:
    a=np.load(f'data/{w}/{im}.npy'); px=json.load(open(f'data/{w}/{im}.json'))['pixel_size_mm']
    t0=time.time(); o=objects(a,px=px); np.savez_compressed(f'work/obj/{w}_{im}.npz',o=o); print(w,im,len(o),round(time.time()-t0,1),flush=True)
