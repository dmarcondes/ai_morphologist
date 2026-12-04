"""The constant c ('candidates per mine') by its definition: the sum over the training frames of the candidate posteriors
divided by the sum of the object posteriors (sensors only), for a run of s04. No target is used. usage: s12_unit_c.py <run dir>"""
import numpy as np, pickle, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'lib')); from common import *
sg = lambda x: 1 / (1 + np.exp(-np.clip(x, -50, 50))); num = den = 0.0
for f in FRAMES:
    d = pickle.load(open(os.path.join(sys.argv[1], f + '.pkl'), 'rb')); num += sg(d['Lc']).sum(); den += sg(d['L_sensor']).sum()
print('sum of candidate posteriors %.1f / sum of object posteriors %.1f = %.3f' % (num, den, num / den))
