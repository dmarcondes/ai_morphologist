# calib7.py : calibration of the grain score on the tables of the final detector (work/gr7).
# (1) per cell (octave, length): number of grains with -ln NFA_cell >= 0 (model: 1 per cell), median and mean over images;
# (2) grains with S >= 0 and S >= ln 12 per image (model: <= 12 and <= 1 from the null), for the women without paint and all;
# (3) the tail: per cell, the ratio (number of grains with excess >= 2 b ln 2) / (number with excess >= b ln 2), model 1/2
#     (b ln 2 = median excess, so the second ratio tests the exponential shape beyond the median, where the score is used).
import sys, numpy as np
sys.path.insert(0,'operators/final')
from detect import C, N_OCT; from particles import score, tail_fit, TL, T0
IM=['CC_recent','MLO_recent','CC_prior','MLO_prior']; WOMEN=[f'w{i:02d}' for i in range(1,39)]
CLEAN=[w for w in WOMEN if all(np.load(f'data/{w}/{im}_target.npz')['mc_mask'].sum()==0 for im in IM)]
cell=[]; n0=[]; n1=[]; cl=[]; ratio=[]; ratio4=[]
for w in WOMEN:
    for im in IM:
        o=np.load(f'work/gr7/{w}_{im}.npz')['o']; S,fits=score(o); row=[]; rr=[]; r4=[]
        for k in range(N_OCT):
            ok=o[:,C['oct']]==k
            for L in TL:
                N,b=fits[(k,L)]; e=o[ok,C[L]]-T0; row.append(int(((e/b-np.log(N))>=0).sum()))
                m=b*np.log(2); rr.append((e>=2*m).sum()/max((e>=m).sum(),1)); r4.append((e>=3*m).sum()/max((e>=2*m).sum(),1))
        cell.append(row); ratio.append(rr); ratio4.append(r4); n0.append(int((S>=0).sum())); n1.append(int((S>=np.log(12)).sum())); cl.append(w in CLEAN)
cell=np.array(cell); ratio=np.array(ratio); ratio4=np.array(ratio4); n0=np.array(n0); n1=np.array(n1); cl=np.array(cl)
print('women without paint:',CLEAN)
print('cells: octave x length; grains with -ln NFA_cell >= 0 per image: median',np.median(cell,0).astype(int).tolist(),'mean',np.round(cell.mean(0),1).tolist())
print('grains with S >= 0 per image: women without paint mean %.1f median %.0f | all images mean %.1f median %.0f'%(n0[cl].mean(),np.median(n0[cl]),n0.mean(),np.median(n0)))
print('grains with S >= ln 12 per image: women without paint mean %.1f median %.0f | all images mean %.1f median %.0f'%(n1[cl].mean(),np.median(n1[cl]),n1.mean(),np.median(n1)))
print('tail ratio N(e>=2m)/N(e>=m) (model 0.5): median over images per cell',np.round(np.median(ratio,0),2).tolist())
print('tail ratio N(e>=3m)/N(e>=2m) (model 0.5): median over images per cell',np.round(np.median(ratio4,0),2).tolist())
