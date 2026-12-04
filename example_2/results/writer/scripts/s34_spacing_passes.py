"""The iteration of the spacing law: is the set of anchors stable when the limit of six passes stops it? For every training
frame with a main group (objects of a run of s04), the final log-odds with max_iter = 6 (the operator), 7, 8 and 40 are
compared. usage: s34_spacing_passes.py <operator dir> <run dir>"""
import numpy as np, pickle, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'lib')); from common import *
M = load_model(sys.argv[1]); lp = M.PARAMS['spacing']; run = sys.argv[2]; n = 0; diff = {7: [], 8: [], 40: []}; ans = {7: 0, 8: 0, 40: 0}
for f in FRAMES:
    d = pickle.load(open(os.path.join(run, f + '.pkl'), 'rb')); m = d['mines']
    if d['p_pattern'] is None: continue
    n += 1; y, x, Ls, r = m[:, 0], m[:, 1], d['L_sensor'], d['r']; L6 = M.spacing(y, x, Ls, r, (512, 640), lp)[0]
    assert np.abs(L6 - m[:, 2]).max() < 1e-6
    for k in diff:
        Lk = M.spacing(y, x, Ls, r, (512, 640), dict(lp, max_iter=k))[0]
        if np.abs(Lk - L6).max() > 1e-9: diff[k].append(f); ans[k] += int(((Lk >= 0) != (L6 >= 0)).sum())
print('frames with a main group: %d' % n)
for k in diff: print('limit %d instead of 6: the log-odds differ in %d frames (%s); answers that change: %d' % (k, len(diff[k]), ' '.join(diff[k][:12]), ans[k]))
