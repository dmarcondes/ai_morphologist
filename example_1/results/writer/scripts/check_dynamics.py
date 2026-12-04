"""Check of Proposition 3 (stability of the dynamics) on the operator's own morpho.dynamics.

    python3 -B scripts/check_dynamics.py [<operator_dir>] > work/check_dynamics.txt

(1) The example of the review: two profiles that differ by eps = 1. The second maximum has dynamics 2 eps in f and
    4 eps in g: a maximum of g with dynamics above 2 eps corresponds to a maximum of f whose dynamics is lower by 2 eps
    at most, and that maximum of f need not be above 2 eps itself.
(2) Random images: for pairs f, g with max|f-g| <= eps, the multisets of (value, pass level) of the maxima are matched
    greedily after sorting, and the proposition is checked in the form used in the report:
      every maximum of f with dynamics > d + 2 eps has a maximum of g with dynamics > d   (counted: #f(> d+2eps) <= #g(> d)),
      every maximum of g with dynamics > d + 2 eps has a maximum of f with dynamics > d   (the same, exchanged).
    These two inequalities of counts follow from the bijection of the proposition for every d >= 0."""
import sys, os
import numpy as np, numba                      # before the path: operator/operator.py shadows the standard module
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OPDIR = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(ROOT, 'operator')
os.environ.setdefault('NUMBA_CACHE_DIR', os.path.join(ROOT, 'work', 'tmp_check_dynamics'))
sys.dont_write_bytecode = True
sys.path.append(OPDIR)
from morpho import dynamics

print('# check_dynamics: operator', OPDIR)
print('(1) the example')
eps = 1.0
def img(row):                                  # the profile on the middle row of a 3 x 5 image, floor value 2 elsewhere
    a = np.full((3, 5), 2.0, np.float32); a[1, 1:4] = row; return a
f, g = img([10, 5, 7]), img([10, 4, 8])
print('    max|f-g| =', float(np.abs(f-g).max()))
for name, a in (('f', f), ('g', g)):
    d = dynamics(a, 1.5, 0.5)                  # floor 1.5 below every value; maxima with dynamics >= 0.5
    print('    %s: maxima (value, dynamics):' % name, [(float(r[2]), float(r[3])) for r in d],
          '| grains at h0 = 2.5:', len(dynamics(a, 1.5, 2.5)))
print('    the highest maximum of the image is given its value as dynamics (it meets no higher one).')

print('(2) random images 40 x 40, values 2 + |smoothed noise|, perturbation uniform in [-eps, eps]')
rng = np.random.default_rng(0)
from scipy import ndimage as ndi
bad = 0; n = 0; worst = 0.0
for t in range(400):
    eps = float(rng.choice([0.25, 0.5, 1.0]))
    base = 2+np.abs(ndi.gaussian_filter(rng.normal(size=(40, 40)), rng.choice([0.7, 1.5, 3.0])))*rng.choice([5, 20])
    f = base.astype(np.float32)
    g = (base+rng.uniform(-eps, eps, base.shape)).astype(np.float32)
    e = float(np.abs(f.astype(np.float64)-g).max())+1e-5       # the bound that holds after rounding to float32
    df = np.sort(dynamics(f, 1.5, 0.0)[:, 3])[::-1]; dg = np.sort(dynamics(g, 1.5, 0.0)[:, 3])[::-1]
    df, dg = df[1:], dg[1:]                    # the highest maximum of the image excepted
    for a, b in ((df, dg), (dg, df)):
        for d in np.concatenate([[0.0], b]):
            n += 1
            if (a > d+2*e).sum() > (b > d).sum(): bad += 1
    # largest dynamics in g among the maxima beyond the count of f's maxima above 2 eps: at most 4 eps by the proposition
    k = int((df > 2*e).sum())
    if len(dg) > k: worst = max(worst, float(dg[k])/e)
print('    pairs of images: 400; inequalities of counts tested: %d; violated: %d' % (n, bad))
print('    the (k+1)-th dynamics of g, k = number of maxima of f above 2 eps, in units of eps: largest %.2f (bound 4)' % worst)
