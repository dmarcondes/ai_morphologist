"""Calibration tables of a candidate-level run (commitment C1), against the session layouts.
python3 calib3.py CACHE RUN -> work/r2/tables/calib_RUN.txt
(1) own-peaks table (referee M): for the candidates that are peaks of statistic g's first member in band b and are
    NOT mines (outside every box, off every layout site, registered frames): observed / nominal P(u_g > t);
(2) the same on all non-mine candidates of the band (the population the mixture is fitted on);
(3) joint tail of the two evidences on non-mine candidates;
(4) answers made by one sensor alone, per session: on a box / on an unboxed physical mine / non-mine;
(5) modes and parameters per frame; the frames f0164, f0191-f0197."""
import sys, pickle, numpy as np
sys.path.insert(0,'work/r2/pipe'); sys.path.insert(0,'work/r2/layout'); import layout_tools as lt
cache,run=sys.argv[1:3]
C=pickle.load(open('work/r2/cache/%s.pkl'%cache,'rb'))['objs']; D=pickle.load(open('work/r2/runs/%s/fit.pkl'%run,'rb')); res=D['res']; lab=D['lab']
def session(f): n=int(f[1:]); return 'morning' if n<=75 else ('noon' if n<=158 else 'afternoon')
U=[];K=[];Bd=[];NM=[]
for f in sorted(res):
    if not lt.registered(f): continue
    T=C[f]['pk']; u=res[f]['cand']['U']; B=np.load('data/%s/frame_target.npz'%f,allow_pickle=True)['boxes']
    y,x=T[:,0],T[:,1]; inb=np.zeros(len(T),bool)
    for b in B: inb|=(y>=b[0]-6)&(y<=b[2]+6)&(x>=b[1]-6)&(x<=b[3]+6)
    cl=lt.classify_points(f,T[:,:2],tol_at=0.75); nm=(~inb)&(cl['site']<0)
    U.append(u); K.append(T[:,3]); Bd.append(T[:,4]); NM.append(nm)
U=np.concatenate(U); K=np.concatenate(K).astype(int); Bd=np.concatenate(Bd).astype(int); NM=np.concatenate(NM); out=[]
G=U.shape[1]; ts=[2,4,6,8,10,12]
out.append('(1) own peaks, non-mine candidates: observed/nominal P(u>t) (count observed)')
for g in range(G):
    for b in [None,0,1,2,3]:
        m=NM&(K==g) if b is None else NM&(K==g)&(Bd==b)
        out.append('   evidence %d, band %s, n=%d: '%(g,'all' if b is None else b,m.sum())+'  '.join('t=%d: %.2f (%d)'%(t,(U[m,g]>t).mean()/np.exp(-t),(U[m,g]>t).sum()) for t in ts))
out.append('(2) all non-mine candidates of the band (population of the fit): observed/nominal, and share at u=0')
for g in range(G):
    for b in [None,0,1,2,3]:
        m=NM if b is None else NM&(Bd==b)
        out.append('   evidence %d, band %s, n=%d: '%(g,'all' if b is None else b,m.sum())+'  '.join('t=%d: %.2f'%(t,(U[m,g]>t).mean()/np.exp(-t)) for t in ts)+'  u=0: %.2f  mean u: %.2f'%((U[m,g]==0).mean(),U[m,g].mean()))
out.append('(3) joint tail on non-mine candidates: P(u0>s,u1>t)/(P P) [count]')
for s in [2,3,4,6]: out.append('   s=%d: '%s+'  '.join('t=%d: %.2f [%d]'%(t,((U[NM,0]>s)&(U[NM,1]>t)).mean()/max((U[NM,0]>s).mean()*(U[NM,1]>t).mean(),1e-12),((U[NM,0]>s)&(U[NM,1]>t)).sum()) for t in [2,3,4,6]))
out.append('(4) answers (objects with L>=0) by sensor, per session: target / unboxed physical mine / non-mine / unknown')
for name,cond in [('visible-made (u0>=6, u1<2)',lambda u:(u[:,0]>=6)&(u[:,1]<2)),('thermal-made (u0<2, u1>=6)',lambda u:(u[:,0]<2)&(u[:,1]>=6)),('both (u0>=4, u1>=4)',lambda u:(u[:,0]>=4)&(u[:,1]>=4))]:
    for s in ['morning','noon','afternoon']:
        c=np.zeros(4,int)
        for f in res:
            if session(f)!=s: continue
            r=res[f]; m=(r['L']>=0)&cond(r['U']); l=lab[f][m]
            c+=np.array([(l==2).sum(),(l==1).sum(),(l==0).sum(),((l==-1)|(l==3)).sum()])
        out.append('   %-28s %-9s %4d / %3d / %3d / %3d'%(name,s,*c))
out.append('(5) frames by mode: mode 1 %d, mode 2 %d; frames with no answer: %d; iterations median %d max %d'%(sum(r['par'].get('mode',1)==1 for r in res.values()),sum(r['par'].get('mode',1)==2 for r in res.values()),sum((r['L']>=0).sum()==0 for r in res.values()),np.median([r['par']['iters'] for r in res.values()]),max(r['par']['iters'] for r in res.values())))
for f in ['f0164','f0191','f0192','f0193','f0194','f0195','f0196','f0197']:
    r=res[f]; B=np.load('data/%s/frame_target.npz'%f,allow_pickle=True)['boxes']
    out.append('   %s: boxes %d, targets answered %d, other answers %d | a=%s q=%s pi=%s gain %.1f / other start %.1f'%(f,len(B),((r['L']>=0)&(lab[f]==2)).sum(),((r['L']>=0)&(lab[f]!=2)).sum(),np.round(r['par']['a'],2).tolist(),np.round(r['par']['q'],2).tolist(),np.round(r['par']['pi'],4).tolist(),r['par']['gain'],r['par'].get('gain_other',np.nan)))
open('work/r2/tables/calib_%s.txt'%run,'w').write('\n'.join(out)+'\n'); print('\n'.join(out))
