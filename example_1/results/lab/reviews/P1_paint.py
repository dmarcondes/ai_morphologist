"""Paint facts the review rests on: stroke sizes in/out of targets, tiny strokes vs circle outline, painted groups."""
import numpy as np, json, os
from scipy import ndimage as ndi
from scipy.cluster.hierarchy import fcluster, linkage
D='data'
S=[]  # woman, im, y, x, diam_mm, inreg, dist_to_region_edge_mm
for w in sorted(os.listdir(D)):
    for im in ['CC_recent','MLO_recent','CC_prior','MLO_prior']:
        m=json.load(open(f'{D}/{w}/{im}.json')); ps=m['pixel_size_mm']
        t=np.load(f'{D}/{w}/{im}_target.npz'); rm=t['region_mask']; pm=t['mc_mask']
        lab,n=ndi.label(pm,structure=np.ones((3,3)))
        if n==0: continue
        com=ndi.center_of_mass(pm,lab,range(1,n+1)); ar=ndi.sum(pm,lab,range(1,n+1))
        if rm.any():
            ry,rx=np.nonzero(ndi.binary_dilation(rm)^rm)   # outline pixels
        for (y,x),a in zip(com,ar):
            yi,xi=int(round(y)),int(round(x))
            inr=bool(rm[yi,xi]) if rm.any() else False
            de=(np.hypot(ry-y,rx-x).min()*ps*(1 if inr else -1)) if rm.any() else np.nan
            S.append((w,im,y,x,2*np.sqrt(a/np.pi)*ps,inr,de,ps))
import pickle; pickle.dump(S,open('/tmp/rp/strokes.pkl','wb'))
A=np.array([(s[4],s[5],s[6]) for s in S]); rec=np.array(['recent' in s[1] for s in S])
d=A[:,0]; inr=A[:,1]>0
print('strokes',len(S),'recent',rec.sum(),'in region',inr.sum())
for name,sel in [('recent in target',rec&inr),('recent outside',rec&~inr),('prior',~rec)]:
    q=np.percentile(d[sel],[10,25,50,75,90])
    print(name,'n',sel.sum(),'diam pct10/25/50/75/90',np.round(q,2),'frac<0.2',round((d[sel]<0.2).mean(),2),'frac>=1mm',round((d[sel]>=1).mean(),2))
# tiny strokes on images with a region: distance to region outline
tiny=(d<0.2)&rec&~np.isnan(A[:,2])
big=(d>=0.3)&rec&~np.isnan(A[:,2])
for name,sel in [('tiny(<0.2)',tiny),('>=0.3',big)]:
    de=np.abs(A[sel,2]); print(name,'on recent images with region: n',sel.sum(),'|dist to outline| <=0.3mm',(de<=0.3).sum(),'<=1mm',(de<=1).sum(),'median',round(np.median(de),2))
# painted groups: single-link 5 mm on strokes >=0.2mm
print('\npainted groups (strokes>=0.2 mm, single link 5 mm, >=3 strokes)')
rows=[]
for w in sorted(os.listdir(D)):
    for im in ['CC_recent','MLO_recent','CC_prior','MLO_prior']:
        ss=[s for s in S if s[0]==w and s[1]==im and s[4]>=0.2]
        if len(ss)<3: continue
        P=np.array([(s[2],s[3]) for s in ss])*ss[0][7]
        cl=fcluster(linkage(P,'single'),5,'distance')
        for c in np.unique(cl):
            k=cl==c
            if k.sum()<3: continue
            dd=np.array([s[4] for s in ss])[k]; ir=np.array([s[5] for s in ss])[k]
            cy,cx=(P[k].mean(0)/ss[0][7]).round().astype(int)
            ext=np.ptp(P[k],0).max()
            rows.append((w,im,cy,cx,int(k.sum()),round(float(np.median(dd)),2),round(float(dd.max()),2),round(float(ext),1),int(ir.sum())))
            print(*rows[-1])
json.dump(rows,open('/tmp/rp/paint_groups.json','w'))
