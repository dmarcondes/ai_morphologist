"""View synthetic thermal discs at c = +4 and +8 clutter sd in the grey (arc-length) thermal rendering: are they conspicuous?
-> /tmp/p2/implant_<fid>.png  (left c=+4, right c=+8; cyan circles = implants, yellow boxes = real mines)"""
import sys, numpy as np
from scipy.ndimage import gaussian_filter, median_filter
from PIL import Image, ImageDraw
sys.path.insert(0,'reviews'); import P2_thermal_common as C
ts=C.ts()
for fid in sys.argv[1:]:
    rgb,lw,boxes,cls,meta=C.load(fid)
    g=ts.thermal('therm_arclen',lw,fid)[0][...,0].astype(float)
    s=1.4826*np.median(np.abs((g-median_filter(g,31,mode='reflect'))-np.median(g-median_filter(g,31,mode='reflect'))))
    at=[i for i,c in enumerate(cls) if str(c).startswith('at')]
    sz=np.median([np.sqrt((boxes[i][2]-boxes[i][0]+1)*(boxes[i][3]-boxes[i][1]+1)) for i in at]); R=(sz-4)/2
    rng=np.random.default_rng(7); pos=[]
    while len(pos)<6:
        y,x=rng.uniform(3*R,512-3*R),rng.uniform(3*R,640-3*R)
        if all(np.hypot(y-(b[0]+b[2])/2,x-(b[1]+b[3])/2)>4*R for b in boxes) and all(np.hypot(y-p[0],x-p[1])>4*R for p in pos): pos.append((y,x))
    yy,xx=np.mgrid[:512,:640]; ims=[]
    for c in (4,8):
        d=np.zeros_like(g)
        for y,x in pos: d[np.hypot(yy-y,xx-x)<=R]=1
        im=np.clip(g+c*s*gaussian_filter(d,2),0,255).astype(np.uint8)
        I=Image.fromarray(im).convert('RGB').resize((1280,1024),Image.LANCZOS); dr=ImageDraw.Draw(I)
        for y,x in pos: dr.ellipse([2*x-2*R-10,2*y-2*R-10,2*x+2*R+10,2*y+2*R+10],outline=(0,255,255))
        for b in boxes: dr.rectangle([2*b[1]-3,2*b[0]-3,2*b[3]+3,2*b[2]+3],outline=(255,255,0))
        ims.append(I)
    W=Image.new('RGB',(2566,1024)); W.paste(ims[0],(0,0)); W.paste(ims[1],(1286,0)); W.save(f'/tmp/p2/implant_{fid}.png'); print(fid,'s',round(s,1),'R',round(R,1))
