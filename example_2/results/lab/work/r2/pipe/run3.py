"""Round-2 experiment runner for m3.
  python3 run3.py build CACHE [nproc] [k=v ...]          object tables -> work/r2/cache/CACHE.pkl
  python3 run3.py fit CACHE RUN [--prior FILE] [k=v ...]  fit + evaluation -> work/r2/runs/RUN/{dev.npz,fit.pkl,report.txt}
"""
import os
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS']: os.environ[k]='1'
import sys, glob, json, pickle, numpy as np
from multiprocessing import Pool
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,'work/lib'); sys.path.insert(0,'work/r2/layout')
import m3, evalmines, layout_tools as lt
def session(f): n=int(f[1:]); return 'morning' if n<=75 else ('noon' if n<=158 else 'afternoon')
_P=None
def _init(P):
    global _P; _P=P
_SF=None
def stats_fn(P):
    """P['stats'] = 'path/to/module.py:function' -> callable(rgb,lwir,P) returning {name: field stack}; None = default"""
    global _SF
    spec=P.get('stats')
    if not spec: return None
    if _SF is None or _SF[0]!=spec:
        path,fn=spec.split(':'); import importlib.util
        sp=importlib.util.spec_from_file_location('r2stats_'+os.path.basename(path)[:-3],path); mod=importlib.util.module_from_spec(sp); sys.modules[sp.name]=mod; sp.loader.exec_module(mod)
        _SF=(spec,getattr(mod,fn))
    return _SF[1]
def _build(fid):
    d='data/%s/'%fid; return fid,m3.sensor_objects(np.load(d+'rgb.npy'),np.load(d+'lwir.npy'),_P,stats_fn(_P))
def build(name,nproc,over):
    global _P; _P=dict(m3.P3); _P.update(over)
    fids=sorted(os.path.basename(p) for p in glob.glob('data/f*'))
    with Pool(nproc,initializer=_init,initargs=(_P,)) as p: res=dict(p.map(_build,fids,chunksize=2))
    pickle.dump(dict(objs=res,P=_P),open('work/r2/cache/%s.pkl'%name,'wb'))
    print('objects per frame: median %d'%np.median([o['n'] for o in res.values()]))
def labels_of(f,y,x,L,B):
    """2 target (best object of a box), 3 other object in a box / at a boxed site, 1 on an unboxed physical mine, 0 non-mine, -1 unknown"""
    l=np.zeros(len(y),int); box=-np.ones(len(y),int)
    for i,b in enumerate(B):
        m=(y>=b[0]-2)&(y<=b[2]+2)&(x>=b[1]-2)&(x<=b[3]+2)&(box<0); box[m]=i
    for i in np.unique(box[box>=0]):
        j=np.nonzero(box==i)[0]; l[j]=3; l[j[np.argmax(L[j])]]=2
    out=box<0
    if not lt.registered(f): l[out]=-1
    elif out.any():
        cl=lt.classify_points(f,np.column_stack([y[out],x[out]])); idx=np.nonzero(out)[0]
        l[idx[(cl['site']>=0)&~cl['boxed']]]=1; l[idx[(cl['site']>=0)&cl['boxed']]]=3
    return l
def curve(preds,T,targets=(45,90,150)):
    allv=np.sort(np.concatenate([p[:,2] for p in preds.values()]))[::-1]; out=[]
    for fa_t in targets:
        lo,hi=0,min(len(allv)-1,5000)
        while hi-lo>1:
            mid=(lo+hi)//2; fa=sum(evalmines.count(preds[f],allv[mid],T[f][0],T[f][1])['fa'] for f in preds)
            if fa>fa_t: hi=mid
            else: lo=mid
        a=b=c=0
        for f in preds:
            r=evalmines.count(preds[f],allv[lo],T[f][0],T[f][1]); a+=r['ap_miss']; b+=r['at_miss']; c+=r['fa']
        out.append('%d/%d/%d'%(a,b,c))
    return '  '.join(out)
def evaluate(res,thr=0.0,full=True):
    """res: {fid: dict(y,x,L,U,band,par)}"""
    lines=[]; T={f:(lambda t:(t['boxes'],t['classes']))(np.load('data/%s/frame_target.npz'%f,allow_pickle=True)) for f in res}
    pred={f:np.column_stack([r['y'],r['x'],r['L']]) for f,r in res.items()}
    tot={s:[0,0,0] for s in ['morning','noon','afternoon']}; rows=[]; cat=dict(dup_in_box=0,unboxed_mine=0,non_mine=0,unregistered=0)
    lab={}
    for f in sorted(res):
        c=evalmines.count(pred[f],thr,*T[f]); a=tot[session(f)]; a[0]+=c['ap_miss']; a[1]+=c['at_miss']; a[2]+=c['fa']
        rows.append((f,len(T[f][0]),int(c['taken'].sum()),c['fa'],int((res[f]['L']>=thr).sum())))
        l=labels_of(f,res[f]['y'],res[f]['x'],res[f]['L'],T[f][0]); lab[f]=l
        fa=c['kept'][c['assign']<0]
        for (y,x,sc) in fa:
            j=np.argmin((res[f]['y']-y)**2+(res[f]['x']-x)**2); v=l[j]
            cat['dup_in_box' if v in (2,3) else ('unboxed_mine' if v==1 else ('non_mine' if v==0 else 'unregistered'))]+=1
    S=np.sum(list(tot.values()),0)
    lines.append('TRIPLE %d / %d / %d  (equal-cost %d)  '%(S[0],S[1],S[2],S.sum())+'  '.join('%s %d/%d/%d (%d)'%(s[:4],*tot[s],sum(tot[s])) for s in tot))
    lines.append('answers on no box: '+str(cat))
    R=np.array([r[1:] for r in rows])
    lines.append('frames with no answer: %d (%s); recall by boxes in frame: '%((R[:,3]==0).sum(),' '.join(r[0] for r in rows if r[4]==0)[:90])+'; '.join('%d-%d: %.2f'%(lo,hi,R[(R[:,0]>=lo)&(R[:,0]<=hi),1].sum()/max(R[(R[:,0]>=lo)&(R[:,0]<=hi),0].sum(),1)) for lo,hi in [(1,3),(4,5),(6,8),(9,99)]))
    lines.append('at fixed answers on no box (AP/AT/no-box): '+curve(pred,T))
    if full:
        L=np.concatenate([res[f]['L'] for f in sorted(res)]); l=np.concatenate([lab[f] for f in sorted(res)]); U=np.concatenate([res[f]['U'] for f in sorted(res)])
        p=1/(1+np.exp(-np.clip(L,-50,50))); known=l>=0
        lines.append('reliability (registered frames) bin: n | posterior | target | unboxed mine | non-mine')
        for lo,hi in [(0.05,0.2),(0.2,0.4),(0.4,0.6),(0.6,0.8),(0.8,0.95),(0.95,0.99),(0.99,1.01)]:
            m=known&(p>=lo)&(p<hi); n=max(m.sum(),1); lines.append('   [%.2f,%.2f): %5d | %.2f | %.2f | %.2f | %.2f'%(lo,hi,m.sum(),p[m].mean() if m.any() else 0,(l[m]==2).sum()/n,(l[m]==1).sum()/n,(l[m]==0).sum()/n))
        nm=l==0
        for k in range(U.shape[1]): lines.append('   non-mine objects, stat %d: observed/nominal P(u>t): '%k+'  '.join('t=%d: %.2f (%d)'%(t,(U[nm,k]>t).mean()/np.exp(-t),(U[nm,k]>t).sum()) for t in [2,4,6,8,10,12])+'  atom at 0: %.2f'%(U[nm,k]==0).mean())
        A=np.array([res[f]['par']['a'] for f in sorted(res)]); Q=np.array([res[f]['par']['q'].mean(0) for f in sorted(res)])
        lines.append('   params: median a=%s IQR %s..%s ; median q=%s ; mode 2 in %d frames'%(np.round(np.median(A,0),2).tolist(),np.round(np.percentile(A,25,0),2).tolist(),np.round(np.percentile(A,75,0),2).tolist(),np.round(np.median(Q,0),2).tolist(),sum(res[f]['par'].get('mode',1)==2 for f in res)))
    return '\n'.join(lines),pred,lab
def fit_all(cache,run,over,prior,band_q=None,stages=2,quiet=False,unit='cand',**kw):
    C=pickle.load(open('work/r2/cache/%s.pkl'%cache,'rb')); P=dict(C['P']); P.update(over); res={}
    for f,O in C['objs'].items(): res[f]=(m3.fit_cand(O,P,prior,band_q,stages,**kw) if unit=='cand' else m3.fit(O,P,prior,band_q,stages))
    os.makedirs('work/r2/runs/'+run,exist_ok=True)
    txt,pred,lab=evaluate(res)
    np.savez('work/r2/runs/%s/dev.npz'%run,**pred,**{f+'_thr':np.array(0.0) for f in pred})
    pickle.dump(dict(P=P,res=res,lab=lab),open('work/r2/runs/%s/fit.pkl'%run,'wb')); open('work/r2/runs/%s/report.txt'%run,'w').write(txt+'\n')
    if not quiet: print(txt)
    return res
if __name__=='__main__':
    cmd=sys.argv[1]; args=sys.argv[2:]; over={}; prior=None; pos=[]; i=0
    while i<len(args):
        a=args[i]
        if a=='--prior': prior=pickle.load(open(args[i+1],'rb')); i+=1
        elif '=' in a: k,v=a.split('=',1); over[k]=json.loads(v)
        else: pos.append(a)
        i+=1
    if cmd=='build': build(pos[0],int(pos[1]) if len(pos)>1 else 5,over)
    else:
        kw={k[1:]:over.pop(k) for k in list(over) if k.startswith('_')}
        fit_all(pos[0],pos[1],over,prior,band_q=None,**kw)
