"""Each woman's prior pair as her own null.  The prior images were read as normal or benign (PROBLEM.md), so whatever
the operator scores on them is, by the design of the study, not a suspicious region.  For each woman: the scores of the
operator's regions on the prior images (organiser's outputs, no time factor there) and on the recent images, each
recent region marked T (finds a target) or F (false).  -> /tmp/rp/ownprior.txt"""
import numpy as np, glob, os
from scipy import ndimage as ndi
R='organiser_runs/round_1/outputs'; out=[]
for w in sorted(os.listdir(R)):
    pri=[]; rec=[]
    for im in ('CC_prior','MLO_prior','CC_recent','MLO_recent'):
        z=np.load(f'{R}/{w}/{im}.npz'); sc=np.asarray(z['region_scores'],float); thr=float(z['region_threshold'])
        if 'prior' in im: pri+=[(im[:3].strip('_'),round(float(s),2)) for s in sc if s>=thr]; continue
        t=np.load(glob.glob(f'data/{w}/{im}_target.npz')[0]); rm=t['region_mask']
        px=float(np.load(glob.glob(f'data/{w}/{im}.npz')[0])['pixel_size_mm']) if glob.glob(f'data/{w}/{im}.npz') else 0.07
        dist=ndi.distance_transform_edt(~rm)*px if rm.any() else None
        lab=z['region_labels']
        for k,s in enumerate(sc,1):
            if s<thr: continue
            cy,cx=ndi.center_of_mass(lab==k)
            hit=dist is not None and dist[int(round(cy)),int(round(cx))]<=2.0
            rec.append((im[:3].strip('_'),round(float(s),2),'T' if hit else 'F'))
    mp=max([s for _,s in pri],default=None)
    out.append(f"{w} prior max={mp if mp is not None else '-':>5} prior={pri} | recent={rec}")
open('/tmp/rp/ownprior.txt','w').write('\n'.join(out)+'\n'); print('\n'.join(out))
