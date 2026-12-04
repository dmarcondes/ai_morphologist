"""Reviewer M: probe of the two statistics at one target. usage: python3 reviews/m_probe.py f0018 435 445 [halfwin]
prints, per radius: max over a window around the point of l(A) [=V], l(K), l(A_tau), Th and of line-vote thermal ring; and the frame's 25th strongest peak value per band."""
import sys, importlib.util, numpy as np
spec=importlib.util.spec_from_file_location('fm','operators/final/model.py'); m=importlib.util.module_from_spec(spec); sys.modules['fm']=m; spec.loader.exec_module(m)
f=sys.argv[1]; y0=int(sys.argv[2]); x0=int(sys.argv[3]); hw=int(sys.argv[4]) if len(sys.argv)>4 else 4
P=m.PARAMS; rgb=np.load('data/%s/rgb.npy'%f); lw=np.load('data/%s/lwir.npy'%f)
radii=P['radii']; H,W=rgb.shape[:2]; cv=m.Conv((H,W),int(2.5*radii.max())+4); T=m.thermal_scalar(lw); q0,q1=P['q_tail']
V,Th=m.statistics(rgb,lw,P)
FT=cv.fft(T); a0,a1=P['annulus']
def Ks(r): return cv.corr(FT,('d',r),lambda y,x,rr: rr<=r,True)-cv.corr(FT,('a',r),lambda y,x,rr:(rr>a0*r)&(rr<=a1*r),True)
t1,t2=m.orientation_field([T],P['sigma_t'],P['w_cap']); FA=(cv.fft(t1),cv.fft(t2)); l1,l2=m.line_field([T],P['sigma_t'],P['w_cap']); FL=(cv.fft(t1+l1),cv.fft(t2+l2))
sl=(slice(max(y0-hw,0),y0+hw+1),slice(max(x0-hw,0),x0+hw+1))
print('radius   V    l(K)  signedK(z)  l(A_tau)  Th   l(A_tau with line votes)')
for i,r in enumerate(radii):
    K=Ks(r); lK=m.tail_logp(np.abs(K),q0,q1); h=max(P['ring_hw_t'][0],P['ring_hw_t'][1]*r)
    A=m.ring_alignment(cv,FA[0],FA[1],r,h); lA=m.tail_logp(A,q0,q1); AL=m.ring_alignment(cv,FL[0],FL[1],r,h); lAL=m.tail_logp(AL,q0,q1)
    j=np.unravel_index(np.abs(K[sl]).argmax(),K[sl].shape); kz=K[sl][j]/(1.4826*np.median(np.abs(K-np.median(K))))
    print('%5.1f  %5.1f  %5.1f  %+6.1f     %5.1f   %5.1f   %5.1f'%(r,V[i][sl].max(),lK[sl].max(),kz,lA[sl].max(),Th[i][sl].max(),lAL[sl].max()))
for nm,Z in [('V',V),('Th',Th)]:
    L=m.BandLaw(Z,P)
    for b,(a,bb) in enumerate(P['bands']):
        v,fit=L.law[b]; z=L.M[b][sl].max(); pts=np.array([[y0,x0,0]],float)
        print('%s band %d: n=%d v(1)=%.1f v(5)=%.1f v(25)=%.1f beta=%.2f | here max=%.1f -> u=%.2f'%(nm,b,len(v),v[0],v[4],v[25],fit[1] if fit else -1,z,L.evidence(pts,np.array([b]))[0]))
