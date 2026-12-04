"""E2: compare organiser round-2 outputs with the lab's out_FINAL: mc rows, thresholds, region scores and centroids."""
import pickle, numpy as np, os
from scipy import ndimage as ndi
O='organiser_runs/round_2/outputs'; L='work/r2/out_FINAL'
nd=0; tot=0; maxc=0
for w in sorted(os.listdir(O)):
    d=pickle.load(open(f'{L}/{w}.pkl','rb'))
    for im in ['CC_recent','MLO_recent','CC_prior','MLO_prior']:
        a=np.load(f'{O}/{w}/{im}.npz'); b=d[im]; tot+=1; bad=[]
        if not np.array_equal(np.asarray(a['mc']),np.asarray(b['mc'])): bad.append('mc')
        if float(a['mc_threshold'])!=float(b['mc_threshold']) or float(a['region_threshold'])!=float(b['region_threshold']): bad.append('thr')
        rs=np.asarray(a['region_scores']); br=np.array([r[2] for r in b['regs']]) if len(b['regs']) else np.zeros(0)
        if not np.array_equal(rs,br): bad.append('scores')
        lab=a['region_labels']
        if len(rs):
            c=ndi.center_of_mass(np.ones_like(lab),lab,range(1,len(rs)+1))
            for (cy,cx),r in zip(c,b['regs']):
                maxc=max(maxc,np.hypot(cy-r[0],cx-r[1]))
        if bad: nd+=1; print(w,im,bad)
print('images',tot,'differ',nd,'max centroid diff px',round(maxc,2))
