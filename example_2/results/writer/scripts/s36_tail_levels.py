"""The two tail levels of the object law: the level tau of the first (unweighted) fit of the list of object statistics and
the level of the second, weighted fit (weights = probability of being background, here from the stored sensor log-odds).
usage: s36_tail_levels.py <operator dir> <run dir>"""
import numpy as np, pickle, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'lib')); from common import *
M = load_model(sys.argv[1]); P = M.PARAMS; run = sys.argv[2]; lower = 0; n = 0; rk = []
for f in FRAMES:
    d = pickle.load(open(os.path.join(run, f + '.pkl'), 'rb')); st = d['Lc'][d['decider']]; a = M.fit_law(st, P); w = 1 - 1 / (1 + np.exp(-np.clip(d['L_sensor'], -50, 50))); b = M.fit_law_w(st, w, P)
    if a is None or b is None: continue
    n += 1; lower += b['t'] < a['t']; rk.append(((st > b['t']).sum() - (st > a['t']).sum()) / len(st))
print('frames %d; weighted tail level below the unweighted one in %d; the weighted tail reaches further down the list by a median of %.3f of its length' % (n, lower, np.median(rk)))
