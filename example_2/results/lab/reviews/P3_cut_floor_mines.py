"""The same floor against PHYSICAL MINES (lab's repaired layout): targets = the boxes plus, for every site in view without a box
(registered frames; centre >= half an AT size inside), a square of half-side 0.6*rel_size*scale at its projected place (rel 0.35 for the two probable sites).
Registered frames only. Errors at threshold 0, best global threshold, oracle threshold per frame."""
import numpy as np, os, sys, pickle
sys.path.insert(0,'/lab/reviews')
from P3_view import match
Lb='/lab'
L=pickle.load(open(f'{Lb}/work/r3/layout/layouts.pkl','rb'))
sites=dict(L['sites']); 
for k,p in L['probable'].items(): sites[k]=dict(sess='morning',map_xy=p['map_xy'],rel_size=0.35,boxed_frames=[])
grid=np.arange(-6,6.01,0.25); EB=[];EM=[];names=[]
for f,fr in sorted(L['frames'].items()):
    if not fr['registered']: continue
    boxes=np.array(fr['boxes']).reshape(-1,4); a,c=fr['G']; sc=float(fr['scale']); extra=[]
    for sid,s in sites.items():
        if s['sess']!=fr['sess'] or f in s['boxed_frames']: continue
        z=(complex(*s['map_xy'])-c)/a; x,y=z.real,z.imag
        if not (0.5*sc<=x<=639-0.5*sc and 0.5*sc<=y<=511-0.5*sc): continue
        # skip if inside an existing box (displaced box of the same mine)
        if any(b[0]-2<=y<=b[2]+2 and b[1]-2<=x<=b[3]+2 for b in boxes): continue
        h=max(3,0.6*s['rel_size']*sc); extra.append([y-h,x-h,y+h,x+h])
    allb=np.vstack([boxes,np.array(extra).reshape(-1,4)]) if extra else boxes
    M=np.load(f'{Lb}/organiser_runs/round_3/outputs/{f}.npz')['mines']
    def e(B,t):
        ans=M[M[:,2]>=t]; fo,us=match(B,ans); return int((fo<0).sum()),int((us<0).sum())
    EB.append([e(boxes,t) for t in grid]); EM.append([e(allb,t) for t in grid]); names.append((f,len(boxes),len(extra)))
EB=np.array(EB);EM=np.array(EM); i0=int(np.argmin(np.abs(grid)))
print('registered frames',len(names),'boxes',sum(n[1] for n in names),'unboxed mine views added',sum(n[2] for n in names))
for nm,E in (('targets = boxes',EB),('targets = physical mines',EM)):
    tot=E.sum(2); g=tot.sum(0); ig=int(g.argmin()); ib=tot.argmin(1); best=E[np.arange(len(E)),ib]
    print('%-26s threshold 0: missed %d, on no target %d (sum %d) | best global %.2f: %d, %d (sum %d) | oracle per frame: %d, %d (sum %d) | frames error-free at 0: %d, oracle: %d'%(
        nm,*E[:,i0].sum(0),tot[:,i0].sum(),grid[ig],*E[:,ig].sum(0),g[ig],*best.sum(0),best.sum(),int((tot[:,i0]==0).sum()),int((tot.min(1)==0).sum())))
    print('   oracle per-frame threshold: sd %.2f, 10/50/90%% %s'%(grid[ib].std(),np.percentile(grid[ib],[10,50,90])))
