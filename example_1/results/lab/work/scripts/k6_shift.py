# k6_shift.py [grtag=b3] : K6, is the tail scale b of a cell the same population on recent and on prior images? ln b per image and cell
# (octaves 0-1), recent minus prior of the same woman and view (paired), and the cell medians over the recent, the prior and all 152 images.
import sys, pickle, numpy as np
sys.path.insert(0, 'work/scripts')
from objlib import *
tag = sys.argv[1] if len(sys.argv) > 1 else 'b3'; TL = particles.TL
LB = {}; NN = {}
for w in WOMEN:
    G = pickle.load(open(f'work/r2/gr_{tag}/{w}.pkl', 'rb'))
    for im in IM:
        gr = G[im][0]
        for k in range(2):
            ok = gr[:, C['oct']] == k
            for j, L in enumerate(TL):
                v = gr[ok, C[L]]; e = v[v >= 4.0]-4.0; LB[(w, im, k, j)] = np.log(np.median(e)/np.log(2)); NN[(w, im, k, j)] = len(e)
print('cell | median b: prior, recent, all | paired difference ln b recent - prior: median, mean, sd, mean/se | tau on all 152 images')
for k in range(2):
    for j in range(3):
        p = np.array([LB[(w, v+'_prior', k, j)] for w in WOMEN for v in ('CC', 'MLO')]); r = np.array([LB[(w, v+'_recent', k, j)] for w in WOMEN for v in ('CC', 'MLO')])
        n = np.array([NN[(w, im, k, j)] for w in WOMEN for im in IM]); a = np.r_[p, r]; d = r-p
        sd = 1.4826*np.median(np.abs(a-np.median(a))); samp = np.sqrt(np.mean(1.44**2/n)); tau = np.sqrt(max(sd*sd-samp*samp, 0))
        print('(%d, %s) | %.3f, %.3f, %.3f | %+.3f, %+.3f, %.3f, %+.1f | %.3f' % (k, TL[j], np.exp(np.median(p)), np.exp(np.median(r)), np.exp(np.median(a)), np.median(d), d.mean(), d.std(), d.mean()/(d.std()/np.sqrt(len(d))), tau))
