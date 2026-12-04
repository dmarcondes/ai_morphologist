"""Reviewer S round 2: per-mine sign of the thermal contrast at noon, plastic AT mines, with and without the
frame-common shift (input /tmp/S2/C/boxes.tsv from reviews/S2_C_compute.py, copy in reviews/S2_C_boxes.tsv; site = layout id, 2xx = noon:xx)."""
import csv, numpy as np, collections
R=[r for r in csv.DictReader(open('/tmp/S2/C/boxes.tsv'),delimiter='\t') if r['session']=='noon' and r['class']=='at_plastic']
d=collections.defaultdict(list)
for r in R: d[r['site']].append((float(r['z1']),float(r['z1_unshifted']),float(r['Lbody'])))
for s in sorted(d):
    a=np.array(d[s])
    if len(a)<15 or s=='-1': continue
    for nm,z in (('shifted',a[:,0]),('unshifted',a[:,1])):
        sh=abs(z)>=2.5
        print(s,nm,'n %d median z1 %.1f showing %d warm among showing %s'%(len(z),np.median(z),sh.sum(),'%.2f'%(z[sh]>0).mean() if sh.any() else '-'),'body L %.0f'%np.median(a[:,2]))
