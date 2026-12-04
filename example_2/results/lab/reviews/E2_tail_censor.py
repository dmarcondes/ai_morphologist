"""Does the censoring of the list law (model.py fit_law: tail = top m = ceil(max(40,0.3n))-1 values, the largest m-r,
r = ceil(0.7 m), censored) cover the mines? For every frame, statistic and band: number of peaks inside a box (+2 px)
among the censored top (m-r) values and among the uncensored rest of the tail. Usage: E2_tail_censor.py OUT f0001 f0002 ..."""
import sys, os, json, importlib.util, numpy as np
LAB='/lab'
spec=importlib.util.spec_from_file_location('m',LAB+'/operators/final/model.py'); M=importlib.util.module_from_spec(spec); spec.loader.exec_module(M)
P=M.PARAMS; out=open(sys.argv[1],'w')
for f in sys.argv[2:]:
    rgb=np.load(f'{LAB}/data/{f}/rgb.npy'); lw=np.load(f'{LAB}/data/{f}/lwir.npy')
    B=np.load(f'{LAB}/data/{f}/frame_target.npz',allow_pickle=True)['boxes'].astype(float)
    T=M.peak_table(M.statistics(rgb,lw,P),P)
    for k in range(2):
        for b in range(4):
            sel=(T[:,3]==k)&(T[:,4]==b); X=T[sel]; n=len(X)
            if n<5: continue
            o=np.argsort(-X[:,5+k]); X=X[o]
            m=int(np.ceil(max(P['tail_min'],P['tail_frac']*n)))-1; m=min(max(m,1),n-1); r=min(max(int(np.ceil(P['tail_keep']*m)),1),m); c=m-r
            y=X[:,0][:,None]; x=X[:,1][:,None]
            dy=np.maximum(np.maximum(B[:,0][None]-y,y-B[:,2][None]),0); dx=np.maximum(np.maximum(B[:,1][None]-x,x-B[:,3][None]),0)
            inb=(np.hypot(dy,dx)<=2).any(1) if len(B) else np.zeros(n,bool)
            out.write('%s\t%d\t%d\t%d\t%d\t%d\t%d\t%d\t%d\n'%(f,k,b,n,m,c,inb[:c].sum(),inb[c:m].sum(),inb[m:].sum()))
    out.flush()
