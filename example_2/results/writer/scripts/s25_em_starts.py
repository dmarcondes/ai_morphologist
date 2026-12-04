"""The candidate mixture from its two starts on every training frame (evidences of a run of s04): do they end at the same
point; iterations; fitted parameters; whether a clip is active. usage: s25_em_starts.py <operator dir> <run dir>"""
import numpy as np, pickle, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'lib')); from common import *
M = load_model(sys.argv[1]); P = M.PARAMS; run = sys.argv[2]; dmax = []; its = []; A = []; Q = []; PI = []; LAM = []
for f in FRAMES:
    d = pickle.load(open(os.path.join(run, f + '.pkl'), 'rb')); band = d['T'][:, 4].astype(int)
    L1, p1 = M.em(d['U'], band, P); L2, p2 = M.em(d['U'], band, P, (0.9, 0.5, 1e-3))
    dmax.append(np.abs(L1 - L2).max()); its.append(max(p1['iters'], p2['iters'])); A.append(p1['a']); Q.append(p1['q']); PI.append(p1['pi']); LAM.append(p1['lam'] / P['unit_c'])
dmax = np.array(dmax); A = np.array(A); Q = np.array(Q); PI = np.array(PI); LAM = np.array(LAM)
print('frames %d; largest difference of a candidate log-odds between the two starts: median %.4f, max %.3f; frames above 0.05: %d' % (len(dmax), np.median(dmax), dmax.max(), (dmax > 0.05).sum()))
print('iterations: max %d (limit %d)' % (max(its), P['max_iter']))
print('a_V: 5%% %.3f median %.3f 95%% %.3f; a_Th: 5%% %.3f median %.3f 95%% %.3f; frames with a at its upper clip 1: %d' % (*np.percentile(A[:, 0], [5, 50, 95]), *np.percentile(A[:, 1], [5, 50, 95]), (A >= 1 - 1e-9).any(1).sum()))
print('q_V: 5%% %.3f median %.3f 95%% %.3f; ln(1 - q_V) median %.2f; q_Th by band, median: %s; frames with a q at a clip: %d' % (*np.percentile(Q[:, 0, 0], [5, 50, 95]), np.median(np.log(1 - Q[:, 0, 0])), ' '.join('%.2f' % x for x in np.median(Q[:, :, 1], 0)), ((Q <= 0.02 + 1e-9) | (Q >= 0.999 - 1e-9)).any((1, 2)).sum()))
print('prior probability of a candidate: max over frames and bands %.3f (clip 0.3); fitted number of mines lambda/c: 5%% %.1f median %.1f 95%% %.1f, min %.2f' % (PI.max(), *np.percentile(LAM, [5, 50, 95]), LAM.min()))
