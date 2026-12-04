"""E2_err: recompute region errors of round-2 organiser outputs (PROBLEM.md matching) + margin cases. Writes /tmp/reviewE2/err/items.json"""
import numpy as np, json, os
from scipy import ndimage as ndi
B='/lab'; O=f'{B}/organiser_runs/round_2/outputs'; D=f'{B}/data'
items=[]; perwoman={}
for w in sorted(os.listdir(O)):
    bestTrue=[]; nans=0
    for im in ['CC_recent','MLO_recent']:
        px=json.load(open(f'{D}/{w}/{im}.json'))['pixel_size_mm']
        t=np.load(f'{D}/{w}/{im}_target.npz'); a=np.load(f'{O}/{w}/{im}.npz')
        tl,nt=ndi.label(t['region_mask']); lab=a['region_labels']; sc=np.asarray(a['region_scores']); thr=float(a['region_threshold'])
        # distance maps to each target component
        dts=[ndi.distance_transform_edt(tl!=j)*px for j in range(1,nt+1)]
        tcent=ndi.center_of_mass(np.ones_like(tl),tl,range(1,nt+1)) if nt else []
        ans=[]
        for k in range(1,len(sc)+1):
            if sc[k-1]<thr: continue
            m=lab==k
            if not m.any(): continue
            cy,cx=ndi.center_of_mass(m); iy,ix=int(round(cy)),int(round(cx))
            ds=[float(dt[iy,ix]) for dt in dts]
            j=int(np.argmin(ds)) if ds else -1
            ans.append(dict(k=k,cy=cy,cx=cx,score=float(sc[k-1]),near=j+1 if j>=0 else 0,dist=ds[j] if ds else None))
        nans+=len(ans)
        found={}
        for r in sorted(ans,key=lambda r:-r['score']):
            if r['dist'] is not None and r['dist']<=2.0 and r['near'] not in found: found[r['near']]=r; r['found']=r['near']
            else: r['found']=0
        for r in ans:
            if not r['found']:
                items.append(dict(type='FALSE',w=w,im=im,y=r['cy'],x=r['cx'],score=r['score'],k=r['k'],near_target=r['near'],dist_mm=r['dist'],second_in_found=bool(r['near'] in found and r['dist'] is not None and r['dist']<=2)))
        for j in range(1,nt+1):
            cy,cx=tcent[j-1]
            if j in found: bestTrue.append((found[j]['score'],im,j,found[j],(cy,cx)))
            else:
                # nearest answer (any score) centroid
                dd=[(np.hypot(r['cy']-cy,r['cx']-cx)*px,r['score']) for r in ans]
                items.append(dict(type='MISS',w=w,im=im,y=cy,x=cx,score=None,target=j,area_mm2=float((tl==j).sum()*px*px),nearest_answer_mm=min(dd)[0] if dd else None))
    perwoman[w]=dict(n_ans=nans,best_true=max([b[0] for b in bestTrue]) if bestTrue else None)
    if bestTrue and max(b[0] for b in bestTrue)<0.5:
        for s,im,j,r,(ty,tx) in bestTrue:
            items.append(dict(type='MARGIN',w=w,im=im,y=r['cy'],x=r['cx'],score=s,k=r['k'],target=j,dist_mm=r['dist'],target_yx=[ty,tx]))
for w,v in perwoman.items():
    t=any(np.load(f'{D}/{w}/{im}_target.npz')['region_mask'].any() for im in ['CC_recent','MLO_recent'])
    if not t and v['n_ans']>0: print('false woman',w,v)
json.dump(items,open('/tmp/reviewE2/err/items.json','w'),indent=1,default=float)
for it in items:
    print(it['type'],it['w'],it['im'],f"({it['y']:.0f},{it['x']:.0f})",'score',None if it['score'] is None else round(it['score'],2),{k:(round(v,2) if isinstance(v,float) else v) for k,v in it.items() if k in('near_target','dist_mm','second_in_found','area_mm2','nearest_answer_mm','target')})
from collections import Counter; print(Counter(i['type'] for i in items))
