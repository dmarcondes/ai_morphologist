"""Test of the rotational-symmetry claim: angular residual variance inside mines vs grass.
For each target (and matched random background points): polar resampling around the best centre (search +-3 px),
rings rho<=0.85 R; residual after removing per-ring mean (m0) or mean+dipole (m1); reference = variance about the
annulus mean of the annulus [1.25R,1.8R]. Statistic L = ln(var_ref/var_res), colour = 3 whitened channels pooled."""
import os
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS']: os.environ[k]='1'
import sys, glob, json, numpy as np
from multiprocessing import Pool
from scipy import ndimage as ndi
sys.path.insert(0,'work/lib'); import v1core; core=v1core.load('operators/v2/core.py','v2core')
def polar(Y,cy,cx,rhos,nth):
    th=np.arange(nth)*2*np.pi/nth
    yy=cy+rhos[:,None]*np.sin(th)[None]; xx=cx+rhos[:,None]*np.cos(th)[None]
    return np.stack([ndi.map_coordinates(Y[...,c],[yy,xx],order=1,mode='reflect') for c in range(Y.shape[-1])],-1), th
def stats(Y,cy,cx,R):
    nth=max(16,int(2*np.pi*R)); rin=np.arange(0.5,max(0.85*R,1.0),1.0); rout=np.arange(1.25*R,1.8*R+1e-6,1.0)
    Pi,th=polar(Y,cy,cx,rin,nth); Po,_=polar(Y,cy,cx,rout,nth)
    wr=rin[:,None,None]*np.ones_like(Pi)   # area weight ~ rho
    m=Pi.mean(1,keepdims=True); res0=Pi-m
    c=(res0*np.cos(th)[None,:,None]).mean(1,keepdims=True)*2; s=(res0*np.sin(th)[None,:,None]).mean(1,keepdims=True)*2
    res1=res0-c*np.cos(th)[None,:,None]-s*np.sin(th)[None,:,None]
    v0=(wr*res0**2).sum()/wr.sum(); v1=(wr*res1**2).sum()/wr.sum()
    mo=Po.mean((0,1)); vref=((Po-mo)**2).mean()
    vtot=(wr*(Pi-mo)**2).sum()/wr.sum()     # in-disc variance about the annulus mean (contrast + everything)
    return np.log(vref/(v0+1e-4)),np.log(vref/(v1+1e-4)),np.log(vtot/(v1+1e-4))
def best(Y,cy,cx,R):
    b=None
    for dy in range(-3,4,1):
        for dx in range(-3,4,1):
            for f in (0.8,1.0):
                s=stats(Y,cy+dy,cx+dx,R*f)
                if b is None or s[2]>b[2]: b=s
    return b
def work(fid):
    d='data/%s/'%fid; rgb=np.load(d+'rgb.npy'); Y=core.whiten(rgb)
    t=np.load(d+'frame_target.npz',allow_pickle=True); B=t['boxes']; C=[str(c) for c in t['classes']]
    tod=json.load(open(d+'frame.json'))['time_of_day'][:4]; rng=np.random.default_rng(int(fid[1:])); rows=[]
    mask=np.zeros(rgb.shape[:2],bool)
    for b in B: mask[max(0,b[0]-8):b[2]+9,max(0,b[1]-8):b[3]+9]=True
    for i,b in enumerate(B):
        rb=np.sqrt((b[2]-b[0]+1)*(b[3]-b[1]+1))/2; R=0.9*rb
        rows.append((tod,C[i][:2],rb,1)+best(Y,(b[0]+b[2])/2,(b[1]+b[3])/2,R))
        for _ in range(4):
            for tries in range(50):
                y=int(rng.integers(40,472)); x=int(rng.integers(40,600))
                if not mask[y,x]: break
            rows.append((tod,C[i][:2],rb,0)+best(Y,y,x,R))
    return rows
if __name__=='__main__':
    fids=sorted(os.path.basename(p) for p in glob.glob('data/f*'))[::4]
    with Pool(9) as p: res=p.map(work,fids,chunksize=1)
    rows=[r for rr in res for r in rr]
    import pickle; pickle.dump(rows,open('work/angres_test.pkl','wb'))
    G=[('morn',lambda r:r[0]=='morn'),('noon',lambda r:r[0]=='noon'),('afte',lambda r:r[0]=='afte'),('r<5',lambda r:r[2]<5),('r5-8',lambda r:5<=r[2]<8),('r8-12',lambda r:8<=r[2]<12),('r12-18',lambda r:12<=r[2]<18),('r>18',lambda r:r[2]>=18)]
    for j,name in enumerate(['L0=ln(vref/res0)','L1=ln(vref/res_dipole)','L2=ln(vtot_in/res_dipole)']):
        print(name,'  quantiles 10/50/90 mines | 50/90/99 background | frac of mines above bg 99%')
        for g,f in G:
            a=np.array([r[4+j] for r in rows if f(r) and r[3]==1]); b=np.array([r[4+j] for r in rows if f(r) and r[3]==0])
            print('   %-7s n=%4d  %5.2f %5.2f %5.2f | %5.2f %5.2f %5.2f | %.2f'%((g,len(a))+tuple(np.percentile(a,[10,50,90]))+tuple(np.percentile(b,[50,90,99]))+((a>np.percentile(b,99)).mean(),)))
