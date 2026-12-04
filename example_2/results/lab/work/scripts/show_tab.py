"""crops of top non-target candidates by a column of the candidate table: python3 show_tab.py ctab col out [per_frame]"""
import sys, pickle, numpy as np
from PIL import Image
tab=pickle.load(open(sys.argv[1],'rb')); col=int(sys.argv[2]); out=sys.argv[3]
sys.path.insert(0,'work/scripts'); import mix
items=[]
for f in sorted(tab)[::4]:
    c=tab[f]; t=np.load('data/%s/frame_target.npz'%f,allow_pickle=True); B=t['boxes']
    u=mix.unit_exp(c[:,2],c[:,col]); inb=np.zeros(len(c),bool)
    for b in B: inb|=(c[:,0]>=b[0]-4)&(c[:,0]<=b[2]+4)&(c[:,1]>=b[1]-4)&(c[:,1]<=b[3]+4)
    o=np.argsort(-np.where(inb,-1,u))[:2]
    for i in o: items.append((u[i],f,c[i]))
items.sort(key=lambda t:-t[0]); items=items[:60]; tiles=[]
for u,f,c in items:
    rgb=np.load('data/%s/rgb.npy'%f); lw=np.load('data/%s/lwir.npy'%f); y,x,r=int(c[0]),int(c[1]),int(max(3*c[2],12))
    ps=[]
    for im in (rgb,lw):
        p=np.pad(im,((r,r),(r,r),(0,0))); ps.append(np.asarray(Image.fromarray(p[y:y+2*r+1,x:x+2*r+1]).resize((80,80),Image.BICUBIC)))
    tiles.append(np.concatenate(ps,0))
rows=[np.concatenate(tiles[i:i+15],1) for i in range(0,len(tiles),15)]
Image.fromarray(np.concatenate(rows,0)).save(out); print(' '.join('%s:%.0f(r%.0f)'%(f,u,c[2]) for u,f,c in items[:30]))
