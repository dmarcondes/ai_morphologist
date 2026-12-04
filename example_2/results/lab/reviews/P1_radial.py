"""Contrast-invariant circular symmetry: share of the variance of the image inside a disc of radius R that is explained by its
radial mean profile (rings 1 px wide), summed over the three colour channels:
   S(x,R) = [sum_r n_r m_r(x)^2 - N m(x)^2] / [sum_D I^2 - N m(x)^2 + N eps^2],  eps = 2 grey levels (noise floor, fixed a priori).
Scale: R in {0.8,1,1.25} x (frame median AT box size - 4)/2  (ORACLE scale from the targets; measurement only).
For each AT target: max of S within the box; its rank among the local maxima of max_R S in the frame (non-max suppression radius R).
Output: recall@N of AT targets, split found/missed by the lab's operator, by session."""
import numpy as np, os, sys, json
from scipy import ndimage as ndi
from scipy.signal import fftconvolve
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from P1_panel import match, L
def sym_map(img, R, eps=2.0):
    R=max(int(round(R)),3); yy,xx=np.mgrid[-R:R+1,-R:R+1]; rho=np.hypot(yy,xx)
    disc=(rho<=R+0.5).astype(float); N=disc.sum()
    expl=0; tot=0
    for c in range(3):
        I=img[...,c]; Ip=np.pad(I,R,mode='reflect')
        m=fftconvolve(Ip,disc,mode='valid')/N
        s2=fftconvolve(Ip*Ip,disc,mode='valid')
        e=0
        for r in range(0,R+1):
            k=((rho>r-0.5)&(rho<=r+0.5)).astype(float); n=k.sum()
            mr=fftconvolve(Ip,k,mode='valid')/n; e=e+n*mr*mr
        expl=expl+e-N*m*m; tot=tot+s2-N*m*m
    return np.maximum(expl,0)/(np.maximum(tot,0)+3*N*eps*eps)
def run(i):
    rgb=np.load(f'{L}/data/{i}/rgb.npy').astype(float)
    rgb=ndi.gaussian_filter(rgb,(0.7,0.7,0))
    t=np.load(f'{L}/data/{i}/frame_target.npz',allow_pickle=True); tod=json.load(open(f'{L}/data/{i}/frame.json'))['time_of_day']
    b=t['boxes']; cl=np.array([str(c) for c in t['classes']]); at=np.array([c.startswith('at') for c in cl])
    if not at.any(): return []
    sz=np.sqrt((b[:,2]-b[:,0]+1)*(b[:,3]-b[:,1]+1)); R0=(np.median(sz[at])-4)/2
    if R0<3.5: return []
    S=np.max([sym_map(rgb,R0*f) for f in (0.8,1.0,1.25)],0)
    o=np.load(f'{L}/organiser_runs/round_1/outputs/{i}.npz'); pts,found,used=match(b,o['mines'],float(o['threshold']))
    nm=int(round(R0)); mx=(S==ndi.maximum_filter(S,2*nm+1))
    ys,xs=np.nonzero(mx); v=S[ys,xs]; order=np.argsort(-v); ys,xs,v=ys[order],xs[order],v[order]
    out=[]
    for k in np.where(at)[0]:
        ins=(ys>=b[k,0])&(ys<=b[k,2])&(xs>=b[k,1])&(xs<=b[k,3])
        rank=int(np.nonzero(ins)[0][0])+1 if ins.any() else 9999
        out.append((i,tod,cl[k],sz[k],bool(found[k]>=0),rank,float(S[b[k,0]:b[k,2]+1,b[k,1]:b[k,3]+1].max()),len(v)))
    return out
if __name__=='__main__':
    from multiprocessing import Pool
    ids=sorted(os.listdir(f'{L}/data'))
    with Pool(4) as p: res=p.map(run,ids)
    rows=[r for x in res for r in x]
    import pickle; pickle.dump(rows,open('/tmp/revP/radial_rows.pkl','wb'))
    tod=np.array([r[1] for r in rows]); cl=np.array([r[2] for r in rows]); f=np.array([r[4] for r in rows]); rk=np.array([r[5] for r in rows]); nmax=np.array([r[7] for r in rows])
    print('AT targets in frames with AT radius >= 3.5 px:',len(rows),' median number of local maxima per frame:',np.median(nmax))
    def line(n,m): print('%-34s n=%4d  rank<=5 %.2f  <=10 %.2f  <=20 %.2f  <=30 %.2f   median rank %d'%(n,m.sum(),(rk[m]<=5).mean(),(rk[m]<=10).mean(),(rk[m]<=20).mean(),(rk[m]<=30).mean(),np.median(rk[m])))
    line('all AT',np.ones(len(rk),bool)); line('found by lab',f); line('missed by lab',~f)
    for s in ['morning','noon','afternoon']:
        for c in ['at_plastic','at_metal']:
            line(f'{s} {c} found',(tod==s)&(cl==c)&f); line(f'{s} {c} MISSED',(tod==s)&(cl==c)&~f)
