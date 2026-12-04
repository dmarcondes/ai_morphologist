"""P2_panel.py  fid [fid...]  -> /tmp/p2/panel_<fid>.png
RGB | LWIR side by side, target boxes (AT=cyan, AP=yellow; missed = red thick), answer points (green + = hit, magenta x = false)."""
import sys, numpy as np, json
from PIL import Image, ImageDraw
RUN='organiser_runs/round_2/outputs'
def match(boxes, pts, tol=2):
    # greedy by score as PROBLEM.md: each target found by one point, highest score first
    order=np.argsort(-pts[:,2]) if len(pts) else []
    tfound=-np.ones(len(boxes),int); pused=-np.ones(len(pts),int)
    for i in order:
        y,x=pts[i,:2]
        for j,b in enumerate(boxes):
            if tfound[j]<0 and b[0]-tol<=y<=b[2]+tol and b[1]-tol<=x<=b[3]+tol:
                tfound[j]=i; pused[i]=j; break
    return tfound,pused
def load(fid):
    rgb=np.load(f'data/{fid}/rgb.npy'); lw=np.load(f'data/{fid}/lwir.npy')
    t=np.load(f'data/{fid}/frame_target.npz',allow_pickle=True)
    o=np.load(f'{RUN}/{fid}.npz'); pts=o['mines']; pts=pts[pts[:,2]>=float(o['threshold'])]
    return rgb,lw,t['boxes'],[str(c) for c in t['classes']],pts
def panel(fid, scale=2, draw=True):
    rgb,lw,boxes,cls,pts=load(fid)
    tf,pu=match(boxes,pts)
    ims=[]
    for im in (rgb,lw):
        I=Image.fromarray(im).resize((640*scale,512*scale),Image.LANCZOS); d=ImageDraw.Draw(I)
        if draw:
            for j,b in enumerate(boxes):
                col=(0,255,255) if cls[j].startswith('at') else (255,255,0)
                if tf[j]<0: col=(255,0,0)
                d.rectangle([b[1]*scale-2,b[0]*scale-2,b[3]*scale+2,b[2]*scale+2],outline=col,width=1 if tf[j]>=0 else 2)
                d.text((b[1]*scale,b[0]*scale-12),cls[j][:2]+cls[j][3]+('!' if tf[j]<0 else ''),fill=col)
            for i,p in enumerate(pts):
                y,x=p[0]*scale,p[1]*scale
                if pu[i]>=0: d.line([x-4,y,x+4,y],fill=(0,255,0)); d.line([x,y-4,x,y+4],fill=(0,255,0))
                else:
                    d.line([x-6,y-6,x+6,y+6],fill=(255,0,255),width=2); d.line([x-6,y+6,x+6,y-6],fill=(255,0,255),width=2)
        ims.append(I)
    W=Image.new('RGB',(640*scale*2+6,512*scale)); W.paste(ims[0],(0,0)); W.paste(ims[1],(640*scale+6,0))
    return W
if __name__=='__main__':
    for fid in sys.argv[1:]:
        raw=fid.endswith(':raw'); fid=fid.split(':')[0]
        panel(fid,draw=not raw).save(f'/tmp/p2/panel_{fid}{"_raw" if raw else ""}.png')
