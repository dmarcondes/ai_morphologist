"""Candidates per mine: the mixture is fitted on candidates, and a mine gives several (peaks of both statistics, in
neighbouring bands). c = (sum over candidates of the posterior) / (number of objects with posterior >= 1/2), pooled
over the dev frames; measured from the fit alone (no boxes). python3 work/r2/pipe/cbar.py RUN"""
import sys, pickle, numpy as np
D = pickle.load(open('work/r2/runs/%s/fit.pkl' % sys.argv[1], 'rb')); r = []
for f, x in D['res'].items():
    Lc = x['cand']['L']; r.append(((Lc >= 0).sum(), (1 / (1 + np.exp(-np.clip(Lc, -50, 50)))).sum(), (x['L'] >= 0).sum()))
r = np.array(r, float); ok = r[:, 2] > 0
print('%s: sum of candidate posteriors / answered objects, pooled: %.2f ; per frame median %.2f (IQR %.2f-%.2f); candidates with posterior >= 1/2 per answered object, pooled %.2f'
      % (sys.argv[1], r[:, 1].sum() / r[:, 2].sum(), np.median(r[ok, 1] / r[ok, 2]), *np.percentile(r[ok, 1] / r[ok, 2], [25, 75]), r[:, 0].sum() / r[:, 2].sum()))
