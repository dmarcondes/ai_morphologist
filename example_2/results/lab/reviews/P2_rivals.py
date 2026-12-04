"""For chosen frames: the missed targets next to the frame's highest-scoring non-mine objects (label 0), visible | thermal crops.
-> /tmp/p2/rivals_<tag>.png . Row: frame; first cells = missed boxes (red), then the 8 top label-0 objects by final log-odds."""
import sys, pickle, numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0,'reviews'); from P2_panel import load, match
F=pickle.load(open('work/r2/runs/final_r2/full.pkl','rb')); Lb=pickle.load(open('work/r2/runs/final_r2/labels.pkl','rb'))
tag=sys.argv[1]; fids=sys.argv[2:]; C=88; NC=11
W=Image.new('RGB',(NC*(2*C+4),len(fids)*(C+14)),(30,30,30)); d=ImageDraw.Draw(W)
for ri,fid in enumerate(fids):
    rgb,lw,boxes,cls,pts=load(fid); tf,pu=match(boxes,pts); O=F[fid]; lab=Lb[fid]
    sz=np.median(np.sqrt((boxes[:,2]-boxes[:,0]+1)*(boxes[:,3]-boxes[:,1]+1))); h=int(max(12,min(40,1.3*sz)))
    cells=[((b[0]+b[2])/2,(b[1]+b[3])/2,f'MISS {cls[j][:2]}{cls[j][3]}',(255,60,60)) for j,b in enumerate(boxes) if tf[j]<0][:3]
    k=np.nonzero(lab==0)[0]; k=k[np.argsort(-O['L'][k])][:NC-len(cells)]
    cells+=[(O['y'][i],O['x'][i],f'L{O["L"][i]:.1f} v{O["U"][i,0]:.0f}/{O["U"][i,1]:.0f} r{O["r"][i]:.0f}',(255,255,255)) for i in k]
    for ci,(y,x,txt,col) in enumerate(cells):
        yy,xx=int(round(y)),int(round(x))
        def crop(im):
            p=np.pad(im,((h,h),(h,h),(0,0))); return Image.fromarray(p[yy:yy+2*h,xx:xx+2*h]).resize((C,C),Image.BICUBIC)
        ox=ci*(2*C+4); oy=ri*(C+14); W.paste(crop(rgb),(ox,oy+12)); W.paste(crop(lw),(ox+C,oy+12)); d.text((ox+1,oy),(fid+' ' if ci==0 else '')+txt,fill=col)
W.save(f'/tmp/p2/rivals_{tag}.png')
