"""E1: rank of each target among its frame's local maxima of a simple two-sided blob response
(|DoG| of luminance at sigma ~ box half-size/2, scale-normalised). A diagnostic of 'does anything in the image
set the target apart', not an operator. Prints per-group summaries; per-target rows to /tmp/revE_me/blobrank.csv."""
import numpy as np, json, csv, sys
from scipy import ndimage as ndi
L='/lab/'
missed={}
for r in csv.DictReader(open('/tmp/revE_crops/errors.csv')):
    if r['err_id'].startswith('M'): missed[(r['frame'],int(r['box_y0']),int(r['box_x0']),int(r['box_y1']),int(r['box_x1']))]=1
rows=[]
for i in range(1,218):
    f='f%04d'%i; rgb=np.load(L+f'data/{f}/rgb.npy').astype(np.float32); t=np.load(L+f'data/{f}/frame_target.npz')
    tod=json.load(open(L+f'data/{f}/frame.json'))['time_of_day']; Y=rgb.mean(2)
    B=t['boxes']; C=[str(c) for c in t['classes']]
    for s in (1.0,1.5,2.0,3.0,4.0):
        D=np.abs(ndi.gaussian_filter(Y,s)-ndi.gaussian_filter(Y,1.6*s))
        pk=(D==ndi.maximum_filter(D,int(4*s)|1))&(D>0); vals=np.sort(D[pk])[::-1]
        for b,c in zip(B,C):
            y0,x0,y1,x1=map(int,b); hs=((y1-y0+1)+(x1-x0+1))/4
            if not (s/2<=hs/2.5<s*1.25 or (s==1.0 and hs/2.5<1.25) or (s==4.0 and hs/2.5>=4)): continue
            v=D[max(y0-2,0):y1+3,max(x0-2,0):x1+3].max(); rank=int((vals>v).sum())+1
            key=(f,str(list(map(int,b))))
            rows.append(dict(frame=f,tod=tod,cls=c,hs=hs,sigma=s,rank=rank,npk=len(vals),missed=int((f,y0,x0,y1,x1) in missed)))
w=csv.DictWriter(open('/tmp/revE_me/blobrank.csv','w'),fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
import collections
g=collections.defaultdict(list)
for r in rows: g[(r['tod'],r['cls'][:2],r['missed'])].append(r['rank'])
for k in sorted(g): a=np.array(g[k]); print(k,len(a),'median rank %d, rank<=10: %.2f, rank<=25: %.2f'%(np.median(a),(a<=10).mean(),(a<=25).mean()))
hi=[r for r in rows if r['frame']>='f0191' and r['frame']<='f0197']
print('f0191-f0197:',[(r['frame'],r['rank'],r['missed']) for r in hi])
