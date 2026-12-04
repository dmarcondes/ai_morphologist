# Reviewer S (reply 1): clean crops of the painted bodies and answered regions of w34 in her four images, to settle which CC object is the MLO target.
import numpy as np, sys
from PIL import Image, ImageDraw
LAB='/lab'
items=[('MLO','recent',2178,1455,'MLO rec TARGET (2178,1455)'),('CC','recent',1765,1645,'CC rec region2 (1765,1645)'),
       ('CC','recent',2069,1566,'CC rec region3 arc (2069,1566)'),('MLO','recent',2918,1594,'MLO rec painted triple (2918,1594)'),
       ('CC','recent',2790,1715,'CC rec painted (2790,1715)'),
       ('MLO','prior',1804,1418,'MLO pri painted (1804,1418)'),('CC','prior',1676,1699,'CC pri painted (1676,1699)'),
       ('CC','prior',1712,1472,'CC pri painted (1712,1472)'),('MLO','prior',3210,1538,'MLO pri painted (3210,1538)'),
       ('MLO','prior',2996,1788,'MLO pri painted (2996,1788)')]
H=80; Z=6
tiles=[]
for v,r,cy,cx,lab in items:
    a=np.load(f'{LAB}/data/w34/{v}_{r}.npy').astype(float)[cy-H:cy+H,cx-H:cx+H]
    lo,hi=np.percentile(a,[2,100]); b=(np.clip((a-lo)/(hi-lo),0,1)**0.8*255).astype(np.uint8)
    im=Image.fromarray(b).resize((2*H*Z,2*H*Z),Image.BICUBIC).convert('RGB')
    d=ImageDraw.Draw(im); d.text((6,4),lab,fill=(255,255,0)); d.line([(10,2*H*Z-12),(10+int(Z/0.07),2*H*Z-12)],fill=(255,255,0),width=2)  # 1 mm bar
    tiles.append(im)
W=2*H*Z
for name,idx in [('w34_four_a.png',[0,1,2,3,4]),('w34_four_b.png',[5,6,7,8,9])]:
    out=Image.new('RGB',(W*5,W))
    for k,i in enumerate(idx): out.paste(tiles[i],(k*W,0))
    out=out.resize((W*5//2,W//2),Image.LANCZOS) if False else out
    out.save('/tmp/revS/chk/'+name); print(name,out.size)
