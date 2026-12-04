"""Run the final model with overrides on all dev frames (parallel), save predictions, append a line to
work/tables/variants.tsv.   python3 run_variant.py NAME [k=v ...] [--no-thermal] [--no-context] [--tf TRANSFORM] [--nproc N]
TRANSFORM (stress tests of the May shift, applied to the input images):
  lwir_grey      thermal rendered in grey, white = hot (from the palette scalar)
  lwir_greyinv   thermal rendered in grey, black = hot
  rgb_green      visible colours rotated so that the mean colour becomes green (affine colour map)
  rgb_lowc       visible contrast halved about the mean
  rgb_gamma      gamma 0.6 on the visible image
  rgb_blur       Gaussian blur sigma=1 px on the visible image
  rgb_jpeg       JPEG re-compression at quality 40 of the visible image
  rgb_only_noise thermal replaced by white noise (sensor uninformative)"""
import os
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS']: os.environ[k]='1'
import sys, json, time, glob, io, importlib.util, numpy as np
from multiprocessing import Pool
sys.path.insert(0,'work/lib'); import evalmines
args=sys.argv[1:]; name=args[0]; over={}; flags=dict(use_thermal=True,use_context=True); tf=None; nproc=9
i=1
while i<len(args):
    a=args[i]
    if a=='--no-thermal': flags['use_thermal']=False
    elif a=='--no-context': flags['use_context']=False
    elif a=='--tf': tf=args[i+1]; i+=1
    elif a=='--nproc': nproc=int(args[i+1]); i+=1
    else: k,v=a.split('='); over[k]=json.loads(v)
    i+=1
def load():
    spec=importlib.util.spec_from_file_location('final_model',os.environ.get('MODEL_PATH','operators/round1/model.py')); m=importlib.util.module_from_spec(spec); sys.modules['final_model']=m; spec.loader.exec_module(m); return m
def transform(rgb,lw,seed):
    if tf is None: return rgb,lw
    from scipy import ndimage as ndi
    if tf.startswith('lwir_grey'):
        m=load(); T=m.thermal_scalar(lw); T=(T-T.min())/(T.max()-T.min()+1e-9)*255
        if tf=='lwir_greyinv': T=255-T
        return rgb,np.repeat(T.astype(np.uint8)[...,None],3,2)
    if tf=='rgb_only_noise':
        return rgb,np.random.default_rng(seed).integers(0,256,lw.shape[:2]+(1,),dtype=np.uint8).repeat(3,2)
    x=rgb.astype(np.float64)
    if tf=='rgb_green':
        mu=x.reshape(-1,3).mean(0); d=x-mu; y=np.stack([0.75*mu[0]+0.9*d[...,2],1.05*mu[1]+0.9*d[...,0],0.6*mu[2]+0.9*d[...,1]],-1)   # channel permutation + new mean: greenish
    elif tf.startswith('rgb_log'):
        c=float(tf[7:] or 16); y=255*np.log1p(x/c)/np.log1p(255/c)
    elif tf=='rgb_lowc': mu=x.reshape(-1,3).mean(0); y=mu+0.5*(x-mu)
    elif tf=='rgb_gamma': y=255*(x/255)**0.6
    elif tf=='rgb_blur': y=ndi.gaussian_filter(x,(1,1,0))
    elif tf=='rgb_jpeg':
        from PIL import Image
        b=io.BytesIO(); Image.fromarray(rgb).save(b,format='JPEG',quality=40); y=np.asarray(Image.open(io.BytesIO(b.getvalue()))).astype(np.float64)
    else: raise ValueError(tf)
    return np.clip(np.round(y),0,255).astype(np.uint8),lw
_m=None
def work(fid):
    global _m
    if _m is None: _m=load()
    P=dict(_m.PARAMS); P.update(over)
    d='data/%s/'%fid; rgb,lw=transform(np.load(d+'rgb.npy'),np.load(d+'lwir.npy'),int(fid[1:]))
    t0=time.time(); ob=_m.detect(rgb,lw,P,**flags); return fid,ob[:,:3],time.time()-t0
if __name__=='__main__':
    fids=sorted(os.path.basename(p) for p in glob.glob('data/f*'))
    with Pool(nproc) as p: res=p.map(work,fids,chunksize=2)
    os.makedirs('work/runs/var_'+name,exist_ok=True); thr=float(over.get('threshold',0.0))
    np.savez('work/runs/var_%s/pred.npz'%name,**{f:m for f,m,_ in res},**{f+'_thr':np.array(thr) for f,_,_ in res})
    tot=dict(ap_miss=0,at_miss=0,fa=0); by={}
    for f,m,_ in res:
        t=np.load('data/%s/frame_target.npz'%f,allow_pickle=True); tod=json.load(open('data/%s/frame.json'%f))['time_of_day']
        c=evalmines.count(m,thr,t['boxes'],t['classes'])
        for k in tot: tot[k]+=c[k]; by.setdefault(tod,dict(ap_miss=0,at_miss=0,fa=0))[k]+=c[k]
    line='\t'.join([name,json.dumps(over),'thermal=%d context=%d tf=%s'%(flags['use_thermal'],flags['use_context'],tf),str(sum(tot.values())),str(tot['ap_miss']),str(tot['at_miss']),str(tot['fa'])]+['%d'%sum(by[t].values()) for t in ['morning','noon','afternoon']]+['%.1f'%max(r[2] for r in res)])
    open('work/tables/variants.tsv','a').write(line+'\n'); print(line)
