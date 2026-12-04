"""ROI list for the temporal sheets: every target region (centre = centroid of the paint >=0.2 mm inside it, else region
centroid) and every operator answer region on recent images (true or false)."""
import numpy as np, json, os, csv
from scipy import ndimage as ndi
D='data'; O='organiser_runs/round_1/outputs'
rows=[]
for w in sorted(os.listdir(D)):
    for im in ['CC_recent','MLO_recent']:
        m=json.load(open(f'{D}/{w}/{im}.json')); ps=m['pixel_size_mm']
        t=np.load(f'{D}/{w}/{im}_target.npz'); rm=t['region_mask']; mc=t['mc']
        lab,n=ndi.label(rm); tc=[]
        for k in range(1,n+1):
            ys,xs=np.nonzero(lab==k); cy,cx=ys.mean(),xs.mean()
            if len(mc):
                s=[(y,x,a) for y,x,a in mc if lab[int(round(y)),int(round(x))]==k and 2*np.sqrt(a/np.pi)*ps>=0.2]
                if s:
                    s=np.array(s); cy,cx=np.average(s[:,0],weights=s[:,2]),np.average(s[:,1],weights=s[:,2])
            tc.append((cy,cx)); rows.append([f'{w}_{im[:-7]}_T{k}',w,im[:-7],'target',int(round(cy)),int(round(cx)),''])
        o=np.load(f'{O}/{w}/{im}.npz'); rl=o['region_labels']; rs=o['region_scores']; thr=float(o['region_threshold'])
        for k in range(1,len(rs)+1):
            if rs[k-1]<thr: continue
            ys,xs=np.nonzero(rl==k)
            if not len(ys): continue
            cy,cx=ys.mean(),xs.mean()
            hit=bool(rm[int(cy),int(cx)]) or (rm.any() and ndi.distance_transform_edt(~rm)[int(cy),int(cx)]*ps<=2)
            if hit: continue   # true answers are covered by the target ROI
            rows.append([f'{w}_{im[:-7]}_F{k}',w,im[:-7],'false',int(round(cy)),int(round(cx)),round(float(rs[k-1]),2)])
csv.writer(open('/tmp/rp/rois.csv','w')).writerows([['id','woman','view','kind','cy','cx','score']]+rows)
print(len(rows)); print(open('/tmp/rp/rois.csv').read())
