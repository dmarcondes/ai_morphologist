"""Is the top of a mine smoother than the ground? Fine-scale texture energy t = log(1+var3x3(Y)) averaged over the central
window (side = 0.6*box side, >=3 px) of each target, as a percentile of the same average at all positions of the frame."""
import numpy as np, os, json, sys
from scipy import ndimage as ndi
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from P1_panel import match, L
rows=[]
for i in sorted(os.listdir(f'{L}/data')):
    rgb=np.load(f'{L}/data/{i}/rgb.npy').astype(float); Y=rgb@[0.299,0.587,0.114]
    t=np.load(f'{L}/data/{i}/frame_target.npz',allow_pickle=True); tod=json.load(open(f'{L}/data/{i}/frame.json'))['time_of_day']
    o=np.load(f'{L}/organiser_runs/round_1/outputs/{i}.npz'); pts,found,used=match(t['boxes'],o['mines'],float(o['threshold']))
    m=ndi.uniform_filter(Y,3); v=np.maximum(ndi.uniform_filter(Y*Y,3)-m*m,0); e=np.log1p(v)
    cache={}
    for k,(b,c) in enumerate(zip(t['boxes'],t['classes'])):
        h=b[2]-b[0]+1; w=b[3]-b[1]+1; s=max(3,int(round(0.6*min(h,w))))
        if s not in cache:
            f=ndi.uniform_filter(e,s); cache[s]=(f,np.sort(f[s:-s:2,s:-s:2].ravel()))
        f,srt=cache[s]; cy=(b[0]+b[2])//2; cx=(b[1]+b[3])//2
        val=f[max(cy-1,0):cy+2,max(cx-1,0):cx+2].min()
        pct=np.searchsorted(srt,val)/len(srt)
        rows.append((i,tod,str(c),np.sqrt(h*w),found[k]>=0,pct))
import collections
R=np.array([(r[3],r[4],r[5]) for r in rows]); tod=np.array([r[1] for r in rows]); cls=np.array([r[2] for r in rows])
def line(name,m):
    p=R[m,2]; print('%-28s n=%4d  median pct %.3f  below 1%%: %.2f  below 5%%: %.2f  below 20%%: %.2f'%(name,m.sum(),np.median(p),(p<.01).mean(),(p<.05).mean(),(p<.2).mean()))
line('all',np.ones(len(R),bool))
for s in ['morning','noon','afternoon']:
    for c in ['at_plastic','at_metal','ap_plastic','ap_metal']: line(s+' '+c,(tod==s)&(cls==c))
for lo,hi in [(0,8),(8,12),(12,16),(16,22),(22,30),(30,80)]: line('box size %d-%d'%(lo,hi),(R[:,0]>=lo)&(R[:,0]<hi))
line('missed by lab',R[:,1]==0); line('found by lab',R[:,1]==1)
for lo,hi in [(0,8),(8,12),(12,16),(16,22),(22,30),(30,80)]: line('missed, size %d-%d'%(lo,hi),(R[:,1]==0)&(R[:,0]>=lo)&(R[:,0]<hi))
np.save('/tmp/revP/flat_rows.npy',np.array(rows,dtype=object),allow_pickle=True)
