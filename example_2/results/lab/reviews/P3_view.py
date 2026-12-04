"""Render a frame: rgb | lwir with target boxes (AT cyan / AP yellow; missed = red thick) and operator points
(found = green +, false = magenta x). usage: P3_view.py fid [out.png] [scale]"""
import numpy as np, sys, json
from PIL import Image, ImageDraw
L='/lab'
def load(f):
    rgb=np.load(f'{L}/data/{f}/rgb.npy'); lw=np.load(f'{L}/data/{f}/lwir.npy')
    t=np.load(f'{L}/data/{f}/frame_target.npz',allow_pickle=True)
    o=np.load(f'{L}/organiser_runs/round_3/outputs/{f}.npz',allow_pickle=True)
    m=o['mines']; th=float(o['threshold']); m=m[m[:,2]>=th] if len(m) else m
    return rgb,lw,t['boxes'],[str(c) for c in t['classes']],m,json.load(open(f'{L}/data/{f}/frame.json'))
def match(boxes,pts,tol=2):
    """greedy by score: each point takes one free box it lies in (+tol)."""
    found=-np.ones(len(boxes),int); used=-np.ones(len(pts),int)
    for j in np.argsort(-pts[:,2]) if len(pts) else []:
        y,x=pts[j,:2]; best=None
        for i,b in enumerate(boxes):
            if found[i]<0 and b[0]-tol<=y<=b[2]+tol and b[1]-tol<=x<=b[3]+tol:
                best=i;break
        if best is not None: found[best]=j; used[j]=best
    return found,used
def render(f,scale=2):
    rgb,lw,boxes,cls,m,meta=load(f)
    found,used=match(boxes,m)
    ims=[]
    for a in (rgb,lw):
        im=Image.fromarray(a).resize((640*scale,512*scale),Image.LANCZOS); d=ImageDraw.Draw(im)
        for i,b in enumerate(boxes):
            col=(0,255,255) if cls[i].startswith('at') else (255,255,0)
            if found[i]<0: col=(255,0,0)
            d.rectangle([b[1]*scale-2,b[0]*scale-2,(b[3]+1)*scale+2,(b[2]+1)*scale+2],outline=col,width=1 if found[i]>=0 else 2)
            d.text((b[1]*scale,b[0]*scale-12),cls[i][:2]+cls[i][3]+('' if found[i]>=0 else '!'),fill=col)
        for j,p in enumerate(m):
            y,x=p[0]*scale,p[1]*scale
            if used[j]>=0: d.line([x-4,y,x+4,y],fill=(0,255,0));d.line([x,y-4,x,y+4],fill=(0,255,0))
            else:
                d.ellipse([x-9,y-9,x+9,y+9],outline=(255,0,255),width=2); d.text((x+10,y-5),'%.2f'%p[2],fill=(255,0,255))
        ims.append(im)
    W=Image.new('RGB',(640*scale*2+6,512*scale),(255,255,255)); W.paste(ims[0],(0,0)); W.paste(ims[1],(640*scale+6,0))
    return W,meta
if __name__=='__main__':
    f=sys.argv[1]; out=sys.argv[2] if len(sys.argv)>2 else f'/tmp/P3/{f}.png'; sc=int(sys.argv[3]) if len(sys.argv)>3 else 2
    W,meta=render(f,sc); W.save(out); print(f,meta,W.size)
