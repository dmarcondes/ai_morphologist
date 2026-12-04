"""overlay a run's predictions: python3 show_run.py run fid out [thr] ; green=TP, red=FA (score shown), boxes: white found / yellow missed"""
import sys, numpy as np
sys.path.insert(0,'work/lib'); sys.path.insert(0,'work/scripts'); import evalmines, show
from PIL import Image, ImageDraw
run,fid,out=sys.argv[1:4]; thr=float(sys.argv[4]) if len(sys.argv)>4 else None
P=np.load('work/runs/%s/pred.npz'%run); m=P[fid]; thr=float(P[fid+'_thr']) if thr is None else thr
t=np.load('data/%s/frame_target.npz'%fid,allow_pickle=True); r=evalmines.count(m,thr,t['boxes'],t['classes'])
S=2; rgb=np.load('data/%s/rgb.npy'%fid); lw=np.load('data/%s/lwir.npy'%fid)
ims=[]
for im in (rgb,lw):
    I=Image.fromarray(im).resize((640*S,512*S),Image.BICUBIC); d=ImageDraw.Draw(I)
    for b,tk,c in zip(t['boxes'],r['taken'],t['classes']):
        d.rectangle([b[1]*S-3,b[0]*S-3,b[3]*S+3,b[2]*S+3],outline=(255,255,255) if tk else (255,255,0),width=1 if tk else 3)
        if not tk: d.text((b[3]*S+5,b[2]*S),str(c)[:2]+str(c)[3],fill=(255,255,0))
    for (y,x,s),a in zip(r['kept'],r['assign']):
        col=(0,255,0) if a>=0 else (255,0,0)
        d.ellipse([x*S-5,y*S-5,x*S+5,y*S+5],outline=col,width=2)
        if a<0: d.text((x*S+7,y*S-12),'%.1f'%s,fill=col)
    ims.append(np.asarray(I))
Image.fromarray(np.concatenate(ims,1)).save(out)
print(fid,'thr',thr,'ap_miss',r['ap_miss'],'at_miss',r['at_miss'],'fa',r['fa'])
