"""Reviewer P, reply 1: residual of the lab's nipple frame on bodies matched between the exams (pairs read from
/tmp/rp/mass.txt, reviews/P1_mass.py: same area rank and a common shift).  Full residual and its radial part
(difference of nipple distance).  Output: /tmp/rp/reply1_frame.txt"""
import sys, pickle, numpy as np
sys.path.insert(0,'operators/final'); sys.dont_write_bytecode=True
import views
PAIRS={('w38','CC'):[((1502,2442),(1691,2296)),((1715,2390),(1897,2263)),((1916,2704),(2055,2588)),((2139,2354),(2323,2270)),((1850,2889),(1981,2761)),((1676,2669),(1810,2516))],
 ('w38','MLO'):[((2317,2257),(2383,2261)),((2392,2173),(2427,2166)),((2744,2296),(2790,2238)),((2362,2491),(2432,2466)),((2301,2671),(2397,2647)),((2143,2343),(2193,2343))],
 ('w18','CC'):[((1307,2077),(1541,2903)),((2034,1830),(2302,2635)),((1906,1990),(2114,2781)),((1323,1990),(1541,2812)),((1864,1585),(2106,2393)),((1687,1681),(1956,2501)),((1632,1729),(1854,2540))],
 ('w18','MLO'):[((1590,2058),(1672,2874)),((2109,1871),(2172,2684)),((2238,2139),(2328,2903)),((1679,2030),(1757,2830)),((1911,1662),(1954,2478)),((2184,1684),(2229,2477))],
 ('w31','MLO'):[((668,2477),(918,2822))]}
out=[]
def vec(w,im,p):
    d=pickle.load(open(f'/tmp/rp/dump/{w}_{im}.pkl','rb')); g=views.geometry(d['geo'],d['px'],0.0)
    return (np.array(p)-g['off']+0.5)*g['px']-g['nip']
for (w,v),L in PAIRS.items():
    R=[]
    for a,b in L:
        pa,pb=vec(w,f'{v}_recent',a),vec(w,f'{v}_prior',b); R.append((np.hypot(*(pa-pb)),abs(np.hypot(*pa)-np.hypot(*pb)),np.degrees(np.arctan2(pb[1],-pb[0])-np.arctan2(pa[1],-pa[0])),np.hypot(*pa)))
    R=np.array(R); out.append(f'{w} {v}: n={len(L)} | frame residual mm: '+' '.join(f'{x:.1f}' for x in R[:,0])+' | nipple-distance difference mm: '+' '.join(f'{x:.1f}' for x in R[:,1])+' | rotation about the nipple, deg: '+' '.join(f'{x:+.1f}' for x in R[:,2])+f' | nipple distance {R[:,3].min():.0f}-{R[:,3].max():.0f} mm')
open('/tmp/rp/reply1_frame.txt','w').write('\n'.join(out)+'\n'); print('\n'.join(out))
# residual of the same pairs after the best common shift, and after the best affine map (n >= 5), in mm
for (w,v),L in PAIRS.items():
    if len(L)<5: continue
    px=pickle.load(open(f'/tmp/rp/dump/{w}_{v}_recent.pkl','rb'))['px']; A=np.array([a for a,b in L],float)*px; B=np.array([b for a,b in L],float)*px
    r1=np.hypot(*((B-A)-(B-A).mean(0)).T); X=np.c_[A,np.ones(len(A))]; C=np.linalg.lstsq(X,B,rcond=None)[0]; r2=np.hypot(*(X@C-B).T)
    s=f'{w} {v}: after a common shift, residual mm: '+' '.join(f'{x:.1f}' for x in r1)+f' (rms {np.sqrt((r1**2).mean()):.1f}) | after an affine fit ({len(L)} points, 6 parameters): rms {np.sqrt((r2**2).mean()):.1f}'
    out.append(s); print(s)
open('/tmp/rp/reply1_frame.txt','w').write('\n'.join(out)+'\n')
