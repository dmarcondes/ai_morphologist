"""Reviewer check of Prop. 12 (invariance of the object posterior to an increasing h that is affine on [tau, inf), tau = tail level of
the list of object statistics). The second pass (weighted law, fit_law_w) has its own tail level t'. Is t' >= tau? Does L change?"""
import sys, os, pickle, numpy as np
sys.dont_write_bytecode = True
sys.path.insert(0, '/lab_writer/writer/scripts/lib')
from common import load_model, FRAMES
M = load_model('/lab_writer/writer/operator'); P = M.PARAMS
run = '/lab_writer/writer/work/run_w2'
below = 0; dmax = []; flips = 0; nfr = 0; dmax_near = []
for f in FRAMES[::4]:
    d = pickle.load(open(os.path.join(run, f + '.pkl'), 'rb')); stat = d['Lc'][d['decider']]
    law = M.fit_law(stat, P); tau = law['t']
    L1, _ = M.object_posterior(stat, P)
    # tail level of the weighted pass
    z = M.apply_law(law, stat)
    # reproduce first pass fit to get weights
    Pn = dict(P); 
    # first-pass posterior: run object_posterior internals by calling fit via a tiny re-implementation is avoided; use weights from a
    # one-pass variant: emulate by calling object_posterior on a copy with the second pass removed is not exposed, so measure t' from L1:
    w = 1 - 1 / (1 + np.exp(-np.clip(L1, -50, 50)))          # close to the first-pass weights (final posterior)
    lw = M.fit_law_w(stat, w, P); tp = lw['t'] if lw else np.nan
    below += int(tp < tau - 1e-9); nfr += 1
    # h: increasing, identity (affine) on [tau, inf), compressed below tau
    h = np.where(stat >= tau, stat, tau + 0.3 * (stat - tau))
    L2, _ = M.object_posterior(h, P)
    dmax.append(np.abs(L1 - L2).max()); near = np.abs(L1) < 5; dmax_near.append(np.abs(L1 - L2)[near].max() if near.any() else 0)
    flips += int(((L1 >= 0) != (L2 >= 0)).sum())
print('frames', nfr, '| frames where the weighted tail level t\' is below tau:', below)
print('max |L(h(M)) - L(M)| over objects: median over frames %.3f, max %.3f; among |L|<5: median %.3f max %.3f; objects whose answer (L>=0) flips: %d' % (np.median(dmax), max(dmax), np.median(dmax_near), max(dmax_near), flips))
