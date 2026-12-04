# Reviewer S (reply 1): context windows of w34 (same window in recent and prior) with the painted strokes circled,
# to check whether the rim calcification is one object across exams and views.
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ni
LAB='/lab'; Z=2
wins={'CC':(1580,2330,1330,1830),'MLO':(2780,3400,1400,2050)}
for v,(y0,y1,x0,x1) in wins.items():
    for r in ['recent','prior']:
        a=np.load(f'{LAB}/data/w34/{v}_{r}.npy').astype(float)
        m=np.load(f'{LAB}/data/w34/{v}_{r}_target.npz')['mc_mask']>0
        c=a[y0-100:y1+100,x0-100:x1+100]; c=c-ni.gaussian_filter(c,25); c=c[100:-100,100:-100]
        lo,hi=np.percentile(c,[1,99.95]); b=(np.clip((c-lo)/(hi-lo),0,1)**0.7*255).astype(np.uint8)
        im=Image.fromarray(b).resize(((x1-x0)*Z,(y1-y0)*Z),Image.BICUBIC).convert('RGB'); d=ImageDraw.Draw(im)
        lab,n=ni.label(m)
        for cy,cx in ni.center_of_mass(m,lab,range(1,n+1)):
            if y0<cy<y1 and x0<cx<x1:
                X,Y=(cx-x0)*Z,(cy-y0)*Z; d.ellipse([X-40,Y-40,X+40,Y+40],outline=(255,60,60)); d.text((X+44,Y-6),f'({int(cy)},{int(cx)})',fill=(255,60,60))
        d.text((6,4),f'w34 {v} {r}  rows {y0}-{y1}, cols {x0}-{x1}; red = paint',fill=(255,255,0))
        d.line([(10,(y1-y0)*Z-12),(10+int(10*Z/0.07),(y1-y0)*Z-12)],fill=(255,255,0),width=2)  # 10 mm bar
        im.save(f'{LAB}/reviews/S_fig/w34/ctx_{v}_{r}.png'); print(v,r,im.size)
