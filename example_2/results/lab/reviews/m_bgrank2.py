"""Reviewer M: margins of the targets over the strongest background peak of their frame, per band (from /tmp/revM/bgrank_full.npz).
margin = (target's strongest own peak - strongest background peak of that band) / beta of the band: nats of the lab's own law."""
import numpy as np, csv
Z=np.load('/tmp/revM/bgrank_full.npz'); T=list(csv.DictReader(open('work/tables/targets_final3.tsv'),delimiter='\t')); k={}; rows=[]
def band(r): return int(np.clip(np.digitize(max(r,2.0),[2,3.91,7.63,14.9])-1,0,3))
for r in T:
    f=r['frame']; i=k.get(f,0); k[f]=i+1; o=Z[f][i]; b=band(float(r['radius_px']))
    def best(s,bands):
        m=[o[s,bb,2] for bb in bands if np.isfinite(o[s,bb,2])]; return max(m) if m else -99
    rows.append((r['time'],r['class'],float(r['radius_px']),int(r['found']),best(0,[b]),best(0,range(4)),best(1,[b]),best(1,range(4)),best(0,[max(b-1,0),b,min(b+1,3)])))
tm=np.array([r[0] for r in rows]); cl=np.array([r[1] for r in rows]); R=np.array([r[2:] for r in rows],float); half,found,vown,vany,town,tany,vadj=R.T
def line(nm,s):
    if s.sum()==0: return
    print('%-30s n=%4d | V, band of the box size: margin>0 %.2f  >1 %.2f  >2 %.2f  >4 %.2f | V, any band: >0 %.2f >2 %.2f | Th, any band: >0 %.2f >2 %.2f | V or Th, any band >2: %.2f'%(nm,s.sum(),(vown[s]>0).mean(),(vown[s]>1).mean(),(vown[s]>2).mean(),(vown[s]>4).mean(),(vany[s]>0).mean(),(vany[s]>2).mean(),(tany[s]>0).mean(),(tany[s]>2).mean(),((vany[s]>2)|(tany[s]>2)).mean()))
line('found',found==1); line('missed',found==0)
for a,b in [(0,4),(4,6),(6,8),(8,11),(11,99)]: line('missed half-size %d-%d'%(a,b),(found==0)&(half>=a)&(half<b))
for t_ in ['morning','noon','afternoon']:
    for c in ['at_plastic','at_metal','ap_plastic','ap_metal']: line('missed %s %s'%(t_,c),(found==0)&(tm==t_)&(cl==c))
ms=found==0
print('missed targets by V margin in the band of the box size: quartiles',np.round(np.percentile(vown[ms&(vown>-90)],[10,25,50,75,90]),2),' no own-band V peak in the box: %d'%((vown<=-90)&ms).sum())
print('found targets, same: quartiles',np.round(np.percentile(vown[(found==1)&(vown>-90)],[10,25,50,75,90]),2))
