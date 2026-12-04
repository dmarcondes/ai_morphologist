"""For every missed box of the round-3 organiser run: best score of any returned object inside the box (+2 px), its rank among the frame's unanswered objects,
and the number of answers of the frame. Output /tmp/P3/missscore.tsv"""
import numpy as np, os, sys
sys.path.insert(0,'/lab/reviews')
from P3_view import match
L='/lab'
rows=[]
for f in sorted(os.listdir(f'{L}/data')):
    t=np.load(f'{L}/data/{f}/frame_target.npz',allow_pickle=True); boxes=t['boxes']; cls=[str(c) for c in t['classes']]
    o=np.load(f'{L}/organiser_runs/round_3/outputs/{f}.npz'); M=o['mines']; th=float(o['threshold'])
    ans=M[M[:,2]>=th] if len(M) else M; rest=M[M[:,2]<th] if len(M) else M
    found,used=match(boxes,ans)
    inany=np.zeros(len(rest),bool)
    for b in boxes: inany|=(rest[:,0]>=b[0]-2)&(rest[:,0]<=b[2]+2)&(rest[:,1]>=b[1]-2)&(rest[:,1]<=b[3]+2)
    for i,b in enumerate(boxes):
        if found[i]>=0: continue
        ins=(rest[:,0]>=b[0]-2)&(rest[:,0]<=b[2]+2)&(rest[:,1]>=b[1]-2)&(rest[:,1]<=b[3]+2)
        s=rest[ins,2].max() if ins.any() else np.nan
        above=int(((rest[:,2]>s)&~inany).sum()) if ins.any() else -1
        border=min(b[0],b[1],511-b[2],639-b[3])<=0
        rows.append((f,cls[i],max(b[2]-b[0],b[3]-b[1])+1,border,s,above,len(ans),len(M)))
with open('/tmp/P3/missscore.tsv','w') as g:
    g.write('frame\tcls\tsize\tborder\tbest_score\tnonbox_above\tn_ans\tn_obj\n')
    for r in rows: g.write('\t'.join(str(x) for x in r)+'\n')
s=np.array([r[4] for r in rows]); a=np.array([r[5] for r in rows])
print('misses',len(rows),'no object in box',int(np.isnan(s).sum()))
print('best score quartiles',np.nanpercentile(s,[10,25,50,75,90]).round(2))
print('non-box unanswered objects above: 0:',int((a==0).sum()),' <=2:',int(((a>=0)&(a<=2)).sum()),' <=5:',int(((a>=0)&(a<=5)).sum()),' <=10:',int(((a>=0)&(a<=10)).sum()))
