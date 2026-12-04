"""Reviewer M: run the lab's final model on the 217 frames with one change, count errors (work/lib/evalmines.py).
usage: python3 reviews/m_run.py NAME [nproc]   NAME in VARIANTS below. Output: /tmp/revM/run_<NAME>.txt, pred_<NAME>.npz"""
import os
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS']: os.environ[k]='1'
import sys, json, glob, importlib.util, numpy as np
from multiprocessing import Pool
sys.dont_write_bytecode=True
sys.path.insert(0,'work/lib'); import evalmines
name=sys.argv[1]; nproc=int(sys.argv[2]) if len(sys.argv)>2 else 3
def load():
    spec=importlib.util.spec_from_file_location('fm_'+name,'operators/final/model.py'); m=importlib.util.module_from_spec(spec); sys.modules['fm_'+name]=m; spec.loader.exec_module(m)
    P=dict(m.PARAMS)
    if name=='base': pass
    elif name in ('thmax','thA','thK','thsum'):      # how the two thermal terms are combined: sum (lab), max, K only, A only
        mode=name[2:]; np_=np
        def statistics(rgb,lwir,P=P):
            radii=P['radii']; H,W=rgb.shape[:2]; cv=m.Conv((H,W),int(2.5*radii.max())+4)
            Y=m.whiten(rgb); T=m.thermal_scalar(lwir); q0,q1=P['q_tail']; ch=[Y[...,c] for c in range(3)]
            e1,e2=m.orientation_field(ch,P['sigma_v'],P['w_cap']); l1,l2=m.line_field(ch,P['sigma_v'],P['w_cap']); FV=(cv.fft(e1+l1),cv.fft(e2+l2))
            V=np.stack([m.tail_logp(m.ring_alignment(cv,FV[0],FV[1],r,P['ring_hw']),q0,q1) for r in radii])
            FT=cv.fft(T); a0,a1=P['annulus']
            def contrast(r): return np.abs(cv.corr(FT,('d',r),lambda y,x,rr: rr<=r,True)-cv.corr(FT,('a',r),lambda y,x,rr:(rr>a0*r)&(rr<=a1*r),True))
            t1,t2=m.orientation_field([T],P['sigma_t'],P['w_cap']); FA=(cv.fft(t1),cv.fft(t2)); hw0,hw1=P['ring_hw_t']
            out=[]
            for r in radii:
                lK=m.tail_logp(contrast(r),q0,q1); lA=m.tail_logp(m.ring_alignment(cv,FA[0],FA[1],r,max(hw0,hw1*r)),q0,q1)
                out.append({'max':np.maximum(lK,lA),'K':lK,'A':lA,'sum':lK+lA}[mode])
            return V,np.stack(out)
        m.statistics=statistics
    elif name in ('trank','tgauss'):  # thermal scalar replaced by its rank in the frame (invariant under every increasing map)
        ts=m.thermal_scalar
        def thermal_scalar(lw):
            T=ts(lw); o=np.argsort(T.ravel(),kind='stable'); r=np.empty(T.size,np.float64); r[o]=(np.arange(T.size)+0.5)/T.size
            # average ranks over ties
            v=T.ravel(); u,inv=np.unique(v,return_inverse=True); s=np.bincount(inv,weights=r); c=np.bincount(inv); r=(s/c)[inv]
            if name=='tgauss':
                from scipy.special import ndtri
                r=ndtri(np.clip(r,1e-6,1-1e-6))
            return r.reshape(T.shape).astype(np.float32)
        m.thermal_scalar=thermal_scalar
    else: raise ValueError(name)
    return m,P
_m=None
def work(fid):
    global _m
    if _m is None: _m=load()
    m,P=_m; d='data/%s/'%fid
    ob=m.detect(np.load(d+'rgb.npy'),np.load(d+'lwir.npy'),P); return fid,ob
if __name__=='__main__':
    fids=sorted(os.path.basename(p) for p in glob.glob('data/f*'))
    with Pool(nproc) as p: res=p.map(work,fids,chunksize=2)
    np.savez('/tmp/revM/pred_%s.npz'%name,**{f:o for f,o in res})
    tot={}; rec={}
    for f,ob in res:
        t=np.load('data/%s/frame_target.npz'%f,allow_pickle=True); tod=json.load(open('data/%s/frame.json'%f))['time_of_day']
        c=evalmines.count(ob[:,:3],0.0,t['boxes'],t['classes'])
        for k in ['ap_miss','at_miss','fa']:
            tot[('all',k)]=tot.get(('all',k),0)+c[k]; tot[(tod,k)]=tot.get((tod,k),0)+c[k]
        for cl,tk in zip(t['classes'],c['taken']):
            a=rec.setdefault((str(cl),tod),[0,0]); a[0]+=int(tk); a[1]+=1
    out=[name]
    for s in ['all','morning','noon','afternoon']: out.append('%-9s AP missed %3d  AT missed %3d  false %3d'%(s,tot[(s,'ap_miss')],tot[(s,'at_miss')],tot[(s,'fa')]))
    for cl in ['at_plastic','at_metal','ap_plastic','ap_metal']: out.append('%-10s '%cl+'  '.join('%s %d/%d'%(s,*rec.get((cl,s),[0,0])) for s in ['morning','noon','afternoon']))
    open('/tmp/revM/run_%s.txt'%name,'w').write('\n'.join(out)+'\n'); print('\n'.join(out))
