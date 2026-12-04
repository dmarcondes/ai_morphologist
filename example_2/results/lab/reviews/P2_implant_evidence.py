"""[amplitude c set by env CC, default 8] What evidence does a synthetic thermal disc (c=+8 clutter sd, AT size, nothing in the visible image) get inside the lab's model?
For 12 frames: at each implant, the candidate with the largest thermal evidence within R+2 px: v_V, v_Th, candidate log-odds, and
the fitted q_V, a_Th, q_Th of the frame. Then the same candidates re-priced with the visible factor of a silent mine set to
1 - q_V = 0.5 instead of the fitted value (everything else unchanged) -- a what-if on the price of visible silence only."""
import sys, numpy as np, importlib.util
from scipy.ndimage import gaussian_filter, median_filter
sys.path.insert(0,'reviews'); import P2_thermal_common as C
ts=C.ts(); m=C.model()
import os; CC=float(os.environ.get("CC","8"))
rows=[]
for fid in sys.argv[1:]:
    rgb,lw,boxes,cls,meta=C.load(fid)
    g=ts.thermal('therm_arclen',lw,fid)[0][...,0].astype(float); hp=g-median_filter(g,31,mode='reflect'); s=1.4826*np.median(np.abs(hp-np.median(hp)))
    at=[i for i,c in enumerate(cls) if c.startswith('at')]
    sz=np.median([np.sqrt((boxes[i][2]-boxes[i][0]+1)*(boxes[i][3]-boxes[i][1]+1)) for i in at]); R=(sz-4)/2
    rng=np.random.default_rng(7); pos=[]; k=0
    while len(pos)<6 and k<20000:
        k+=1; y,x=rng.uniform(3*R,512-3*R),rng.uniform(3*R,640-3*R)
        if all(np.hypot(y-(b[0]+b[2])/2,x-(b[1]+b[3])/2)>4*R for b in boxes) and all(np.hypot(y-p[0],x-p[1])>4*R for p in pos): pos.append((y,x))
    yy,xx=np.mgrid[:512,:640]; d=np.zeros_like(g)
    for y,x in pos: d[np.hypot(yy-y,xx-x)<=R]=1
    im=np.clip(g+CC*s*gaussian_filter(d,2),0,255).round().astype(np.uint8); lw2=np.repeat(im[...,None],3,2)
    out,D=m.detect(rgb,lw2,return_all=True); T=D['T']; U=D['U']; Lc=D['Lc']; par=D['par']; band=T[:,4].astype(int)
    qv=par['q'][0,0]
    for y,x in pos:
        near=np.nonzero(np.hypot(T[:,0]-y,T[:,1]-x)<=R+2)[0]
        if len(near)==0: rows.append((fid,np.nan,np.nan,np.nan,qv,par['a'][1],np.nan,np.nan)); continue
        j=near[np.argmax(U[near,1])]; jb=near[np.argmax(Lc[near])]
        # final object score at the implant
        fo=out[np.hypot(out[:,0]-y,out[:,1]-x)<=R+2]; Lf=fo[:,2].max() if len(fo) else np.nan
        # what-if: visible-silent price ln(0.5) instead of ln(1-q_V), for candidates with U_V == 0
        Lw=Lc[near]+np.where(U[near,0]==0, np.log(0.5)-np.log(1-qv), 0.0)
        rows.append((fid,U[j,0],U[j,1],Lc[near].max(),qv,par['a'][1],Lf,Lw.max()))
    print(fid,'done',flush=True)
A=np.array([r[1:] for r in rows],float); np.save('/tmp/p2/implant_evidence.npy',A)
ok=~np.isnan(A[:,0])
print('implants',len(A),'with a candidate',ok.sum())
print('v_V at the best-thermal candidate: share ==0:',(A[ok,0]==0).mean().round(2),' median',np.median(A[ok,0]).round(1))
print('v_Th quantiles 10/25/50/75/90:',np.percentile(A[ok,1],[10,25,50,75,90]).round(1))
print('best candidate log-odds quantiles:',np.percentile(A[ok,2],[10,25,50,75,90]).round(1),' share >=0:',(A[ok,2]>=0).mean().round(2))
print('final object score >=0 (answered):',np.nanmean(A[:,5]>=0).round(2))
print('q_V of frames: median',np.median(A[:,3]).round(4),' ln(1-q_V) median',np.median(np.log(1-A[:,3])).round(1))
print('what-if candidate log-odds with silent-visible price ln 0.5: share >=0:',(A[ok,6]>=0).mean().round(2),' quantiles',np.percentile(A[ok,6],[10,25,50,75,90]).round(1))
