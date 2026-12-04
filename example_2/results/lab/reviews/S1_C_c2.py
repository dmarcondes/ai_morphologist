import sys; sys.path.insert(0,'/lab/reviews')
from S1_C_common import *
import json
rows=[]; ratios=[]; within=[]
for fid in IDS:
    b,c,m,th=load(fid)
    s,src=frame_scale(b,c)
    at=np.array([x.startswith('at') for x in c],bool); inn=interior(b) if len(b) else np.zeros(0,bool)
    g=gm(b) if len(b) else np.zeros(0)
    ap_med=float(np.median(g[~at&inn])) if (~at&inn).any() else np.nan
    if src=='AT_interior' and (at&inn).sum()>=2:
        sa=g[at&inn]; within.append(sa.std(ddof=0)/sa.mean())
    rows.append([fid,session(fid),len(b),int(at.sum()),int((at&inn).sum()),s,src,ap_med])
# fallback: AP interior median * global median(AT/AP) ratio from frames having both
r=np.array([x[5]/x[7] for x in rows if x[6]=='AT_interior' and not np.isnan(x[7])])
R=float(np.median(r))
for x in rows:
    if x[6]!='AT_interior':
        if not np.isnan(x[7]): x[5]=x[7]*R; x[6]='AP_fallback'
print('AT/AP ratio median',R,'n frames',len(r))
from collections import Counter; print(Counter(x[6] for x in rows))
with open('/tmp/S1/C_scale.tsv','w') as f:
    f.write('frame\tsession\tn_boxes\tn_at\tn_at_interior\ts\tsource\tap_interior_median\n')
    for x in rows: f.write('\t'.join(map(str,x))+'\n')
S=np.array([x[5] for x in rows])
ok=~np.isnan(S); print('nan s frames',(~ok).sum(), [x[0] for x in rows if np.isnan(x[5])])
h,e=np.histogram(S[ok],bins=np.arange(6,60,2))
print('hist s (2px):'); 
for a,n in zip(e[:-1],h): print(f'{int(a)}-{int(a)+2}\t{n}\t'+'#'*n)
print('CV within frame AT: pct 5/25/50/75/95',np.percentile(within,[5,25,50,75,95]).round(3),'n',len(within))
# size/s per class
per={k:[] for k in ['ap_plastic','ap_metal','at_plastic','at_metal']}
for x in rows:
    if np.isnan(x[5]): continue
    b,c,m,th=load(x[0]); inn=interior(b); g=gm(b)
    for k,gi,ii in zip(c,g,inn):
        if ii: per[k].append(gi/x[5])
for k,v in per.items(): print(k,len(v),np.percentile(v,[1,5,25,50,75,95,99]).round(2))
apall=per['ap_plastic']+per['ap_metal']; atall=per['at_plastic']+per['at_metal']
print('AP all',len(apall),np.percentile(apall,[1,5,25,50,75,95,99]).round(2))
print('AT all',len(atall),np.percentile(atall,[1,5,25,50,75,95,99]).round(2))
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
plt.hist(S[ok],bins=np.arange(6,60,2)); plt.xlabel('s px'); plt.savefig('/tmp/S1/C_hist_s.png')
# s by session
for ss in ['morning','noon','afternoon']:
    v=np.array([x[5] for x in rows if x[1]==ss and not np.isnan(x[5])]); print(ss,len(v),np.percentile(v,[0,25,50,75,100]).round(1))
