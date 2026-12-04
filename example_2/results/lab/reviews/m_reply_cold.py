"""Reviewer M (reply 1): check of S's 'extent' claim for the noon metal AP mines. Signed thermal contrast (lab scalar) of the disc
of radius c*r against an annulus, at the box centre, as a one-sided (cold) tail probability in the frame's own field of the same
quantity. Geometries: lab (disc r, annulus 1.3-2 r) and S (disc 2r, annulus 2.6-4 r).  usage: python3 reviews/m_reply_cold.py"""
import sys, csv, importlib.util, numpy as np
sys.dont_write_bytecode=True
spec=importlib.util.spec_from_file_location('fm_c','operators/final/model.py'); m=importlib.util.module_from_spec(spec); sys.modules['fm_c']=m; spec.loader.exec_module(m)
T=[r for r in csv.DictReader(open('work/tables/targets_final3.tsv'),delimiter='\t') if r['time']=='noon' and r['class']=='ap_metal']
res=[]
for f in sorted(set(r['frame'] for r in T)):
    lw=np.load('data/%s/lwir.npy'%f); tau=m.thermal_scalar(lw); H,W=tau.shape
    for r in [x for x in T if x['frame']==f]:
        y,x,rad=int(r['y']),int(r['x']),max(float(r['radius_px']),2.0); out=[]
        for (d,a0,a1) in [(1.0,1.3,2.0),(2.0,2.6,4.0)]:
            cv=m.Conv((H,W),int(a1*rad)+6); F=cv.fft(tau); R0=d*rad; A0=a0*rad; A1=a1*rad
            K=cv.corr(F,('rd',R0),lambda yy,xx,rr: rr<=R0,True)-cv.corr(F,('ra',A0,A1),lambda yy,xx,rr:(rr>A0)&(rr<=A1),True)
            # most negative value within 3 px of the box centre (registration), against the field of the same local minimum
            from scipy import ndimage as ndi
            Km=ndi.minimum_filter(K,7); v=Km[min(max(y,0),H-1),min(max(x,0),W-1)]; out.append((Km<=v).mean())
        res.append((r['found'],out[0],out[1]))
R=np.array(res,float); miss=R[:,0]==0
for nm,s in [('all noon AP metal',np.ones(len(R),bool)),('missed',miss),('found',~miss)]:
    print('%-18s n=%2d | cold-side p<0.01: lab geometry %.2f, disc 2r vs 2.6-4r %.2f | p<0.05: %.2f, %.2f | median p: %.3f, %.3f'%(nm,s.sum(),(R[s,1]<0.01).mean(),(R[s,2]<0.01).mean(),(R[s,1]<0.05).mean(),(R[s,2]<0.05).mean(),np.median(R[s,1]),np.median(R[s,2])))
