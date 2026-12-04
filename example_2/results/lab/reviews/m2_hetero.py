"""Reviewer M round 2: does an evidence 'mean the same on every frame'? Per frame, the number of NON-MINE candidates
whose evidence exceeds t against the number the law states (N_frame * exp(-t)). If the law held in every frame the
counts would be Poisson around the nominal value; registered frames, labels as in the lab's calib3.py."""
import sys, pickle, numpy as np
sys.path.insert(0, 'reviews'); sys.path.insert(0, 'work/r2/layout')
import m2_lib as ml, layout_tools as lt
preds, infos = pickle.load(open('/tmp/revM2/base_full.pkl', 'rb')); out = []; rows = {}
for f in sorted(preds):
    if not lt.registered(f): continue
    I = infos[f]; T = I['T']; B, _ = ml.targets(f); y, x = T[:, 0], T[:, 1]; inb = np.zeros(len(T), bool)
    for b in B: inb |= (y >= b[0] - 6) & (y <= b[2] + 6) & (x >= b[1] - 6) & (x <= b[3] + 6)
    nm = (~inb) & (lt.classify_points(f, T[:, :2], tol_at=0.75)['site'] < 0); rows[f] = (I['U'][nm], T[nm, 4].astype(int))
fs = sorted(rows); ses = np.array([ml.session(f) for f in fs])
for g, gn in [(0, 'visible'), (1, 'thermal')]:
    for t in [3, 4, 5, 6]:
        obs = np.array([(rows[f][0][:, g] > t).sum() for f in fs]); nom = np.array([len(rows[f][0]) * np.exp(-t) for f in fs]); r = obs / nom
        o = np.sort(obs)[::-1]; top = o[:len(o) // 10].sum() / max(o.sum(), 1)
        out.append('%s, t=%d: nominal per frame %.1f, observed mean %.1f (ratio %.2f); variance/mean of the counts %.1f (Poisson: 1); ratio observed/nominal per frame, quantiles 5/25/50/75/95: %s; the 10%% of frames with most exceedances hold %.0f%% of them; by session ratio %s'
                   % (gn, t, nom.mean(), obs.mean(), obs.sum() / nom.sum(), obs.var() / max(obs.mean(), 1e-9), np.round(np.percentile(r, [5, 25, 50, 75, 95]), 2).tolist(), 100 * top,
                      ' / '.join('%.2f' % (obs[ses == s].sum() / nom[ses == s].sum()) for s in ['morning', 'noon', 'afternoon'])))
open('/tmp/revM2/hetero.txt', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
