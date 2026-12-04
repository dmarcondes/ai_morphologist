"""Reviewer S round 2: how many missed boxes are pale compact bodies (input /tmp/S2/E/errors.tsv or reviews/S2_errors.tsv).
dL = mean CIELAB L of the disc 0.6*hs minus mean L of the annulus 1.5..2.5 hs; 'local extreme' = the body's 90th
percentile of L exceeds 99% of the pixels of the 61x61 window around it."""
import csv, numpy as np, os
from skimage.color import rgb2lab
D='/lab'
src='/tmp/S2/E/errors.tsv' if os.path.exists('/tmp/S2/E/errors.tsv') else D+'/reviews/S2_errors.tsv'
E=[r for r in csv.DictReader(open(src),delimiter='\t') if r['kind'].startswith('miss')]
yy,xx=np.mgrid[0:512,0:640]; cache={}; out=[]
for r in E:
    f=r['frame']
    if f not in cache: cache[f]=rgb2lab(np.load(f'{D}/data/{f}/rgb.npy'))[...,0]
    L=cache[f]; y=float(r['y']); x=float(r['x']); hs=float(r['half_size'])
    rho=np.hypot(yy-y,xx-x); d=rho<=max(0.6*hs,1.5); a=(rho>=1.5*hs)&(rho<=2.5*hs+1)
    w=L[max(int(y)-30,0):int(y)+31,max(int(x)-30,0):int(x)+31]
    out.append((r['kind'],r['session'],r['site_label'],hs,L[d].mean()-L[a].mean(),(w<np.percentile(L[d],90)).mean()))
for kind in ('miss_ap','miss_at'):
    K=[o for o in out if o[0]==kind]; print(kind,len(K))
    for s in ('morning','noon','afternoon'):
        S=[o for o in K if o[1]==s]
        print(' ',s,len(S),'pale (dL>=5):',sum(o[4]>=5 for o in S),'| pale and local extreme:',sum(o[4]>=5 and o[5]>=0.99 for o in S),'| dark (dL<=-5):',sum(o[4]<=-5 for o in S))
