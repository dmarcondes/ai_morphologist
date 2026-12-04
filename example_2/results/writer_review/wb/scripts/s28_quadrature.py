"""Accuracy of the quadrature over the number of mines in the object posterior: log-odds with 400 points (the operator)
against 3200 points, on every training frame (object statistics of a run of s04). usage: s28_quadrature.py <operator dir> <run dir>"""
import numpy as np, pickle, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'lib')); from common import *
M = load_model(sys.argv[1]); P = M.PARAMS; run = sys.argv[2]; d1 = []; d2 = []
for f in FRAMES[::2]:
    d = pickle.load(open(os.path.join(run, f + '.pkl'), 'rb')); stat = d['Lc'][d['decider']]
    L4, _ = M.object_posterior(stat, P); L32, _ = M.object_posterior(stat, dict(P, mu_grid=3200)); near = np.abs(L32) < 5
    d1.append(np.abs(L4 - d['L_sensor']).max()); d2.append(np.abs(L4 - L32)[near].max() if near.any() else 0.0)
print('frames %d; recomputed against stored sensor log-odds: max difference %.2e' % (len(d1), max(d1)))
print('400 against 3200 quadrature points, objects with |log-odds| < 5: largest difference %.4f nats (median over frames %.5f)' % (max(d2), np.median(d2)))
