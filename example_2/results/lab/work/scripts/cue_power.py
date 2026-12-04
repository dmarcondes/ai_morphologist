"""Power of each cue under the Lehmann model: mean of -ln p at targets (best over the box centre region and the
target's scale band) vs the same neighbourhood-maximum at random background locations."""
import os
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS']: os.environ[k]='1'
import sys, glob, json, pickle, numpy as np
from multiprocessing import Pool
from scipy import ndimage as ndi
sys.path.insert(0,'work/lib'); import v1core; core=v1core.load()
R=core.RADII
def extra_fields(rgb,lwir):
    H,W=rgb.shape[:2]; cv=core.Conv((H,W),int(2*R.max())+4)
    Y=core.whiten(rgb); T=core.thermal_scalar(lwir)
    # gradient surprise w=-ln(1-rank) of colour gradient energy; pixel RX m=|Y|^2 surprise
    tr=0
    for c in range(3):
        gy=ndi.gaussian_filter(Y[...,c],1.0,order=(1,0)); gx=ndi.gaussian_filter(Y[...,c],1.0,order=(0,1)); tr=tr+gx*gx+gy*gy
    w=np.minimum(-np.log(1-core.rank01(tr)+1e-6),8.0); m=np.minimum(-np.log(1-core.rank01((Y**2).sum(-1))+1e-6),8.0)
    t1,t2=core.tensor([T],2.0); FTA=(cv.fft(t1),cv.fft(t2)); Fw=cv.fft(w); Fm=cv.fft(m)
    out={'E':[],'M':[],'TA':[]}
    for r in R:
        out['E'].append(cv.corr(Fw,('d',1.1*r),core.disc(1.1*r),True)-cv.corr(Fw,('a2',r),core.ann(1.5*r,2.5*r),True))
        out['M'].append(cv.corr(Fm,('d',r),core.disc(r),True)-cv.corr(Fm,('a2',r),core.ann(1.5*r,2.5*r),True))
        out['TA'].append(core.ring_align(cv,FTA[0],FTA[1],r,bw=max(1.0,0.15*r)))
    return {k:np.stack(v) for k,v in out.items()}
def work(fid):
    d='data/%s/'%fid; rgb=np.load(d+'rgb.npy'); lw=np.load(d+'lwir.npy')
    F=core.cue_fields(rgb,lw); F.update(extra_fields(rgb,lw))
    LP={k:np.stack([core.tail_logp(F[k][si]) for si in range(len(R))]) for k in F}
    t=np.load(d+'frame_target.npz',allow_pickle=True); B=t['boxes']; C=[str(c) for c in t['classes']]
    tod=json.load(open(d+'frame.json'))['time_of_day'][:4]
    rows=[]; rng=np.random.default_rng(int(fid[1:]))
    mask=np.zeros(rgb.shape[:2],bool)
    for b in B: mask[max(0,b[0]-8):b[2]+9,max(0,b[1]-8):b[3]+9]=True
    def nbmax(lp,cy,cx,rb):
        ss=[i for i,r in enumerate(R) if 0.6*rb<=r<=1.2*rb] or [int(np.argmin(np.abs(R-rb)))]
        h=max(1,int(round(rb/3)))
        y0,y1=max(0,cy-h),min(lp.shape[1],cy+h+1); x0,x1=max(0,cx-h),min(lp.shape[2],cx+h+1)
        return float(lp[ss,y0:y1,x0:x1].max())
    for i,b in enumerate(B):
        rb=np.sqrt((b[2]-b[0]+1)*(b[3]-b[1]+1))/2; cy=(b[0]+b[2])//2; cx=(b[1]+b[3])//2
        rows.append((fid,tod,C[i],rb,1)+tuple(nbmax(LP[k],cy,cx,rb) for k in sorted(LP)))
        for _ in range(3):   # matched background samples
            for tries in range(50):
                y=int(rng.integers(10,502)); x=int(rng.integers(10,630))
                if not mask[y,x]: break
            rows.append((fid,tod,C[i],rb,0)+tuple(nbmax(LP[k],y,x,rb) for k in sorted(LP)))
    return rows,sorted(LP)
if __name__=='__main__':
    fids=sorted(os.path.basename(p) for p in glob.glob('data/f*'))[::2]
    with Pool(9) as p: res=p.map(work,fids,chunksize=1)
    names=res[0][1]; rows=[r for rr,_ in res for r in rr]
    pickle.dump((names,rows),open('work/cue_power.pkl','wb'))
    G=[('morn-at',lambda r:r[1]=='morn' and r[2][:2]=='at'),('noon-at',lambda r:r[1]=='noon' and r[2][:2]=='at'),('afte-at',lambda r:r[1]=='afte' and r[2][:2]=='at'),
       ('morn-ap',lambda r:r[1]=='morn' and r[2][:2]=='ap'),('noon-ap',lambda r:r[1]=='noon' and r[2][:2]=='ap'),('afte-ap',lambda r:r[1]=='afte' and r[2][:2]=='ap'),
       ('r<4',lambda r:r[3]<4),('r4-7',lambda r:4<=r[3]<7),('r7-11',lambda r:7<=r[3]<11),('r11-16',lambda r:11<=r[3]<16),('r>16',lambda r:r[3]>=16),('ALL',lambda r:True)]
    print('mean(-ln p) at targets / at matched background;   median in brackets')
    print('%-4s'%'cue'+' '.join('%-14s'%g for g,_ in G))
    for j,k in enumerate(names):
        line='%-4s'%k
        for g,f in G:
            a=np.array([r[5+j] for r in rows if f(r) and r[4]==1]); b=np.array([r[5+j] for r in rows if f(r) and r[4]==0])
            line+='%4.1f/%3.1f[%4.1f] '%(a.mean(),b.mean(),np.median(a))
        print(line)
