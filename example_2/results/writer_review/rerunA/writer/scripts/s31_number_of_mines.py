"""The law of the number of mines in view: the counts of sites in view of the lab's layout (registered frames,
writer/work/layout_export/frames.csv) under the exponential law of the same mean (the operator's prior) and under a Gamma law
fitted by maximum likelihood; number of boxes per frame; share of the pixels covered by the boxes."""
import numpy as np, csv, os, sys
from scipy import stats, optimize
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'lib')); from common import *
R = list(csv.DictReader(open(os.path.join(ROOT, 'writer/work/layout_export/frames.csv')))); key = [k for k in R[0] if 'sites' in k][0]
n = np.array([float(r[key]) for r in R if int(float(r['registered'])) == 1]); print('column used:', key, '| registered frames', len(n), '| mean %.3f sd %.3f min %d max %d' % (n.mean(), n.std(), n.min(), n.max()))
le = stats.expon(scale=n.mean()).logpdf(n).sum(); a, loc, sc = stats.gamma.fit(n, floc=0); lg = stats.gamma(a, scale=sc).logpdf(n).sum()
print('log-likelihood: exponential %.1f, Gamma(shape %.2f, rate %.3f) %.1f, difference %.1f nats' % (le, a, 1 / sc, lg, lg - le))
print('share of frames with at most 3 mines under the exponential law: %.2f; observed: %.2f' % (stats.expon(scale=n.mean()).cdf(3.5), (n <= 3).mean()))
nb = []; cov = 0
for f in FRAMES:
    b, c = targets(f); nb.append(len(b)); m = np.zeros((512, 640), bool)
    for q in b.astype(int): m[q[0]:q[2] + 1, q[1]:q[3] + 1] = True
    cov += m.sum()
nb = np.array(nb); print('boxes per frame: min %d, mean %.2f, max %d; frames with no box: %d; with at most 3: %d' % (nb.min(), nb.mean(), nb.max(), (nb == 0).sum(), (nb <= 3).sum()))
print('share of the pixels of the training frames inside a box: %.4f' % (cov / (217 * 512 * 640)))
