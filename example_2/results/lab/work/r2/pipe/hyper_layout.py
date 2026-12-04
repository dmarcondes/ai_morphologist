"""Dimensionless parameters of the spacing law, from the dev frames (boxes and the sensor answers of a run):
for every frame where the law applies (>= 4 anchors, regular), rho = distance from a box centre to the nearest anchor
that is not in that box, over d0. (m, sigma) = median and robust spread of ln rho; eta = share of boxes farther than
3 sigma from m. Also the two rows asked by referee P: 'an answer deleted' and 'a missed target', and the table by
session. python3 hyper_layout.py RUN -> work/r2/tables/hyper_layout_RUN.txt"""
import sys, pickle, numpy as np
sys.path.insert(0,'work/r2/pipe'); import layout
run=sys.argv[1]; D=pickle.load(open('work/r2/runs/%s/fit.pkl'%run,'rb')); res=D['res']; lab=D['lab']
def session(f): n=int(f[1:]); return 'morning' if n<=75 else ('noon' if n<=158 else 'afternoon')
rows=[]; used=0; irregular=0; few=0
for f in sorted(res):
    r=res[f]; A=np.nonzero(r['L']>=0)[0]
    if len(A)<layout.LP['min_anchors']: few+=1; continue
    u=layout.unit(np.column_stack([r['y'][A],r['x'][A]]))
    if u is None: irregular+=1; continue
    used+=1; d0=u[0]; B=np.load('data/%s/frame_target.npz'%f,allow_pickle=True)['boxes'].astype(float)
    ay=r['y'][A]; ax=r['x'][A]
    for b in B:
        cy=(b[0]+b[2])/2; cx=(b[1]+b[3])/2; inbox=(ay>=b[0]-2)&(ay<=b[2]+2)&(ax>=b[1]-2)&(ax<=b[3]+2)
        d=np.hypot(ay-cy,ax-cx); d[inbox]=np.inf
        rows.append((session(f),bool(inbox.any()),d.min()/d0))
R=np.array([(r[1],r[2]) for r in rows],float); S=np.array([r[0] for r in rows]); lr=np.log(R[:,1])
m=float(np.median(lr)); sg=float(1.4826*np.median(np.abs(lr-m))); eta=float((np.abs(lr-m)>3*sg).mean())
out=['frames: law applies in %d; fewer than 4 anchors in %d; irregular spacing in %d'%(used,few,irregular),
     'boxes: n=%d  m=%.3f  sigma=%.3f  eta=%.3f'%(len(lr),m,sg,eta)]
q=lambda v: np.round(np.percentile(v,[5,25,50,75,95]),2).tolist()
out.append('rho quantiles 5/25/50/75/95: all boxes %s | answered boxes (the answer deleted) %s | missed boxes %s'%(q(R[:,1]),q(R[R[:,0]==1,1]),q(R[R[:,0]==0,1])))
mi=R[:,0]==0; mm=float(np.median(lr[mi])); sm=float(1.4826*np.median(np.abs(lr[mi]-mm))); em_=float((np.abs(lr[mi]-mm)>3*sm).mean())
out.append('missed boxes (a mine the sensors did not answer): n=%d  m=%.3f  sigma=%.3f  eta=%.3f'%(mi.sum(),mm,sm,em_))
an=R[:,0]==1; ma=float(np.median(lr[an])); sa=float(1.4826*np.median(np.abs(lr[an]-ma))); ea=float((np.abs(lr[an]-ma)>3*sa).mean())
out.append('answered boxes (an answer, the others as anchors): n=%d  m=%.3f  sigma=%.3f  eta=%.3f'%(an.sum(),ma,sa,ea))
pickle.dump(dict(miss=dict(m=mm,sigma=sm,eta=em_),ans=dict(m=ma,sigma=sa,eta=ea)),open('work/r2/cache/layout_%s.pkl'%run,'wb'))
for s in ['morning','noon','afternoon']: out.append('  %s: n=%d  median ln rho %.3f  sigma %.3f ; missed: n=%d rho quantiles %s'%(s,(S==s).sum(),np.median(lr[S==s]),1.4826*np.median(np.abs(lr[S==s]-np.median(lr[S==s]))),((S==s)&(R[:,0]==0)).sum(),q(R[(S==s)&(R[:,0]==0),1]) if ((S==s)&(R[:,0]==0)).sum()>3 else '-'))
open('work/r2/tables/hyper_layout_%s.txt'%run,'w').write('\n'.join(out)+'\n'); print('\n'.join(out))
