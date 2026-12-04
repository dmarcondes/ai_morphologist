"""Can the frame's scale be read from the operator's own confident objects, without targets?
Lab table work/tables/cands_final3.pkl: ob rows [y, x, L, radius]. Estimate: s_hat = 2 * (75th percentile of the radius of objects with L >= 2) + 4
(a box is ~4 px wider than the mine). Compare with the median AT box size of the frame."""
import pickle, numpy as np, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from P1_panel import L
d=pickle.load(open(f'{L}/work/tables/cands_final3.pkl','rb'))
rows=[]
for i,x in d.items():
    t=np.load(f'{L}/data/{i}/frame_target.npz',allow_pickle=True); b=t['boxes']; at=np.array([str(c).startswith('at') for c in t['classes']])
    if not at.any(): continue
    s=np.median(np.sqrt((b[at,2]-b[at,0]+1)*(b[at,3]-b[at,1]+1)))
    ob=x['ob']; r=ob[ob[:,2]>=2,3]
    rows.append((i,s,len(r),2*np.percentile(r,75)+4 if len(r)>=2 else np.nan, 2*np.max(r)+4 if len(r) else np.nan))
R=np.array([r[1:] for r in rows],float); ok=~np.isnan(R[:,2])
ratio=R[ok,2]/R[ok,0]
print('frames with AT boxes',len(R),' with >=2 confident objects',ok.sum())
print('s_hat / median AT box size: median %.2f, IQR %.2f-%.2f, 5-95%% %.2f-%.2f; within a factor 1.25: %.2f; within 1.5: %.2f'%(np.median(ratio),*np.percentile(ratio,[25,75,5,95]),(np.abs(np.log(ratio))<np.log(1.25)).mean(),(np.abs(np.log(ratio))<np.log(1.5)).mean()))
print('corr of logs %.3f'%np.corrcoef(np.log(R[ok,2]),np.log(R[ok,0]))[0,1])
for lo,hi in [(0,12),(12,16),(16,22),(22,30),(30,80)]:
    m=ok&(R[:,0]>=lo)&(R[:,0]<hi); q=R[m,2]/R[m,0]
    print('  AT size %2d-%2d px: n=%3d  ratio median %.2f  5-95%% %.2f-%.2f'%(lo,hi,m.sum(),np.median(q),*np.percentile(q,[5,95])))
