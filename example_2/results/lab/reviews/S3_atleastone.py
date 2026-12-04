"""Reviewer S, round 3. What "this frame holds at least one mine" does to the operator's own posteriors.
The operator returns every object with its final log-odds L_j (posterior p_j, treated by its own rule as independent).
P0 = prod(1 - p_j) is then the operator's probability that the frame is empty, and
P(object j is a mine | at least one mine) = p_j / (1 - P0)   (exact for independent Bernoulli).
Answer rule: conditional posterior >= 1/2. Errors by the rule of PROBLEM.md, on the organiser's round-3 outputs."""
import numpy as np
D = '/lab'
def match(boxes, pts):
    found = np.zeros(len(boxes), bool); used = np.zeros(len(pts), bool)
    for j, (y, x, s) in enumerate(pts):
        best = None
        for i, (y0, x0, y1, x1) in enumerate(boxes):
            if found[i]: continue
            dy = max(y0 - y, y - y1, 0); dx = max(x0 - x, x - x1, 0); d = (dy * dy + dx * dx) ** .5
            if d <= 2 and (best is None or d < best[0]): best = (d, i)
        if best: found[best[1]] = True; used[j] = True
    return found, used
tot = {'base': np.zeros(3, int), 'cond': np.zeros(3, int)}; P0s = []; changed = []
for i in range(1, 218):
    fid = 'f%04d' % i; t = np.load(f'{D}/data/{fid}/frame_target.npz', allow_pickle=True)
    B = t['boxes']; ap = np.array([str(c).startswith('ap') for c in t['classes']])
    m = np.load(f'{D}/organiser_runs/round_3/outputs/{fid}.npz')['mines'].reshape(-1, 3)
    m = m[np.argsort(-m[:, 2], kind='stable')]
    p = 1 / (1 + np.exp(-m[:, 2])); P0 = float(np.exp(np.sum(np.log1p(-np.minimum(p, 1 - 1e-12))))); P0s.append(P0)
    pc = p / max(1 - P0, 1e-300)
    res = {}
    for k, sel in (('base', p >= .5), ('cond', pc >= .5)):
        f, u = match(B, m[sel]); res[k] = np.array([(~f & ap).sum(), (~f & ~ap).sum(), (~u).sum()]); tot[k] += res[k]
    if (res['base'] != res['cond']).any(): changed.append((fid, len(B), round(P0, 3), res['base'].tolist(), res['cond'].tolist(), round(float(m[0, 2]), 2), round(float(pc[0]), 2)))
P0s = np.array(P0s)
print('base', tot['base'], 'conditional on >=1 mine', tot['cond'])
print('operator-implied P(frame empty): median %.2g; > 0.01 in %d frames; > 0.1 in %d; > 0.5 in %d; sum over frames (expected empty frames) %.2f' % (np.median(P0s), (P0s > .01).sum(), (P0s > .1).sum(), (P0s > .5).sum(), P0s.sum()))
for c in changed: print(c)
