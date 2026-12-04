"""Regularity of the sensor anchors on dev (from E2_spacing_run outputs) against the null law of uniform points
with a 20 px hard core (E2_cv_null.py): for each dev frame with >= 4 anchors, the null probability of a cv at most
the observed one (a one-sided p-value of 'regular'). Usage: E2_cv_dev.py /tmp/revE2/spacing/frames_dev.tsv"""
import sys, csv, numpy as np
rng=np.random.default_rng(1); H,W=512,640
def cv(p):
    d=np.hypot(p[:,0][:,None]-p[:,0][None],p[:,1][:,None]-p[:,1][None]); np.fill_diagonal(d,np.inf); nn=d.min(1); return nn.std()/nn.mean()
def sample(n,core=20):
    pts=[]
    while len(pts)<n:
        q=rng.uniform([0,0],[H,W])
        if all(np.hypot(*(q-x))>=core for x in pts): pts.append(q)
    return np.array(pts)
null={}
rows=list(csv.DictReader(open(sys.argv[1]),delimiter='\t'))
ka=[k for k in rows[0] if 'anchor' in k and ('n' in k)][0]; kc=[k for k in rows[0] if k.startswith('cv')][0]
p=[];
for r in rows:
    n=int(float(r[ka])) if r[ka] not in ('','nan') else 0
    if n<4 or r[kc] in ('','nan','None'): continue
    if n not in null: null[n]=np.array([cv(sample(n)) for _ in range(1000)])
    p.append(((null[n]<=float(r[kc])).mean(),n,float(r[kc])))
p=np.array(p); print('frames with >=4 anchors:',len(p))
print('null 5%% quantile of cv by n:',{n:round(float(np.quantile(v,0.05)),2) for n,v in sorted(null.items())})
for a in [0.01,0.05,0.10]: print('share of dev frames regular at level %.2f: %.2f'%(a,(p[:,0]<=a).mean()))
print('share passing cv<0.5:',(p[:,2]<0.5).mean())
