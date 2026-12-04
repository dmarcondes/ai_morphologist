"""show top candidates of a cue on a frame: python3 show_cands.py pkl cue fid out [N]"""
import sys, pickle, numpy as np
sys.path.insert(0,'work/lib'); sys.path.insert(0,'work/scripts'); import feat, show
from PIL import Image, ImageDraw
res=pickle.load(open(sys.argv[1],'rb')); cue=sys.argv[2]; fid=sys.argv[3]; N=int(sys.argv[5]) if len(sys.argv)>5 else 25
c=res[fid][cue]; c=c[np.argsort(-c[:,3])]
t=np.load('data/%s/frame_target.npz'%fid,allow_pickle=True); B=t['boxes'].astype(float)
rb=np.sqrt((B[:,2]-B[:,0]+1)*(B[:,3]-B[:,1]+1))/2; rAT=np.median(rb)
c=c[(feat.RADII[c[:,2].astype(int)]>=0.2*rAT)&(feat.RADII[c[:,2].astype(int)]<=1.3*rAT)]
# greedy NMS across scales
keep=[]
for row in c:
    if all(np.hypot(row[0]-k[0],row[1]-k[1])>max(feat.RADII[int(row[2])],feat.RADII[int(k[2])]) for k in keep): keep.append(row)
    if len(keep)>=N: break
S=2; P=show.panel(fid,scale=S); I=Image.fromarray(P); d=ImageDraw.Draw(I)
for i,(y,x,s,z) in enumerate(keep):
    r=feat.RADII[int(s)]
    for off in (0,640*S):
        d.ellipse([off+(x-r)*S,(y-r)*S,off+(x+r)*S,(y+r)*S],outline=(255,0,0))
        d.text((off+(x+r)*S+2,(y-r)*S),'%d:%.0f'%(i+1,z),fill=(255,255,0))
I.save(sys.argv[4])
