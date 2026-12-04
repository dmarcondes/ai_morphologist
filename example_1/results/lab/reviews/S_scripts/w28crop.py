import numpy as np
from PIL import Image
LAB='/lab'
def crop(rnd,y0,y1,x0,x1,name,z=2):
    a=np.load(f'{LAB}/data/w28/CC_{rnd}.npy').astype(float)[y0:y1,x0:x1]
    lo,hi=np.percentile(a,[1,99.8]); b=np.clip((a-lo)/(hi-lo),0,1)*255
    Image.fromarray(b.astype(np.uint8)).resize(((x1-x0)*z,(y1-y0)*z),Image.BICUBIC).save(name)
crop('recent',2060,2300,0,760,'/tmp/revS/chk/w28_recent_row.png')
crop('prior',1800,2300,0,760,'/tmp/revS/chk/w28_prior_row.png')
