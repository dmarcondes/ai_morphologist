"""E1_offset step 4: dense cost of pairing. For every frame and band b (window radius r_b = median target radius of
the band over the dev set), L*(x) = sum_k [ln a_k + (1-a_k) u_k(max of M_b,k in the window at x)] + ln(pi_b/(1-pi_b)),
visible window = square of half-side r_b+2, thermal = half-side 1.5 r_b (the same windows as for the targets).
Regions = 8-connected components of {max_b L* >= 0}; a region's point is its argmax. A region is a target hit if the
point is inside a box +2 px, else a would-be false answer; also flagged whether it contains one of the operator's
45 false answers.  Output /tmp/revE_offset/dense.csv (one row per frame)."""
import os, sys, json, numpy as np, pandas as pd
from scipy import ndimage as ndi
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
LAB = '/lab'; FR = '/tmp/revE_offset/frames/'
P_K0 = 25
def u_map(z, v, fit):
    n = len(v); rank = n - np.searchsorted(v[::-1], z.ravel(), side='left'); lnN = np.log(np.clip(rank, 1, n))
    if np.isfinite(fit[0]):
        top = z.ravel() > fit[0]; lnN[top] = np.log(P_K0) - (z.ravel()[top] - fit[0]) / fit[1]
    return np.maximum(np.log(n) - lnN, 0).reshape(z.shape)
T = pd.read_csv('/tmp/revE_offset/targets.csv'); RB = T.groupby('band').radius_px.median().values
E = pd.read_csv(LAB + '/work/tables/errors_final3.tsv', sep='\t'); FA = E[E.kind == 'fa']
rows = []
for fid in sorted(T.frame.unique()):
    s = np.load(FR + fid + '.npz'); a = s['a'][:2]; pi = s['pi']; H, W = s['MV'].shape[1:]
    B = np.load(LAB + '/data/%s/frame_target.npz' % fid)['boxes']
    Ls = []
    for b in range(4):
        r = RB[b]; kv = 2 * int(round(r + 2)) + 1; kt = 2 * int(round(1.5 * r)) + 1
        uV = u_map(ndi.maximum_filter(s['MV'][b], kv), s['v_V_%d' % b], s['fit_V_%d' % b])
        uT = u_map(ndi.maximum_filter(s['MT'][b], kt), s['v_Th_%d' % b], s['fit_Th_%d' % b])
        Ls.append(np.log(a).sum() + (1 - a[0]) * uV + (1 - a[1]) * uT + np.log(pi[b] / (1 - pi[b])))
    Ls = np.stack(Ls); q = dict(frame=fid, session=json.load(open(LAB + '/data/%s/frame.json' % fid))['time_of_day'], n_boxes=len(B))
    fa = FA[FA.frame == fid][['y', 'x']].values.astype(int)
    for nm, Lm in [('all', Ls.max(0)), ('AT23', Ls[2:].max(0))]:
        lab, n = ndi.label(Lm >= 0, structure=np.ones((3, 3)))
        hit = fa_new = fa_old = 0; tg = set()
        if n:
            pos = ndi.maximum_position(Lm, lab, index=np.arange(1, n + 1))
            for k, (y, x) in enumerate(pos):
                ib = np.nonzero((y >= B[:, 0] - 2) & (y <= B[:, 2] + 2) & (x >= B[:, 1] - 2) & (x <= B[:, 3] + 2))[0]
                if len(ib): hit += 1; tg.update(ib.tolist()); continue
                if len(fa) and (lab[fa[:, 0], fa[:, 1]] == k + 1).any(): fa_old += 1
                else: fa_new += 1
        q.update({'%s_regions' % nm: n, '%s_target_regions' % nm: hit, '%s_targets_hit' % nm: len(tg), '%s_fa_regions' % nm: fa_new + fa_old,
                  '%s_fa_with_op_fa' % nm: fa_old})
    rows.append(q); print(fid, flush=True)
pd.DataFrame(rows).to_csv('/tmp/revE_offset/dense.csv', index=False)
D = pd.DataFrame(rows); print(D.groupby('session')[[c for c in D.columns if c.endswith(('regions', 'hit', 'op_fa'))] + ['n_boxes']].sum())
