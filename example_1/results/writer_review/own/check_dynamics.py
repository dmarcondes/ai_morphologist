"""Reviewer's check of Proposition 3 (stability of the dynamics), last clause:
"every other maximum of g has dynamics at most 2 eps".

    python3 -B own/check_dynamics.py        (run from writer_review/; imports morpho from the copy own/op/)

f and g differ by at most eps = 1 everywhere. The maxima of f with dynamics above 2 eps are in correspondence with
maxima of g, as the proposition says; but g has one more maximum whose dynamics is 4 eps, not at most 2 eps.
The operator's own morpho.dynamics is used (floor h1 = 1.5 below all the values, so the floor plays no part)."""
import sys, os
import numpy as np, numba                      # before the path: own/op/operator.py shadows the standard module of that name
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'op'))
from morpho import dynamics

eps = 1.0
row_f = np.array([10, 5, 7], np.float32)
row_g = np.array([10, 4, 8], np.float32)
def img(row):                                  # a 3 x 3 image with the profile on its middle row, floor value 2 elsewhere
    a = np.full((3, 5), 2.0, np.float32); a[1, 1:4] = row; return a
f, g = img(row_f), img(row_g)
print('max |f - g| =', float(np.abs(f-g).max()), ' eps =', eps)
for name, a in (('f', f), ('g', g)):
    d = dynamics(a, 1.5, 0.0)                  # all maxima, with their dynamics
    print(name, 'maxima (y, x, value, dynamics):', [tuple(float(v) for v in r) for r in d])
print('maxima of f with dynamics > 2 eps = 2: the global one only (the code gives it its value as dynamics).')
print('the second maximum of g has dynamics 4 = 4 eps > 2 eps and corresponds to no maximum of f of dynamics above 2 eps.')
print('with h0 = 2.5 and eps = 1 < h0 / 2: grains of f:', len(dynamics(f, 1.5, 2.5)), ' grains of g:', len(dynamics(g, 1.5, 2.5)))
