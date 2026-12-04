# E_const_bfallback.py (evidence referee): the b fallback ratio 1.25 (particles.score: b = 1.25 x b of the finer octave when N < 30),
# said to come from mcmiss.txt. Recompute the tail scale b per cell with particles.tail_fit from the cached grains, separating cells
# fitted directly (N >= 30) from cells that received the fallback, and the ratio b(k)/b(k-1) between octaves. Reads only; prints.
import sys, numpy as np
LAB = '/lab'
sys.path.insert(0, '/tmp/reviewE/constants/run/operators/final')
from particles import tail_fit, score, TL
from detect import C
W = [f'w{i:02d}' for i in range(1, 39)]; IM = ['CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior']
Bd = np.full((152, 4, 3), np.nan); Nn = np.zeros((152, 4, 3), int); Bf = np.full((152, 4, 3), np.nan); painted = np.zeros(152, bool); n = 0
for w in W:
    for im in IM:
        o = np.load(f'{LAB}/work/gr7/{w}_{im}.npz')['o']; painted[n] = (np.load(f'{LAB}/data/{w}/{im}_target.npz')['mc_mask'] > 0).any()
        _, fits = score(o)
        for k in range(4):
            for j, L in enumerate(TL):
                N, b = tail_fit(o[o[:, C['oct']] == k, C[L]]); Nn[n, k, j] = N; Bd[n, k, j] = b; Bf[n, k, j] = fits[(k, L)][1]
        n += 1
print('cells with N < 30 (fallback used), per octave x length (of 152 images):'); print((Nn < 30).sum(0))
print('median b over images, operator values (fallback included), painted images only (= mcmiss.txt):'); print(np.round(np.median(Bf[painted], 0), 2))
print('median b over images, directly fitted cells only (N >= 30), all images:'); print(np.round(np.nanmedian(Bd, 0), 2))
r = Bd[:, 1:, :]/Bd[:, :-1, :]
print('ratio b(k)/b(k-1), both cells fitted directly: median per (k, L):'); print(np.round(np.nanmedian(r, 0), 2))
print('   pooled median %.2f, quartiles %.2f %.2f, n %d' % (np.nanmedian(r), *np.nanpercentile(r, [25, 75]), np.isfinite(r).sum()))
rm = np.median(Bf[painted], 0); rr = rm[1:]/rm[:-1]
print('ratio of the mcmiss.txt medians between octaves:', np.round(rr, 2), 'median %.2f' % np.median(rr))
# where the fallback applies (coarse octaves, small images): ratio there, from images where it could be measured at that octave
for k in (2, 3):
    for j in range(3):
        s = np.isfinite(r[:, k-1, j]); print(f'   octave {k} {TL[j]}: fallback in {int((Nn[:, k, j] < 30).sum())} images; direct ratio median {np.nanmedian(r[:, k-1, j]):.2f} over {s.sum()} images')
