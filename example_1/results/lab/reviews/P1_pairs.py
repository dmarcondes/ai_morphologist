# Reviewer P: for each answer region of the organiser's run (recent images), is it answered alone (final = single - 0.60)
# or as a pair of views? single-view scores from /tmp/rp/dump (P1_groups_dump.py). Output: /tmp/rp/pairs.txt
import numpy as np, pickle, os
from scipy import ndimage as ndi
D='data'; O='organiser_runs/round_1/outputs'; out=[]
tot={('T','single'):0,('T','pair'):0,('F','single'):0,('F','pair'):0}
for w in sorted(os.listdir(O)):
    for v in ('CC','MLO'):
        im=f'{v}_recent'; o=np.load(f'{O}/{w}/{im}.npz'); t=np.load(f'{D}/{w}/{im}_target.npz')
        ps=pickle.load(open(f'/tmp/rp/dump/{w}_{v}_recent.pkl','rb')); px=ps['px']
        L=o['region_labels']; sc=o['region_scores']; thr=float(o['region_threshold'])
        rm=t['region_mask']; dist=ndi.distance_transform_edt(~rm)*px if rm.any() else None
        for k in range(1,int(L.max())+1):
            if sc[k-1]<thr: continue
            cy,cx=ndi.center_of_mass(L==k); 
            tf='T' if (dist is not None and dist[int(cy),int(cx)]<=2) else 'F'
            best=None
            for r in ps['regions']:
                d=np.hypot(r['cy']-cy,r['cx']-cx)*px
                if d<=15 and (best is None or d<best[0]): best=(d,r['score'],r['k'],r['r'],r['s'])
            single=best[1] if best else np.nan
            kind='single' if best and abs(single-sc[k-1]-0.602)<0.03 else 'pair'
            tot[(tf,kind)]+=1
            out.append(f'{w} {v} {tf} ({int(cy)},{int(cx)}) final {sc[k-1]:.2f} single {single:.2f} {kind} k,r,s {best[2:] if best else None}')
out.append(str(tot)); open('/tmp/rp/pairs.txt','w').write('\n'.join(out)+'\n'); print('\n'.join(out))
