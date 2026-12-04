"""Check of Proposition 5 on the dev frames: spread of the raw ring statistic A(x,r) on background (robust standard
deviation over the frame) and its value at targets (maximum of A within the box, at the radius of the grid nearest
to 0.9 x box half-size). 55 frames (every 4th). Output: work/tables/ring_check.txt"""
import os
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS']: os.environ[k]='1'
import sys, glob, importlib.util, numpy as np
from multiprocessing import Pool
def load():
    spec=importlib.util.spec_from_file_location('final_model','operators/round1/model.py'); m=importlib.util.module_from_spec(spec); sys.modules['final_model']=m; spec.loader.exec_module(m); return m
_m=None
def work(fid):
    global _m
    if _m is None: _m=load()
    m=_m; P=m.PARAMS; radii=P['radii']; d='data/%s/'%fid; rgb=np.load(d+'rgb.npy'); B=np.load(d+'frame_target.npz',allow_pickle=True)['boxes']
    cv=m.Conv(rgb.shape[:2],int(2.5*radii.max())+4); Y=m.whiten(rgb); ch=[Y[...,c] for c in range(3)]
    e1,e2=m.orientation_field(ch,P['sigma_v'],P['w_cap']); l1,l2=m.line_field(ch,P['sigma_v'],P['w_cap']); F=(cv.fft(e1+l1),cv.fft(e2+l2))
    A=[m.ring_alignment(cv,F[0],F[1],r,P['ring_hw']) for r in radii]
    sd=[1.4826*np.median(np.abs(a[::3,::3]-np.median(a[::3,::3]))) for a in A]; mean=[float(np.median(a[::3,::3])) for a in A]
    tg=[]
    for b in B:
        rb=np.sqrt((b[2]-b[0]+1)*(b[3]-b[1]+1))/2; k=int(np.argmin(np.abs(np.log(radii/(0.9*rb)))))
        tg.append((k,float(A[k][b[0]:b[2]+1,b[1]:b[3]+1].max())))
    return sd,mean,tg
if __name__=='__main__':
    fids=sorted(os.path.basename(p) for p in glob.glob('data/f*'))[::4]
    with Pool(2) as p: res=p.map(work,fids)
    m=load(); radii=m.PARAMS['radii']; sd=np.array([r[0] for r in res]); mn=np.array([r[1] for r in res]); tg=[t for r in res for t in r[2]]
    out=['radius  m=pi*r  bound 2/sqrt(m)  background: median  robust sd (median over frames)  |  targets at this radius: n, A quartiles, median A/sd']
    for k,r in enumerate(radii):
        v=np.array([a for kk,a in tg if kk==k]); s=np.median(sd[:,k])
        out.append('%5.1f  %5.1f  %5.2f   %6.3f  %5.3f  |  %4d  %s  %s'%(r,np.pi*r,2/np.sqrt(np.pi*r),np.median(mn[:,k]),s,len(v),np.round(np.percentile(v,[25,50,75]),2).tolist() if len(v)>3 else '-','%.1f'%(np.median(v)/s) if len(v)>3 else '-'))
    open('work/tables/ring_check.txt','w').write('\n'.join(out)+'\n'); print('\n'.join(out))
