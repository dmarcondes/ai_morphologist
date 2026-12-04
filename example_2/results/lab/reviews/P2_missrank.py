"""For every missed box: best sub-threshold object of the organiser's output inside it (±2 px), its score and its rank among
the frame's unanswered objects. -> /tmp/p2/missrank.csv"""
import sys, numpy as np
sys.path.insert(0,'reviews'); from P2_panel import match
out=[]
for i in range(1,218):
    fid=f'f{i:04d}'; t=np.load(f'data/{fid}/frame_target.npz',allow_pickle=True); boxes=t['boxes']; cls=[str(c) for c in t['classes']]
    o=np.load(f'organiser_runs/round_2/outputs/{fid}.npz'); m=o['mines']; ans=m[m[:,2]>=0]; rest=m[m[:,2]<0]
    tf,pu=match(boxes,ans)
    rs=np.sort(rest[:,2])[::-1]
    for j,b in enumerate(boxes):
        if tf[j]>=0: continue
        ins=(rest[:,0]>=b[0]-2)&(rest[:,0]<=b[2]+2)&(rest[:,1]>=b[1]-2)&(rest[:,1]<=b[3]+2)
        sc=rest[ins,2].max() if ins.any() else np.nan
        rk=int((rs>sc).sum())+1 if ins.any() else -1
        border=min(b[0],b[1],511-b[2],639-b[3])<=1
        out.append((fid,cls[j],max(b[2]-b[0],b[3]-b[1])+1,sc,rk,len(rest),int(border)))
import csv
w=csv.writer(open('/tmp/p2/missrank.csv','w')); w.writerow('fid cls size score rank nrest border'.split()); w.writerows(out)
a=np.array([(r[3],r[4],r[2],r[6]) for r in out],float)
print('misses',len(a),'no object in box',int(np.isnan(a[:,0]).sum()),'border',int(a[:,3].sum()))
ok=~np.isnan(a[:,0])
print('score quantiles of best in-box object',np.percentile(a[ok,0],[5,25,50,75,95]).round(1))
for k in (1,2,3,5,10,20,50): print('rank<=',k,int(((a[:,1]>0)&(a[:,1]<=k)).sum()))
