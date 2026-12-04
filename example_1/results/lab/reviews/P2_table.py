"""Table of target regions and operator regions per recent image (round 2 organiser outputs)."""
import numpy as np, json, sys
from scipy import ndimage as ndi
D='data'; O='organiser_runs/round_2/outputs'
rows=[]
for i in range(1,39):
    w=f'w{i:02d}'
    for im in ['CC_recent','MLO_recent','CC_prior','MLO_prior']:
        t=np.load(f'{D}/{w}/{im}_target.npz'); o=np.load(f'{O}/{w}/{im}.npz')
        px=json.load(open(f'{D}/{w}/{im}.json'))['pixel_size_mm']
        rm=t['region_mask']; lab,n=ndi.label(rm)
        mc=t['mc']; omc=o['mc']; thr=float(o['mc_threshold'])
        rl=o['region_labels']; rs=o['region_scores']; rthr=float(o['region_threshold'])
        nmc_hi=int((omc[:,2]>=thr).sum()) if len(omc) else 0
        print(f'== {w} {im} px={px} paintN={len(mc)} opMC={nmc_hi}/{len(omc)} targets={n} opRegions={len(rs)} rthr={rthr:.3g} scores={np.round(rs,2).tolist()}')
        tinfo=[]
        for k in range(1,n+1):
            ys,xs=np.nonzero(lab==k); cy,cx=ys.mean(),xs.mean()
            inside=[(int(y),int(x),int(a)) for y,x,a in mc if lab[int(y),int(x)]==k]
            op_in=int(sum(1 for y,x,s in omc if s>=thr and lab[int(round(y)),int(round(x))]==k)) if len(omc) else 0
            print(f'   T{k}: c=({cy:.0f},{cx:.0f}) area={len(ys)*px*px:.0f}mm2 bbox=({ys.min()},{xs.min()})-({ys.max()},{xs.max()}) paint_in={len(inside)} paint_area={sum(a for _,_,a in inside)} opMC_in={op_in}')
        dist=ndi.distance_transform_edt(~rm)*px if n else None
        for k in range(1,len(rs)+1):
            ys,xs=np.nonzero(rl==k)
            if len(ys)==0: continue
            cy,cx=ys.mean(),xs.mean()
            d=dist[int(round(cy)),int(round(cx))] if n else np.inf
            nm=int(sum(1 for y,x,s in omc if s>=thr and rl[int(round(y)),int(round(x))]==k))
            pin=int(sum(1 for y,x,a in mc if rl[int(y),int(x)]==k))
            print(f'   R{k}: c=({cy:.0f},{cx:.0f}) area={len(ys)*px*px:.0f}mm2 score={rs[k-1]:.3f} {"ANS" if rs[k-1]>=rthr else "sub"} dist_to_target={d:.1f}mm opMC_in={nm} paint_in={pin}')
