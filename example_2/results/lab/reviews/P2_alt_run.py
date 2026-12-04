"""Two-illuminant colours as an ALTERNATIVE visible signature (no gate, no switch), with the lab's unmodified functions:
fields = {V (one-phase), V2 (two-phase colours forced), Th}, groups [[V, V2], [Th]]; everything after as model.detect.
variants: 's' (orders sum) and 'c' (orders cov).  -> /tmp/p2/alt/<fid>_<variant>.npz (out rows y,x,L)"""
import sys, os, numpy as np
sys.path.insert(0,'reviews'); import P2_thermal_common as C
m=C.model()
def detect_alt(rgb,lw,P):
    f1=m.statistics(rgb,lw,P); P2=dict(P); P2['eta_two']=1e-9; f2=m.statistics(rgb,lw,P2)
    fields={'V':f1['V'],'V2':f2['V'],'Th':f1['Th']}; names=list(fields); K=3; groups=[['V','V2'],['Th']]
    T=m.peak_table(fields,P); T=T[np.lexsort((-T[:,2],-m._own_strength(T,K,P)))]
    U=m.evidences(T,K,groups,names,P); band=T[:,4].astype(int); Lc,par=m.mixture(U,band,P)
    ob,founder=m.objects(T[:,:3],Lc,P['link'],T[:,3]); L,d0=m.spacing(ob[:,0],ob[:,1],ob[:,2],rgb.shape[:2],P['layout'])
    o=np.argsort(-L); return np.column_stack([ob[o,0],ob[o,1],L[o]]), ob[o,2]
for fid in sys.argv[1:]:
    rgb,lw,boxes,cls,meta=C.load(fid)
    for v,ch in (('s',{}),('c',{'orders':'cov'})):
        p=f'/tmp/p2/alt/{fid}_{v}.npz'
        if os.path.exists(p): continue
        P=dict(m.PARAMS); P.update(ch); out,Ls=detect_alt(rgb,lw,P); np.savez(p,out=out,Ls=Ls)
