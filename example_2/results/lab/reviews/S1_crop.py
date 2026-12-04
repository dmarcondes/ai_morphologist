"""Reviewer S: zoomed crops. usage: python reviews/S1_crop.py out.png fid:y:x:half [fid:y:x:half ...]
Each item -> RGB crop over LWIR crop, x6 nearest... bicubic, boxes drawn; if y,x = 'm<i>' uses box i centre."""
import sys, numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0,'/lab/reviews')
from S1_view import load, match, COL
def crop(fid,y,x,h,Z=384):
    rgb,lw,boxes,cls,mines,thr=load(fid); found,m,used=match(boxes,mines,thr)
    y0,x0=int(y-h),int(x-h); s=Z/(2*h); out=[]
    for a in (rgb,lw):
        p=np.zeros((2*h,2*h,3),np.uint8)
        ya,yb=max(y0,0),min(y0+2*h,512); xa,xb=max(x0,0),min(x0+2*h,640)
        p[ya-y0:yb-y0,xa-x0:xb-x0]=a[ya:yb,xa:xb]
        im=Image.fromarray(p).resize((Z,Z),Image.BICUBIC); d=ImageDraw.Draw(im)
        for (b0,b1,b2,b3),c,f in zip(boxes,cls,found):
            d.rectangle([(b1-x0)*s,(b0-y0)*s,(b3+1-x0)*s,(b2+1-y0)*s],outline=COL[c] if f else (255,0,0))
        for (my,mx,ms),u in zip(m,used):
            cx,cy=(mx-x0+.5)*s,(my-y0+.5)*s
            d.line([cx-6,cy,cx+6,cy],fill=(0,255,0) if u else (255,0,255),width=2); d.line([cx,cy-6,cx,cy+6],fill=(0,255,0) if u else (255,0,255),width=2)
        d.text((3,3),f'{fid} y{int(y)} x{int(x)} h{h}',fill=(255,255,0)); out.append(im)
    W=Image.new('RGB',(Z,2*Z)); W.paste(out[0],(0,0)); W.paste(out[1],(0,Z)); return W
if __name__=='__main__':
    items=sys.argv[2:]; tiles=[]
    for it in items:
        fid,y,x,h=it.split(':')
        if y.startswith('m'):
            b=load(fid)[2][int(y[1:])]; y=(b[0]+b[2])/2; x=(b[1]+b[3])/2
        tiles.append(crop(fid,float(y),float(x),int(h)))
    W=Image.new('RGB',(384*len(tiles),768))
    for i,t in enumerate(tiles): W.paste(t,(384*i,0))
    W.save(sys.argv[1]); print('saved',sys.argv[1])
