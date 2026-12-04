"""Reviewer M: six frames with their boxes (AT yellow, AP cyan) and the operator's answers (green +) -> /tmp/revM/layout.png"""
import numpy as np, sys
from PIL import Image, ImageDraw
fr=sys.argv[1:] or ['f0019','f0058','f0102','f0126','f0188','f0196']
tiles=[]
for f in fr:
    rgb=np.load('data/%s/rgb.npy'%f); t=np.load('data/%s/frame_target.npz'%f,allow_pickle=True); o=np.load('organiser_runs/round_1/outputs/%s.npz'%f)
    I=Image.fromarray(rgb); d=ImageDraw.Draw(I)
    for b,c in zip(t['boxes'],t['classes']): d.rectangle([b[1]-1,b[0]-1,b[3]+1,b[2]+1],outline=(255,255,0) if str(c).startswith('at') else (0,255,255))
    for y,x,s in o['mines']:
        if s>=float(o['threshold']): d.line([x-5,y,x+5,y],fill=(0,255,0)); d.line([x,y-5,x,y+5],fill=(0,255,0))
    d.text((4,4),f,fill=(255,0,0)); tiles.append(np.asarray(I))
Image.fromarray(np.concatenate([np.concatenate(tiles[:3],1),np.concatenate(tiles[3:],1)],0)).save('/tmp/revM/layout.png')
