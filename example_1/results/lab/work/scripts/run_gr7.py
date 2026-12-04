# run_gr7.py w[,w..] : final detector (operators/final/detect.py) on the four images of each woman -> work/gr7/<w>_<im>.npz
import sys, json, time, numpy as np
sys.path.insert(0,'operators/final')
from detect import grains
for w in sys.argv[1].split(','):
    for im in ['CC_recent','MLO_recent','CC_prior','MLO_prior']:
        a=np.load(f'data/{w}/{im}.npy'); px=json.load(open(f'data/{w}/{im}.json'))['pixel_size_mm']
        t0=time.time(); o,geo=grains(a,px=px)
        np.savez_compressed(f'work/gr7/{w}_{im}.npz',o=o,area=geo['area'],off=np.array(geo['off']),q=geo['q'],d=geo['d'],px=px)
        print(w,im,len(o),round(geo['area']),geo['off'],geo['d'].shape,round(time.time()-t0,1),flush=True)
