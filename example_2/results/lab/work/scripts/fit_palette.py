# Fit the thermal display palette as a curve in RGB from locally flat lwir pixels, separately for the
# two rendering variants seen in January (A: f0001-f0158, G floor 0; B: f0159-f0217, G floor ~10).
import numpy as np, glob
from scipy import ndimage as ndi
rng=np.random.default_rng(0)
def sample(ids):
    S=[]
    for i in ids:
        lw=np.load('data/f%04d/lwir.npy'%i).astype(float)
        r=sum(ndi.maximum_filter(lw[...,c],3)-ndi.minimum_filter(lw[...,c],3) for c in range(3))
        P=lw[r<=9]
        if len(P)>4000: P=P[rng.choice(len(P),4000,replace=False)]
        S.append(P)
    return np.concatenate(S)
def project(P,C):
    seg=C[1:]-C[:-1]; L=np.linalg.norm(seg,axis=1); cum=np.concatenate([[0],np.cumsum(L)])
    best=np.full(len(P),np.inf); tb=np.zeros(len(P))
    for i in range(len(seg)):
        if L[i]<1e-9: continue
        a=np.clip(((P-C[i])@seg[i])/L[i]**2,0,1)
        d=np.linalg.norm(P-(C[i]+a[:,None]*seg[i]),axis=1)
        m=d<best; best[m]=d[m]; tb[m]=cum[i]+a[m]*L[i]
    return tb,best
def fit(S,name):
    R,G,B=S.T
    t=R+G+np.where(G>128,0.5*B,0)
    for it in range(6):
        edges=np.linspace(t.min(),t.max(),81); C=[]
        for a,b in zip(edges[:-1],edges[1:]):
            m=(t>=a)&(t<=b)
            if m.sum()>=15: C.append(np.median(S[m],0))
        C=np.array(C); t,d=project(S,C)
    print(name,len(S),len(C),'resid median %.2f p90 %.2f p99 %.2f len %.0f'%(np.median(d),np.percentile(d,90),np.percentile(d,99),t.max()))
    print(' ends',np.round(C[0]),np.round(C[-1]))
    return C
CA=fit(sample(range(1,159)),'A'); CB=fit(sample(range(159,218)),'B')
np.save('work/palette_A.npy',CA); np.save('work/palette_B.npy',CB)
def at(C,frac):
    seg=np.linalg.norm(np.diff(C,axis=0),axis=1); cum=np.concatenate([[0],np.cumsum(seg)])
    return np.array([np.interp(frac*cum[-1],cum,C[:,k]) for k in range(3)]).T
print('A knots'); print(np.round(CA[::8]).astype(int).tolist())
print('B knots'); print(np.round(CB[::8]).astype(int).tolist())
# is B an affine image of A? fit per-channel affine using extreme values
for k,n in enumerate('RGB'): print(n,'A range',CA[:,k].min().round(),CA[:,k].max().round(),'B range',CB[:,k].min().round(),CB[:,k].max().round())
