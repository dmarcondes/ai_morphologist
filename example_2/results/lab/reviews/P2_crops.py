"""P2_crops.py miss|fa  -> /tmp/p2/sheet_<kind>_<k>.png ; crops of every missed box / every answer on no box (RGB | LWIR), with labels.
Also writes /tmp/p2/<kind>_list.csv"""
import sys, numpy as np, json, os
from PIL import Image, ImageDraw
sys.path.insert(0,'reviews'); from P2_panel import load, match
kind=sys.argv[1]; items=[]
for i in range(1,218):
    fid=f'f{i:04d}'; rgb,lw,boxes,cls,pts=load(fid); tf,pu=match(boxes,pts)
    if kind=='miss':
        for j,b in enumerate(boxes):
            if tf[j]<0: items.append((fid,(b[0]+b[2])/2,(b[1]+b[3])/2,max(b[2]-b[0],b[3]-b[1])+1,cls[j],b))
    else:
        for k,p in enumerate(pts):
            if pu[k]<0: items.append((fid,p[0],p[1],0,f'{p[2]:.1f}',None))
C=96; per=48
with open(f'/tmp/p2/{kind}_list.csv','w') as f:
    for n,it in enumerate(items): f.write(f'{n},{it[0]},{it[1]:.0f},{it[2]:.0f},{it[3]},{it[4]}\n')
for s in range(0,len(items),per):
    W=Image.new('RGB',(8*(2*C+6),6*(C+14)),(40,40,40)); d=ImageDraw.Draw(W)
    for n,it in enumerate(items[s:s+per]):
        fid,y,x,sz,lab,b=it; rgb=np.load(f'data/{fid}/rgb.npy'); lw=np.load(f'data/{fid}/lwir.npy')
        h=int(max(16,min(48,1.6*sz if sz else 24)))
        yy=int(round(y)); xx=int(round(x))
        def crop(im):
            p=np.pad(im,((h,h),(h,h),(0,0)),constant_values=0)
            return Image.fromarray(p[yy:yy+2*h,xx:xx+2*h]).resize((C,C),Image.BICUBIC if h<40 else Image.LANCZOS)
        ox=(n%8)*(2*C+6); oy=(n//8)*(C+14)
        W.paste(crop(rgb),(ox,oy+12)); W.paste(crop(lw),(ox+C,oy+12))
        d.text((ox+1,oy),f'{s+n} {fid} {lab} s{sz:.0f} h{h}',fill=(255,255,255))
        if b is not None:
            z=C/(2*h); d.rectangle([ox+(b[1]-xx+h)*z,oy+12+(b[0]-yy+h)*z,ox+(b[3]+1-xx+h)*z,oy+12+(b[2]+1-yy+h)*z],outline=(255,0,0))
        else:
            d.ellipse([ox+C/2-2,oy+12+C/2-2,ox+C/2+2,oy+12+C/2+2],outline=(0,255,0))
    W.save(f'/tmp/p2/sheet_{kind}_{s//per}.png')
print(len(items))
