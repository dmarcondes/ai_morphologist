"""E1: full-frame view of rgb and lwir with target boxes (green AT, cyan AP) and answer points (red; score printed)."""
import sys, numpy as np, json
from PIL import Image, ImageDraw
L='/lab/'
def view(fid, out):
    rgb=np.load(L+f'data/{fid}/rgb.npy'); lw=np.load(L+f'data/{fid}/lwir.npy'); t=np.load(L+f'data/{fid}/frame_target.npz')
    o=np.load(L+f'organiser_runs/round_1/outputs/{fid}.npz'); m=o['mines']; m=m[m[:,2]>=o['threshold']]
    ims=[]
    for a in (rgb,lw):
        im=Image.fromarray(a).convert('RGB'); d=ImageDraw.Draw(im)
        for b,c in zip(t['boxes'],t['classes']):
            y0,x0,y1,x1=map(int,b); d.rectangle([x0,y0,x1,y1],outline=(0,255,0) if str(c).startswith('at') else (0,255,255))
        for y,x,s in m:
            d.line([x-5,y,x+5,y],fill=(255,0,0),width=2); d.line([x,y-5,x,y+5],fill=(255,0,0),width=2); d.text((x+6,y-6),'%.1f'%s,fill=(255,0,0))
        ims.append(im)
    W=Image.new('RGB',(1290,512),(80,80,80)); W.paste(ims[0],(0,0)); W.paste(ims[1],(650,0)); W.save(out)
if __name__=='__main__':
    for f in sys.argv[2:]: view(f, sys.argv[1]+f'/{f}.png')
