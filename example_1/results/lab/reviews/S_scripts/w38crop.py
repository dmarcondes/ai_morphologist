# Reviewer S: recent and prior crops around the w38 CC false region (rim calcification), wide field, to see whether the rim was there before.
import numpy as np
from PIL import Image
LAB='/lab'
def crop(w,v,rnd,cy,cx,half,name,z=1):
    a=np.load(f'{LAB}/data/{w}/{v}_{rnd}.npy').astype(float)
    y0,y1,x0,x1=max(0,cy-half),min(a.shape[0],cy+half),max(0,cx-half),min(a.shape[1],cx+half)
    a=a[y0:y1,x0:x1]; lo,hi=np.percentile(a,[1,99.9]); b=np.clip((a-lo)/(hi-lo),0,1)*255
    Image.fromarray(b.astype(np.uint8)).resize(((x1-x0)*z,(y1-y0)*z),Image.BICUBIC).save(name)
    print(name,a.shape,(y0,x0))
crop('w38','CC','recent',1859,2891,300,'/tmp/revS/chk/w38_recent.png',2)
crop('w38','CC','prior',1975,2776,500,'/tmp/revS/chk/w38_prior.png',2)
