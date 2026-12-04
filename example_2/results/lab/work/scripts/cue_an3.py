"""compact separability table. columns: groups; rows: cues; entries adm0/same0 (fraction of targets with no background
candidate above them: within the frame's admissible scale range / within the target's own scale band)."""
import pickle, numpy as np, json, sys
sys.path.insert(0,'work/lib'); import feat
res=pickle.load(open(sys.argv[1],'rb')); R=feat.RADII; rows=[]
for fid,cu in sorted(res.items()):
    t=np.load('data/%s/frame_target.npz'%fid,allow_pickle=True); B=t['boxes'].astype(float); C=[str(c) for c in t['classes']]
    tod=json.load(open('data/%s/frame.json'%fid))['time_of_day'][:4]
    if not len(B): continue
    rb=np.sqrt((B[:,2]-B[:,0]+1)*(B[:,3]-B[:,1]+1))/2
    at=np.array([c.startswith('at') for c in C]); rAT=np.median(rb[at]) if at.any() else np.median(rb)*2
    for k,c in cu.items():
        y,x,s,z=c.T; r=R[s.astype(int)]; inany=np.zeros(len(c),bool)
        for b in B: inany|=(y>=b[0]-2)&(y<=b[2]+2)&(x>=b[1]-2)&(x<=b[3]+2)
        for i,b in enumerate(B):
            ins=(y>=b[0]-2)&(y<=b[2]+2)&(x>=b[1]-2)&(x<=b[3]+2)&(r>=0.5*rb[i])&(r<=1.3*rb[i])
            best=z[ins].max() if ins.any() else -1e9
            rows.append((k,tod,C[i][:2],rb[i],int(((z>best)&~inany&(r>=0.2*rAT)&(r<=1.3*rAT)).sum()),int(((z>best)&~inany&(r>=0.6*rb[i])&(r<=1.5*rb[i])).sum())))
G=[('morn-at',lambda r:r[1]=='morn' and r[2]=='at'),('noon-at',lambda r:r[1]=='noon' and r[2]=='at'),('afte-at',lambda r:r[1]=='afte' and r[2]=='at'),
   ('morn-ap',lambda r:r[1]=='morn' and r[2]=='ap'),('noon-ap',lambda r:r[1]=='noon' and r[2]=='ap'),('afte-ap',lambda r:r[1]=='afte' and r[2]=='ap'),
   ('r<4',lambda r:r[3]<4),('r4-7',lambda r:4<=r[3]<7),('r7-11',lambda r:7<=r[3]<11),('r11-16',lambda r:11<=r[3]<16),('r>16',lambda r:r[3]>=16),('ALL',lambda r:True)]
print('%-12s'%'cue'+' '.join('%-9s'%g for g,_ in G)+'   (adm0/same0, %)')
for k in dict.fromkeys(r[0] for r in rows):
    v=[r for r in rows if r[0]==k]; line='%-12s'%k
    for g,f in G:
        u=[r for r in v if f(r)]
        line+='%2.0f/%2.0f     '%(100*np.mean([r[4]==0 for r in u]),100*np.mean([r[5]==0 for r in u])) if u else '  -      '
    print(line)
