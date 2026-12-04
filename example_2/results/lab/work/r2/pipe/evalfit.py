"""offline evaluation of the object mixture on cached object tables.
python3 evalfit.py CACHE RUNNAME [k=v ...] [--prior FILE] [--nomodes]
writes work/r2/runs/RUNNAME/dev.npz (predictions), work/r2/runs/RUNNAME/fit.pkl (per-frame params), prints tables."""
import os, sys, json, pickle, numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,'work/lib'); import m2, evalmines
def session(f): n=int(f[1:]); return 'morning' if n<=75 else ('noon' if n<=158 else 'afternoon')
def run(cache, name, over=None, prior=None, modes=True, quiet=False, fitkw=None, stage2=True):
    C=pickle.load(open('work/r2/cache/%s.pkl'%cache,'rb')); objs=C['objs']; P=dict(m2.P2); P.update(over or {})
    os.makedirs('work/r2/runs/'+name,exist_ok=True); pred={}; fits={}
    for f,O in objs.items():
        L,par=(m2.fit_two_stage(O,P,prior,**(fitkw or {})) if stage2 else (m2.fit_modes if modes else m2.fit)(O,P,prior,**(fitkw or {})))
        pred[f]=np.column_stack([O['y'],O['x'],L]); fits[f]=dict(par,L=L)
    np.savez('work/r2/runs/%s/dev.npz'%name,**pred,**{f+'_thr':np.array(0.0) for f in pred})
    pickle.dump(dict(P=P,fits={f:{k:v for k,v in p.items() if k!='info'} for f,p in fits.items()}),open('work/r2/runs/%s/fit.pkl'%name,'wb'))
    out=report(objs,pred,fits,P)
    open('work/r2/runs/%s/report.txt'%name,'w').write(out)
    if not quiet: print(out)
    return pred,fits
def report(objs,pred,fits,P,thr=0.0):
    lines=[]; tot={}; rows=[]
    for f in sorted(pred):
        t=np.load('data/%s/frame_target.npz'%f,allow_pickle=True); c=evalmines.count(pred[f],thr,t['boxes'],t['classes'])
        s=session(f); a=tot.setdefault(s,[0,0,0]); a[0]+=c['ap_miss']; a[1]+=c['at_miss']; a[2]+=c['fa']
        rows.append((f,len(t['boxes']),int(c['taken'].sum()),c['fa']))
    T=np.sum(list(tot.values()),0)
    # answers on no box by category
    sys.path.insert(0,'work/r2/layout'); import layout_tools as lt
    cat=dict(dup_in_box=0,site_unboxed=0,site_boxed=0,off_layout=0,unregistered=0)
    for f in sorted(pred):
        t=np.load('data/%s/frame_target.npz'%f,allow_pickle=True); Bx=t['boxes'].astype(float); c=evalmines.count(pred[f],thr,Bx,t['classes'])
        fa=c['kept'][c['assign']<0]
        if not len(fa): continue
        ins=np.zeros(len(fa),bool)
        for b in Bx: ins|=(fa[:,0]>=b[0]-2)&(fa[:,0]<=b[2]+2)&(fa[:,1]>=b[1]-2)&(fa[:,1]<=b[3]+2)
        cat['dup_in_box']+=int(ins.sum()); rest=fa[~ins]
        if not len(rest): continue
        if not lt.registered(f): cat['unregistered']+=len(rest); continue
        cl=lt.classify_points(f,rest[:,:2])
        cat['site_unboxed']+=int(((cl['site']>=0)&~cl['boxed']).sum()); cat['site_boxed']+=int(((cl['site']>=0)&cl['boxed']).sum()); cat['off_layout']+=int((cl['site']<0).sum())
    lines.append('TRIPLE  %d / %d / %d   (equal-cost %d)   '%(T[0],T[1],T[2],T.sum())+'  '.join('%s %d/%d/%d'%(s[:4],*tot[s]) for s in ['morning','noon','afternoon']))
    lines.append('answers on no box: '+str(cat))
    # modes / degenerate
    deg=[f for f,p in fits.items() if (p['L']>=thr).sum()==0]
    a1=[f for f,p in fits.items() if (p['a']>=0.99).all()]
    lines.append('frames with no answer: %d %s ; with all a>=0.99: %d ; mode 2 taken in %d frames'%(len(deg),' '.join(deg[:12]),len(a1),sum(p.get('mode',1)==2 for p in fits.values())))
    for f in ['f0164','f0191','f0192','f0193','f0194','f0195','f0196','f0197']:
        p=fits[f]; r=[x for x in rows if x[0]==f][0]
        lines.append('   %s: boxes %d found %d fa %d | a=%s q=%s pi=%s gain %.1f (other %.1f) mode %d it %d'%(f,r[1],r[2],r[3],np.round(p['a'],2).tolist(),np.round(p['q'].mean(0),2).tolist(),np.round(p['pi'],4).tolist(),p['gain'],p.get('gain_other',np.nan),p.get('mode',1),p['iters']))
    # recall by number of boxes
    R=np.array([(r[1],r[2]) for r in rows])
    lines.append('recall by boxes in frame: '+'; '.join('%d-%d: %.2f'%(lo,hi,R[(R[:,0]>=lo)&(R[:,0]<=hi),1].sum()/max(R[(R[:,0]>=lo)&(R[:,0]<=hi),0].sum(),1)) for lo,hi in [(1,3),(4,5),(6,8),(9,99)]))
    # calibration of the background evidence on objects outside all boxes
    U=np.concatenate([fits[f]['U'] for f in sorted(fits)]); bg=np.concatenate([objs[f]['box']<0 for f in sorted(fits)]); band=np.concatenate([objs[f]['band'] for f in sorted(fits)])
    lines.append('background objects (outside boxes) n=%d: observed/nominal P(u>t)'%bg.sum())
    for k in range(U.shape[1]):
        for b in [None,0,1,2,3]:
            m=bg if b is None else bg&(band==b)
            lines.append('   stat %d band %s: '%(k,'all' if b is None else b)+'  '.join('t=%d: %.2f (%d)'%(t,(U[m,k]>t).mean()/np.exp(-t),(U[m,k]>t).sum()) for t in [1,2,4,6,8,10,12]))
    # reliability
    Lall=np.concatenate([pred[f][:,2] for f in sorted(pred)]); isb=~bg; p=1/(1+np.exp(-np.clip(Lall,-50,50)))
    # one object per box counts as target: mark the best object of each box
    best=np.zeros(len(Lall),bool); off=0
    for f in sorted(pred):
        O=objs[f]; L=pred[f][:,2]
        for i in np.unique(O['box'][O['box']>=0]):
            j=np.nonzero(O['box']==i)[0]; best[off+j[np.argmax(L[j])]]=True
        off+=len(L)
    lines.append('reliability (object is the best object of a box): '+'  '.join('[%.2f,%.2f): n=%d post=%.2f freq=%.2f'%(lo,hi,((p>=lo)&(p<hi)).sum(),p[(p>=lo)&(p<hi)].mean() if ((p>=lo)&(p<hi)).any() else 0,best[(p>=lo)&(p<hi)].mean() if ((p>=lo)&(p<hi)).any() else 0) for lo,hi in [(0.05,0.2),(0.2,0.4),(0.4,0.6),(0.6,0.8),(0.8,0.95),(0.95,0.99),(0.99,1.01)]))
    A=np.array([fits[f]['a'] for f in sorted(fits)]); Q=np.array([fits[f]['q'].mean(0) for f in sorted(fits)])
    lines.append('params: median a=%s (IQR %s..%s)  median q=%s'%(np.round(np.median(A,0),2).tolist(),np.round(np.percentile(A,25,0),2).tolist(),np.round(np.percentile(A,75,0),2).tolist(),np.round(np.median(Q,0),2).tolist()))
    return '\n'.join(lines)
if __name__=='__main__':
    cache,name=sys.argv[1:3]; over={}; prior=None; modes=True; stage2=True
    i=3
    while i<len(sys.argv):
        a=sys.argv[i]
        if a=='--prior': prior=pickle.load(open(sys.argv[i+1],'rb')); i+=1
        elif a=='--nomodes': modes=False
        elif a=='--onestage': stage2=False
        else: k,v=a.split('='); over[k]=json.loads(v)
        i+=1
    run(cache,name,over,prior,modes,stage2=stage2)
