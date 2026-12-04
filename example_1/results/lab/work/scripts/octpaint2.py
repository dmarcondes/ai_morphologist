# octpaint2.py : how stable is the size-class prior delta (octpaint.py) across women? -> work/octpaint2.txt.
# Same counts as octpaint.py kept per woman; delta = ln(Mantel-Haenszel odds ratio fine/coarse, S < 6) / slope of the fine log-odds in S,
# computed on the odd women, the even women, and leaving one woman out in turn.
import sys, pickle, numpy as np
from scipy import ndimage as ndi
sys.path.insert(0, 'operators/final')
from detect import C
SA = pickle.load(open('work/gr7_SA_Ksig.pkl', 'rb')); IM = ['CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior']; W = [f'w{i:02d}' for i in range(1, 39)]
B = [-3, -1.5, 0, 1.5, 2.48, 4, 6, 9, 99]; cnt = np.zeros((len(W), 2, len(B)-1, 2), int)
for iw, w in enumerate(W):
    for im in IM:
        z = np.load(f'work/gr7/{w}_{im}.npz'); o = z['o']; S, al = SA[(w, im)]
        g = al & (S >= -3) & (o[:, C['dskin']] >= 6.0); o = o[g]; S = S[g]
        mk = np.load(f'data/{w}/{im}_target.npz')['mc_mask'] > 0
        if mk.any(): mk = ndi.binary_dilation(mk, iterations=4)
        inp = mk[np.clip(np.round(o[:, 0]).astype(int), 0, mk.shape[0]-1), np.clip(np.round(o[:, 1]).astype(int), 0, mk.shape[1]-1)]
        np.add.at(cnt[iw], ((o[:, 2] >= 2).astype(int), np.digitize(S, B)-1, inp.astype(int)), 1)


def delta(c, nb=6):
    a = c[0, :nb, 1].astype(float); b = c[0, :nb, 0].astype(float); cc = c[1, :nb, 1].astype(float); d = c[1, :nb, 0].astype(float); n = a+b+cc+d
    OR = (a*d/n).sum()/max((b*cc/n).sum(), 1e-9)
    x = np.array([(B[j]+B[j+1])/2 for j in range(nb)]); y = np.log(np.maximum(a, 0.5)/b); wt = 1/(1/np.maximum(a, 0.5)+1/b)
    xm = (wt*x).sum()/wt.sum(); ym = (wt*y).sum()/wt.sum(); slope = (wt*(x-xm)*(y-ym)).sum()/(wt*(x-xm)**2).sum()
    return OR, slope, np.log(OR)/slope


print('all women: OR %.2f slope %.3f delta %.2f' % delta(cnt.sum(0)))
odd = np.arange(len(W)) % 2 == 0
print('odd women (w01, w03, ...): OR %.2f slope %.3f delta %.2f' % delta(cnt[odd].sum(0)))
print('even women: OR %.2f slope %.3f delta %.2f' % delta(cnt[~odd].sum(0)))
loo = np.array([delta(cnt.sum(0)-cnt[i])[2] for i in range(len(W))])
print('leaving one woman out: delta min %.2f median %.2f max %.2f' % (loo.min(), np.median(loo), loo.max()))
print('coarse particles in paint with S < 6 (the numerator of the odds of the coarse class): %d' % cnt.sum(0)[1, :6, 1].sum())
