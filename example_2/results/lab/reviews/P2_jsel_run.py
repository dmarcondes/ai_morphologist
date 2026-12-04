"""Run the lab's model (operators/final/model.py, unmodified) under its own built-but-switched-off options, per frame:
 variants: s0 = final (orders sum, one-phase), s1 = orders sum + two-phase colours FORCED, c0 = orders cov, c1 = cov + two-phase forced.
Saves out rows (y,x,L), L_sensor, the objective J of the kept fit and its parameters -> /tmp/p2/jsel/<fid>_<variant>.npz"""
import sys, os, numpy as np
sys.path.insert(0,'reviews'); import P2_thermal_common as C
m=C.model()
V={'s0':dict(), 's1':dict(eta_two=1e-9), 'c0':dict(orders='cov'), 'c1':dict(orders='cov',eta_two=1e-9)}
for fid in sys.argv[1:]:
    rgb,lw,boxes,cls,meta=C.load(fid)
    for v,ch in V.items():
        p=f'/tmp/p2/jsel/{fid}_{v}.npz'
        if os.path.exists(p): continue
        P=dict(m.PARAMS); P.update(ch)
        out,D=m.detect(rgb,lw,P,return_all=True)
        two=m.two_phases(rgb,P) is not None if P.get('eta_two') else False
        np.savez(p,out=out,Ls=D['L_sensor'],J=D['par']['J'],lam=D['par']['lam'],a=D['par']['a'],q=D['par']['q'],two=two,n=len(D['U']))
