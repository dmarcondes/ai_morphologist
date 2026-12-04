"""How the targets appear in the thermal image, by session and class (model section of the report).
For each target: disc mean minus annulus mean of the thermal scalar at the box size (disc radius 0.8*half-size,
annulus 1.3-2 x half-size), in units of the frame's robust spread (1.4826 MAD) of the same difference taken at
random positions; and the same for the hottest / coldest 20% of the disc (crescents and rims).
Output: work/tables/thermal_signs.txt"""
import numpy as np, glob, json, os, sys, importlib.util
spec=importlib.util.spec_from_file_location('final_model','operators/round1/model.py'); m=importlib.util.module_from_spec(spec); sys.modules['final_model']=m; spec.loader.exec_module(m)
rows=[]; rng=np.random.default_rng(0)
def stat(T,cy,cx,rb):
    H,W=T.shape; R=int(np.ceil(2*rb))+1
    y0,y1,x0,x1=int(cy)-R,int(cy)+R+1,int(cx)-R,int(cx)+R+1
    if y0<0 or x0<0 or y1>H or x1>W: return None
    P=T[y0:y1,x0:x1]; yy,xx=np.mgrid[y0:y1,x0:x1]; rr=np.hypot(yy-cy,xx-cx)
    d=P[rr<=max(0.8*rb,1)]; a=P[(rr>1.3*rb)&(rr<=2*rb)]
    return d.mean()-a.mean(), np.percentile(d,90)-np.median(a), np.percentile(d,10)-np.median(a)
for d in sorted(glob.glob('data/f*')):
    T=m.thermal_scalar(np.load(d+'/lwir.npy')); t=np.load(d+'/frame_target.npz',allow_pickle=True); tod=json.load(open(d+'/frame.json'))['time_of_day']
    for b,c in zip(t['boxes'],t['classes']):
        rb=np.sqrt((b[2]-b[0]+1)*(b[3]-b[1]+1))/2; s=stat(T,(b[0]+b[2])/2,(b[1]+b[3])/2,rb)
        if s is None: continue
        ref=[]
        for _ in range(60):
            q=stat(T,rng.integers(60,452),rng.integers(60,580),rb)
            if q is not None: ref.append(q)
        ref=np.array(ref); med=np.median(ref,0); sc=1.4826*np.median(np.abs(ref-med),0)+1e-6
        rows.append((tod,str(c),rb)+tuple((np.array(s)-med)/sc))
out=['z of thermal contrast at targets (disc-annulus, hottest decile, coldest decile), frame-normalised.',
     'session    class       n   | mean contrast: %warm(z>2) %cold(z<-2) %none | hot part z>3: %  | cold part z<-3: % | median z']
for tod in ['morning','noon','afternoon']:
    for c in ['at_plastic','at_metal','ap_plastic','ap_metal']:
        r=np.array([x[3:] for x in rows if x[0]==tod and x[1]==c])
        if len(r)==0: continue
        z=r[:,0]; out.append('%-10s %-10s %4d | %5.0f %5.0f %5.0f | %5.0f | %5.0f | %5.1f'%(tod,c,len(r),100*(z>2).mean(),100*(z<-2).mean(),100*(np.abs(z)<=2).mean(),100*(r[:,1]>3).mean(),100*(r[:,2]<-3).mean(),np.median(z)))
open('work/tables/thermal_signs.txt','w').write('\n'.join(out)+'\n'); print('\n'.join(out))
