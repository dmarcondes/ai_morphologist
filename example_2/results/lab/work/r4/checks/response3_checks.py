"""Checks made for reports/RESPONSE_3.md on the lab's own files (nothing is built here).
(1) referee M's reliability table by band of the founder, on the delivered run final_r3 with the lab's labels;
(2) referee S: frames whose best object lies in a box; boxes per frame;
(3) referees M and E: the Beta priors of hyper._moments: mode and mean of the delivered Beta laws;
(4) referee E: mine-free composites by session, round 2 and round 3 (harness tables).
  python3 work/r4/checks/response3_checks.py -> work/r4/checks/response3_checks.txt"""
import sys, csv, numpy as np
ROOT = '/lab'; sys.path.insert(0, ROOT + '/work/r3'); import lab, labels
R = lab.load('final_r3'); T = lab.targets(); lt = labels.layout('r3'); out = []
P = []; L = []; B = []
for f in lab.FIDS:
    if not lt.registered(f): continue
    r = R[f]; lb = labels.point_labels(f, r['y'], r['x'], T[f][0], 'r3')[0]
    P.append(1 / (1 + np.exp(-np.clip(r['L'], -50, 50)))); L.append(np.isin(lb, [1, 2, 3])); B.append(r['band'])
P = np.concatenate(P); L = np.concatenate(L); B = np.concatenate(B)
out.append('(1) objects of registered frames, final posterior: bin | all: mean -> share on a physical mine (n) | by band of the founder: share (n)')
for lo, hi in [(0.2, 0.4), (0.4, 0.6), (0.6, 0.8), (0.8, 0.95)]:
    m = (P >= lo) & (P < hi)
    out.append('  %.2f-%.2f | %.2f -> %.2f (%d) | ' % (lo, hi, P[m].mean(), L[m].mean(), m.sum()) + ' ; '.join('band %d: %.2f (%d)' % (b, L[m & (B == b)].mean() if (m & (B == b)).any() else float('nan'), (m & (B == b)).sum()) for b in range(4)))
n = 0
for f in lab.FIDS:
    r = R[f]; j = int(np.argmax(r['L'])); b = T[f][0]; n += bool(((r['y'][j] >= b[:, 0] - 2) & (r['y'][j] <= b[:, 2] + 2) & (r['x'][j] >= b[:, 1] - 2) & (r['x'][j] <= b[:, 3] + 2)).any())
nb = np.array([len(T[f][0]) for f in lab.FIDS])
out.append('(2) frames whose highest-scoring object lies in a box: %d of 217; boxes per frame: minimum %d, frames with at most three boxes: %d' % (n, nb.min(), (nb <= 3).sum()))
M = lab.model(ROOT + '/operators/final/model.py'); PR = M.PARAMS
for nm, (a, b) in (('visible q', PR['prior_q'][0]), ('thermal q', PR['prior_q'][1]), ('object q', PR['obj_prior_q'])):
    out.append('(3) %s: Beta(%.2f, %.2f): mode %.3f, mean %.3f, sd %.3f' % (nm, a, b, (a - 1) / (a + b - 2), a / (a + b), np.sqrt(a * b / ((a + b) ** 2 * (a + b + 1)))))
for run in ('final_r2', 'final_r3'):
    d = list(csv.DictReader(open(ROOT + '/work/r2/runs/%s/minefree_frames.tsv' % run), delimiter='\t')); s = {k: sum(int(r['fa']) for r in d if r['session'] == k) for k in ('morning', 'noon', 'afternoon')}
    out.append('(4) mine-free composites, answers on no box, %s: morning %d, noon %d, afternoon %d; frames with an answer %d' % (run, s['morning'], s['noon'], s['afternoon'], sum(int(r['fa']) > 0 for r in d)))
print('\n'.join(out)); open(ROOT + '/work/r4/checks/response3_checks.txt', 'w').write('\n'.join(out) + '\n')
