"""Diagnostic for C7 (one process): on the target rims (boxes; evaluation use only), mean of cos 2(theta - phi) by
weight w (exact ranks, no cap), against the von Mises prediction with kappa = w: E cos = I1(w)/I0(w).
Rim = pixels at distance in [0.7, 1.1] x box half-size from the box centre (the box has a ~2 px margin)."""
import os
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS']: os.environ[k]='1'
import sys, importlib.util, numpy as np
from scipy.special import i0e, i1e
sp=importlib.util.spec_from_file_location('v2','work/r2/stats/visible2.py'); v2=importlib.util.module_from_spec(sp); sp.loader.exec_module(v2)
edges=np.array([0,1,2,3,4,5,6,7,8,9,10,13]); out={o:[[] for _ in edges[:-1]] for o in (0,1)}; share={o:[] for o in (0,1)}
H,W=512,640; yy,xx=np.mgrid[:H,:W]
for i in range(1,218,4):
    f='f%04d'%i; rgb=np.load('data/%s/rgb.npy'%f); t=np.load('data/%s/frame_target.npz'%f,allow_pickle=True)
    T=v2.tensors(v2.chans_default(rgb),1.0)
    for o,(c,s,tr) in enumerate(T):
        w=v2.w_exact(tr)
        for (y0,x0,y1,x1) in t['boxes']:
            cy,cx=(y0+y1)/2,(x0+x1)/2; r=0.5*np.sqrt((y1-y0+1)*(x1-x0+1))
            sl=(slice(max(0,int(cy-r-2)),int(cy+r+3)),slice(max(0,int(cx-r-2)),int(cx+r+3)))
            dy=yy[sl]-cy; dx=xx[sl]-cx; d=np.hypot(dy,dx); m=(d>=0.7*r)&(d<=1.1*r)
            phi=np.arctan2(dy,dx); cs=(c[sl]*np.cos(2*phi)+s[sl]*np.sin(2*phi))[m]; ww=w[sl][m]
            share[o].append((ww>5).mean())
            k=np.clip(np.digitize(ww,edges)-1,0,len(edges)-2)
            for b in range(len(edges)-1): out[o][b].append(cs[k==b])
for o in (0,1):
    print('order %d (rim pixels with w>5: %.3f of rim pixels; frame share e^-5=%.4f)'%(o+1,np.mean(share[o]),np.exp(-5)))
    print('  w bin      n     mean cos2(theta-phi)   vM pred I1/I0(w mid)')
    for b in range(len(edges)-1):
        a=np.concatenate(out[o][b]); wm=(edges[b]+edges[b+1])/2
        print('  [%2d,%2d) %7d   %.3f                 %.3f'%(edges[b],edges[b+1],len(a),a.mean() if len(a) else np.nan,i1e(wm)/i0e(wm)))
