# octpaint.py : which particles are calcium, by size class and score band, as the paint tells it.
# For the alive particles of the final pipeline (zone d>=6 mm), counts inside the paint (dilated 4 px) and outside,
# for fine (octaves 0-1, thinner than 0.7 mm) and coarse (octaves 2-3) particles, per band of S. All 152 images.
import sys, pickle, numpy as np
from scipy import ndimage as ndi
sys.path.insert(0,'operators/final')
from detect import C
SA=pickle.load(open('work/gr7_SA_Ksig.pkl','rb')); IM=['CC_recent','MLO_recent','CC_prior','MLO_prior']; WOMEN=[f'w{i:02d}' for i in range(1,39)]
B=[-3,-1.5,0,1.5,2.48,4,6,9,99]; cnt=np.zeros((2,len(B)-1,2),int); npaint=0
for w in WOMEN:
    for im in IM:
        z=np.load(f'work/gr7/{w}_{im}.npz'); o=z['o']; S,al=SA[(w,im)]
        g=al&(S>=-3)&(o[:,C['dskin']]>=6.0); o=o[g]; S=S[g]
        mk=np.load(f'data/{w}/{im}_target.npz')['mc_mask']>0
        if mk.any(): npaint+=1; mk=ndi.binary_dilation(mk,iterations=4)
        inp=mk[np.clip(np.round(o[:,0]).astype(int),0,mk.shape[0]-1),np.clip(np.round(o[:,1]).astype(int),0,mk.shape[1]-1)]
        cl=(o[:,2]>=2).astype(int); b=np.digitize(S,B)-1
        np.add.at(cnt,(cl,b,inp.astype(int)),1)
print('images with paint:',npaint,'of 152')
print('band of S        fine: out   in  frac |  coarse: out   in  frac')
for j in range(len(B)-1):
    f=cnt[0,j]; c=cnt[1,j]; print(f'[{B[j]:5.2f},{B[j+1]:5.2f})   {f[0]:6d} {f[1]:5d} {f[1]/max(f.sum(),1):5.3f} |  {c[0]:6d} {c[1]:5d} {c[1]/max(c.sum(),1):5.3f}')
# size-class prior: delta such that a coarse particle of score S is as often calcium as a fine particle of score S - delta.
# bands with S < 6; Mantel-Haenszel common odds ratio (fine vs coarse) and weighted least-squares slope of the fine log-odds in S.
nb=6; a=cnt[0,:nb,1].astype(float); b=cnt[0,:nb,0].astype(float); c=cnt[1,:nb,1].astype(float); d=cnt[1,:nb,0].astype(float); n=a+b+c+d
OR=(a*d/n).sum()/(b*c/n).sum()
x=np.array([(B[j]+B[j+1])/2 for j in range(nb)]); y=np.log(a/b); wt=1/(1/a+1/b)
xm=(wt*x).sum()/wt.sum(); ym=(wt*y).sum()/wt.sum(); slope=(wt*(x-xm)*(y-ym)).sum()/(wt*(x-xm)**2).sum()
print('Mantel-Haenszel odds ratio fine/coarse (S<6): %.2f  ln = %.2f | slope of fine log-odds per unit S: %.3f | delta = %.2f'%(OR,np.log(OR),slope,np.log(OR)/slope))
for nm,sel in (('recent women-halves: odd',1),('even',0)): pass
