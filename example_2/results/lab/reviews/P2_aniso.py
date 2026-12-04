"""Global anisotropy of the background texture per frame: coherence of the frame-averaged structure tensor
c = sqrt((<J11>-<J22>)^2 + 4<J12>^2) / (<J11>+<J22>)  (0 = isotropic, 1 = one direction), thermal scalar and visible luminance."""
import numpy as np, importlib.util, sys
from scipy.ndimage import gaussian_filter as G
spec=importlib.util.spec_from_file_location('m','operators/final/model.py'); m=importlib.util.module_from_spec(spec); sys.modules['m']=m; spec.loader.exec_module(m)
def coh(a,s):
    gy=G(a,s,order=(1,0)); gx=G(a,s,order=(0,1)); a11=(gy*gy).mean(); a22=(gx*gx).mean(); a12=(gy*gx).mean()
    return np.hypot(a11-a22,2*a12)/(a11+a22), 0.5*np.degrees(np.arctan2(2*a12,a11-a22))
R=[]
for i in range(1,218):
    f=f'f{i:04d}'; lw=np.load(f'data/{f}/lwir.npy'); rgb=np.load(f'data/{f}/rgb.npy').astype(float)
    t=np.asarray(m.thermal_scalar(lw),float); ct,at=coh(t,2.0); cv,av=coh(rgb.mean(2),1.0)
    R.append((i,ct,at,cv,av))
R=np.array(R); np.save('/tmp/p2/aniso.npy',R)
for s,(a,b) in zip(('morning','noon','afternoon'),((1,75),(76,158),(159,217))):
    q=R[(R[:,0]>=a)&(R[:,0]<=b)]
    print(s,'thermal coherence quantiles 10/50/90:',np.percentile(q[:,1],[10,50,90]).round(2),' share >0.2:',(q[:,1]>0.2).mean().round(2),'| visible:',np.percentile(q[:,3],[10,50,90]).round(2),' share >0.2:',(q[:,3]>0.2).mean().round(2))
print('most anisotropic thermal frames:',[(f'f{int(r[0]):04d}',round(r[1],2),int(r[2])) for r in R[np.argsort(-R[:,1])[:8]]])
