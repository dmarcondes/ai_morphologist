# Reviewer S (reply 1): (a) the solid coarse body of w34 in her four images and two small painted bodies; (b) the upper window of MLO prior where the rim calcification lies.
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ni
LAB='/lab'
its=[('CC','recent',2531,1878),('CC','prior',2272,1691),('MLO','recent',3265,1941),('MLO','prior',2995,1788),('CC','recent',2790,1715),('MLO','prior',3209,1537)]
H=60;Z=5;out=Image.new('RGB',(2*H*Z*len(its),2*H*Z))
for k,(v,r,cy,cx) in enumerate(its):
    a=np.load(f'{LAB}/data/w34/{v}_{r}.npy').astype(float)[cy-H:cy+H,cx-H:cx+H]
    lo,hi=np.percentile(a,[2,100]); b=(np.clip((a-lo)/(hi-lo),0,1)**0.8*255).astype(np.uint8)
    im=Image.fromarray(b).resize((2*H*Z,2*H*Z),Image.BICUBIC).convert('RGB'); d=ImageDraw.Draw(im); d.text((6,4),f'{v} {r} ({cy},{cx})',fill=(255,255,0)); d.line([(10,588),(10+int(Z/0.07),588)],fill=(255,255,0),width=2)  # 1 mm bar
    out.paste(im,(k*2*H*Z,0))
out.resize((1800,300),Image.LANCZOS).save(f'{LAB}/reviews/S_fig/w34/w34_solid.png')
a=np.load(f'{LAB}/data/w34/MLO_prior.npy').astype(float)
y0,y1,x0,x1=2200,2950,1150,1850
c=a[y0-100:y1+100,x0-100:x1+100]; c=c-ni.gaussian_filter(c,25); c=c[100:-100,100:-100]
lo,hi=np.percentile(c,[1,99.95]); b=(np.clip((c-lo)/(hi-lo),0,1)**0.7*255).astype(np.uint8)
im=Image.fromarray(b).resize(((x1-x0)*2,(y1-y0)*2),Image.BICUBIC).convert('RGB'); d=ImageDraw.Draw(im)
d.text((6,4),f'w34 MLO prior rows {y0}-{y1}, cols {x0}-{x1}',fill=(255,255,0)); d.line([(10,1488),(10+286,1488)],fill=(255,255,0),width=2)  # 10 mm bar
im.save(f'{LAB}/reviews/S_fig/w34/ctx_MLO_prior_upper.png')
