"""first-order (edge) vs second-order (line: rim, groove) orientation fields for the ring statistic"""
import numpy as np, importlib.util, sys
from scipy import ndimage as ndi
spec=importlib.util.spec_from_file_location('final_model_f6','operators/round1/model.py'); m=importlib.util.module_from_spec(spec); sys.modules['final_model_f6']=m; spec.loader.exec_module(m)
from feat import RADII
def hess_field(chans,sigma,w_cap=5.0):
    Sxx=Syy=Sxy=0
    for c in chans:
        hxx=ndi.gaussian_filter(c,sigma,order=(0,2)); hyy=ndi.gaussian_filter(c,sigma,order=(2,0)); hxy=ndi.gaussian_filter(c,sigma,order=(1,1))
        # H^2 = [[hxx^2+hxy^2, hxy(hxx+hyy)],[.,hyy^2+hxy^2]]
        Sxx=Sxx+hxx*hxx+hxy*hxy; Syy=Syy+hyy*hyy+hxy*hxy; Sxy=Sxy+hxy*(hxx+hyy)
    tr=Sxx+Syy; nrm=np.sqrt((Sxx-Syy)**2+4*Sxy**2)+1e-12
    w=np.minimum(-np.log(1-m.rank01(tr)+1e-6),w_cap)
    return ((Sxx-Syy)/nrm*w).astype(np.float32),(2*Sxy/nrm*w).astype(np.float32)
def fields(rgb,lwir=None,radii=RADII):
    H,W=rgb.shape[:2]; cv=m.Conv((H,W),int(2.5*radii.max())+4); Y=m.whiten(rgb); ch=[Y[...,c] for c in range(3)]
    e1,e2=m.orientation_field(ch,1.0,5.0); h1,h2=hess_field(ch,1.0)
    FE=(cv.fft(e1),cv.fft(e2)); FH=(cv.fft(h1),cv.fft(h2)); FS=(cv.fft(e1+h1),cv.fft(e2+h2))
    out={'A':[],'H':[],'AH':[]}
    for r in radii:
        out['A'].append(m.ring_alignment(cv,FE[0],FE[1],r,0.75)); out['H'].append(m.ring_alignment(cv,FH[0],FH[1],r,0.75)); out['AH'].append(m.ring_alignment(cv,FS[0],FS[1],r,0.75))
    return {k:np.stack(v).astype(np.float32) for k,v in out.items()}
