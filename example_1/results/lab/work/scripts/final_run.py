# final_run.py w : run the final operator on one woman as the organiser does (id "unit", one thread) -> work/final_out/<w>.pkl
# with, per image: regions [(cy, cx, score)] read back from region_labels (centroid of each label) and region_scores,
# mc rows, thresholds; and the time and peak memory of the run.
import sys, json, time, pickle, resource, importlib.util, numpy as np
from scipy import ndimage as ndi
spec=importlib.util.spec_from_file_location('final_operator','operators/final/operator.py'); op=importlib.util.module_from_spec(spec); spec.loader.exec_module(op)
w=sys.argv[1]; IM=['CC_recent','MLO_recent','CC_prior','MLO_prior']
unit=dict(id='unit',images={im:np.load(f'data/{w}/{im}.npy') for im in IM},meta={im:json.load(open(f'data/{w}/{im}.json')) for im in IM})
t0=time.time(); out=op.run(unit); dt=time.time()-t0
res={}
for im in IM:
    o=out[im]; lab=o['region_labels']; n=int(lab.max())
    cen=ndi.center_of_mass(lab>0,lab,range(1,n+1)) if n else []
    res[im]=dict(regs=[(c[0],c[1],float(o['region_scores'][k])) for k,c in enumerate(cen)],mc=o['mc'],mc_threshold=o['mc_threshold'],region_threshold=o['region_threshold'])
res['groups']=dict(op.INFO)   # significant groups before the stability rule: (cy, cx, final, k, mu, s, r, members answered, their mu, members answered with S < ln 12)
res['time']=dt; res['maxrss_gb']=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6
pickle.dump(res,open(f'work/final_out/{w}.pkl','wb'))
print(w,'time %.0f s'%dt,'peak %.2f GB'%res['maxrss_gb'],'regions',{im:len(res[im]['regs']) for im in IM},flush=True)
