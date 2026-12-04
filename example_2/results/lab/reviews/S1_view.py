"""Reviewer S, round 1: frame viewer. RGB|LWIR side by side, boxes by class, organiser answers.
usage: python reviews/S1_view.py f0019 [scale]  -> /tmp/S1/view_<id>.png"""
import sys, json, numpy as np
from PIL import Image, ImageDraw
D='/lab'
COL={'ap_plastic':(255,255,0),'ap_metal':(255,128,0),'at_plastic':(255,255,255),'at_metal':(0,255,255)}
def load(fid):
    rgb=np.load(f'{D}/data/{fid}/rgb.npy'); lw=np.load(f'{D}/data/{fid}/lwir.npy')
    t=np.load(f'{D}/data/{fid}/frame_target.npz',allow_pickle=True)
    o=np.load(f'{D}/organiser_runs/round_1/outputs/{fid}.npz',allow_pickle=True)
    return rgb,lw,t['boxes'],[str(c) for c in t['classes']],o['mines'],float(o['threshold'])
def match(boxes,mines,thr):
    m=mines[mines[:,2]>=thr]; m=m[np.argsort(-m[:,2])]
    found=np.zeros(len(boxes),bool); used=np.zeros(len(m),bool)
    for j,(y,x,s) in enumerate(m):
        for i,(y0,x0,y1,x1) in enumerate(boxes):
            if not found[i] and y0-2<=y<=y1+2 and x0-2<=x<=x1+2:
                found[i]=True; used[j]=True; break
    return found,m,used
def view(fid,sc=2):
    rgb,lw,boxes,cls,mines,thr=load(fid)
    found,m,used=match(boxes,mines,thr)
    ims=[]
    for a in (rgb,lw):
        im=Image.fromarray(a).resize((640*sc,512*sc),Image.BICUBIC); d=ImageDraw.Draw(im)
        for (y0,x0,y1,x1),c,f in zip(boxes,cls,found):
            d.rectangle([x0*sc-2,y0*sc-2,x1*sc+2,y1*sc+2],outline=COL[c],width=1 if f else 3)
            if not f: d.text((x0*sc,y0*sc-12),'MISS',fill=(255,0,0))
        for (y,x,s),u in zip(m,used):
            if not u:
                d.ellipse([x*sc-9,y*sc-9,x*sc+9,y*sc+9],outline=(255,0,0),width=2); d.text((x*sc+10,y*sc),'FA %.1f'%s,fill=(255,0,0))
        ims.append(im)
    W=Image.new('RGB',(1280*sc,512*sc)); W.paste(ims[0],(0,0)); W.paste(ims[1],(640*sc,0))
    W.save(f'/tmp/S1/view_{fid}.png'); 
    meta=json.load(open(f'{D}/data/{fid}/frame.json'))
    print(fid,meta,'boxes',len(boxes),'found',int(found.sum()),'FA',int((~used).sum()))
if __name__=='__main__':
    sc=int(sys.argv[2]) if len(sys.argv)>2 else 2
    for f in sys.argv[1].split(','): view(f,sc)
