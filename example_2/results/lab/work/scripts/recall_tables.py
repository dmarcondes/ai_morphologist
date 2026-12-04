"""Recall of the final operator by class, session and box size, and evidence of targets against the frame's
strongest background candidates. Inputs: work/tables/targets_final2.tsv, cands_final2.pkl (error_table.py 9 2).
Output: work/tables/recall_tables.txt"""
import sys, csv, numpy as np, pickle
SUF=sys.argv[1] if len(sys.argv)>1 else '2'
T=list(csv.DictReader(open('work/tables/targets_final%s.tsv'%SUF),delimiter='\t'))
rb=np.array([float(t['radius_px']) for t in T]); fd=np.array([t['found']=='1' for t in T]); cl=np.array([t['class'] for t in T]); tm=np.array([t['time'] for t in T]); bd=np.array([t['border']=='1' for t in T])
out=['Final operator on the 217 dev frames: targets found, by class, session and size (work/tables/targets_final%s.tsv)'%SUF,'','class x session: found/total (recall)']
for c in ['at_plastic','at_metal','ap_plastic','ap_metal']:
    out.append('  %-10s '%c+'  '.join('%s %3d/%3d (%.2f)'%(s[:4],fd[(cl==c)&(tm==s)].sum(),((cl==c)&(tm==s)).sum(),fd[(cl==c)&(tm==s)].mean()) for s in ['morning','noon','afternoon'])+'   all %d/%d (%.2f)'%(fd[cl==c].sum(),(cl==c).sum(),fd[cl==c].mean()))
out+=['','box half-size (px): found/total (recall), AT | AP']
at=np.char.startswith(cl,'at')
for lo,hi in [(0,3),(3,4),(4,5),(5,6),(6,8),(8,11),(11,14),(14,18),(18,40)]:
    m=(rb>=lo)&(rb<hi); f=lambda q: '%3d/%3d (%.2f)'%(fd[q].sum(),q.sum(),fd[q].mean() if q.any() else 0)
    out.append('  %2d-%2d: all %s | AT %s | AP %s'%(lo,hi,f(m),f(m&at),f(m&~at)))
out+=['','border-touching boxes: %d/%d found (%.2f); interior %d/%d (%.2f)'%(fd[bd].sum(),bd.sum(),fd[bd].mean(),fd[~bd].sum(),(~bd).sum(),fd[~bd].mean())]
D=pickle.load(open('work/tables/cands_final%s.pkl'%SUF,'rb'))
uv=np.array([float(t['u_V']) for t in T]); ut=np.array([float(t['u_Th']) for t in T])
out+=['','evidence of the most probable candidate inside each target box, by box half-size:']
for lo,hi in [(0,4),(4,6),(6,8),(8,11),(11,40)]:
    m=(rb>=lo)&(rb<hi); out.append('  half-size %2d-%2d: n=%4d  u_V quantiles 10/25/50/75: %s   u_Th: %s   frac(u_V<6 and u_Th<6)=%.2f'%(lo,hi,m.sum(),np.round(np.percentile(uv[m],[10,25,50,75]),1).tolist(),np.round(np.percentile(ut[m],[10,25,50,75]),1).tolist(),((uv[m]<6)&(ut[m]<6)).mean()))
top=[]
for d in D.values():
    b=~d['inbox']
    for j in range(4):
        m=b&(d['band']==j)
        if m.any(): top.append((j,d['U'][m,0].max(),np.sort(d['U'][m,0])[-5] if m.sum()>=5 else 0))
top=np.array(top)
for j in range(4): out.append('  background candidates (outside all boxes), band %d: per-frame max u_V: median %.1f (90%%: %.1f); 5th largest: median %.1f'%(j,np.median(top[top[:,0]==j,1]),np.percentile(top[top[:,0]==j,1],90),np.median(top[top[:,0]==j,2])))
open('work/tables/recall_tables%s.txt'%('' if SUF=='2' else SUF),'w').write('\n'.join(out)+'\n'); print('ok')
