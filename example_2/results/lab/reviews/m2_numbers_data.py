"""Referee M2: facts of section 2 from LAB/data targets, and the candidates-per-mine ratio of cbar.py from stored fits.
Read-only on LAB; prints to stdout."""
import glob, os, pickle
import numpy as np
LAB = '/lab'
cls = {}; at_sizes = []; frame_at = []; ap_rel = []; border = 0; nbox = 0
for d in sorted(glob.glob(LAB + '/data/f*')):
    t = np.load(d + '/frame_target.npz', allow_pickle=True); b = t['boxes'].astype(float); c = [str(x) for x in t['classes']]
    for x in c: cls[x] = cls.get(x, 0) + 1
    nbox += len(b)
    if len(b) == 0: continue
    s = np.maximum(b[:, 2] - b[:, 0], b[:, 3] - b[:, 1])
    at = np.array([x.startswith('at') for x in c])
    border += int(((b[:, 0] <= 1) | (b[:, 1] <= 1) | (b[:, 2] >= 510) | (b[:, 3] >= 638)).sum())
    if at.any():
        m = np.median(s[at]); frame_at.append(m); at_sizes += list(s[at])
        if (~at).any(): ap_rel += list(s[~at] / m)
print('boxes', nbox, 'classes', cls, 'border boxes', border)
print('frame AT size (median AT box side) range %.1f-%.1f px; individual AT box sides %.0f-%.0f' % (min(frame_at), max(frame_at), min(at_sizes), max(at_sizes)))
print('AP box side / frame AT size: 5/50/95%% %s, min %.2f max %.2f' % (np.round(np.percentile(ap_rel, [5, 50, 95]), 2), min(ap_rel), max(ap_rel)))
for run in ['c10_P', 'c8_A', 'c9_P', 'c4_P']:
    f = LAB + '/work/r2/runs/%s/fit.pkl' % run
    if not os.path.exists(f): continue
    D = pickle.load(open(f, 'rb')); r = []
    for k, x in D['res'].items():
        Lc = x['cand']['L']; r.append(((Lc >= 0).sum(), (1 / (1 + np.exp(-np.clip(Lc, -50, 50)))).sum(), (x['L'] >= 0).sum()))
    r = np.array(r, float)
    print('cbar %s: sum posteriors / answered objects %.2f ; candidates >= 1/2 per answered object %.2f' % (run, r[:, 1].sum() / r[:, 2].sum(), r[:, 0].sum() / r[:, 2].sum()))
