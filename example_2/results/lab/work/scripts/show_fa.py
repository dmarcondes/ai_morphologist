"""crops of false alarms and misses of an offline prediction dict (pickle of {fid: (n,3)}): python3 show_fa.py preds.pkl thr out_prefix"""
import sys, pickle, numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0,'work/lib'); import evalmines
preds=pickle.load(open(sys.argv[1],'rb')); thr=float(sys.argv[2]); out=sys.argv[3]
fas=[]; miss=[]
for f,m in sorted(preds.items()):
    t=np.load('data/%s/frame_target.npz'%f,allow_pickle=True); r=evalmines.count(m,thr,t['boxes'],t['classes'])
    for (y,x,s),a in zip(r['kept'],r['assign']):
        if a<0: fas.append((s,f,y,x))
    for b,tk,c in zip(t['boxes'],r['taken'],t['classes']):
        if not tk: miss.append((f,b,str(c)))
def sheet(items,fn,R=28,S=3):
    tiles=[]
    for it in items:
        f,y,x=it[0],int(it[1]),int(it[2]); rgb=np.load('data/%s/rgb.npy'%f); lw=np.load('data/%s/lwir.npy'%f); ps=[]
        for im in (rgb,lw):
            p=np.pad(im,((R,R),(R,R),(0,0))); I=Image.fromarray(p[y:y+2*R+1,x:x+2*R+1]).resize(((2*R+1)*S,(2*R+1)*S),Image.BICUBIC)
            d=ImageDraw.Draw(I); d.text((2,2),it[3],fill=(255,255,0)); ps.append(np.asarray(I))
        tiles.append(np.concatenate(ps,0))
    nc=10
    while len(tiles)%nc: tiles.append(np.zeros_like(tiles[0]))
    Image.fromarray(np.concatenate([np.concatenate(tiles[i:i+nc],1) for i in range(0,len(tiles),nc)],0)).save(fn)
fas.sort(key=lambda t:-t[0])
sheet([(f,y,x,'%s %.1f'%(f,s)) for s,f,y,x in fas[:50]],out+'_fa.png')
rng=np.random.default_rng(0); idx=rng.choice(len(miss),min(50,len(miss)),replace=False)
sheet([(miss[i][0],(miss[i][1][0]+miss[i][1][2])//2,(miss[i][1][1]+miss[i][1][3])//2,'%s %s'%(miss[i][0],miss[i][2][:2]+miss[i][2][3])) for i in idx],out+'_miss.png')
print('fa',len(fas),'miss',len(miss))
