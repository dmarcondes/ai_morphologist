"""Referee M2, recolour: on all 217 frames (no detection run): clipped share of the lab's vis_green map, colour
covariance eigenvalues and noise share of the whitened channels, unmodified vs vis_green; related to the per-frame
change of the triple (lab's own per-frame vis_green results minus the unmodified run). -> clip217.pkl + markdown"""
import os, sys
for k in ['OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS']: os.environ[k] = '1'
import csv, pickle, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m2_recolour_run as RR
from m2_recolour_deep import noise_share
TS, M = RR.TS, RR.M; OUT = RR.OUT
def rd(n): return {r['fid']: np.array([int(r['ap_miss']), int(r['at_miss']), int(r['fa'])]) for r in csv.DictReader(open('/lab/work/r2/runs/final_r2/%s_frames.tsv' % n), delimiter='\t')}
LA, LD = rd('vis_green'), rd('dev')
fids = TS.all_fids(); S = {}
for f in fids:
    rgb = np.load(os.path.join(TS.DATA, f, 'rgb.npy')); x = rgb.astype(np.float64); y = RR.affine(x); a = TS.visible('vis_green', rgb)
    ev = lambda im: np.linalg.eigvalsh(np.cov(im.reshape(-1, 3).astype(np.float64)[::9].T) + 1e-6 * np.eye(3))
    S[f] = dict(clip=((y < -0.5) | (y >= 255.5)).mean((0, 1)), ev_dev=ev(rgb), ev_A=ev(a), ev_B=ev(y), nz_dev=noise_share(rgb), nz_A=noise_share(a),
                nz_B=noise_share(y), d=LA[f] - LD[f])
pickle.dump(S, open(OUT + '/clip217.pkl', 'wb'))
cl = np.array([S[f]['clip'].max() for f in fids]); d = np.array([S[f]['d'] for f in fids])
from scipy.stats import spearmanr
print('## All 217 frames: clipped share of the lab map vs the change of the triple (lab per-frame vis_green minus unmodified)\n')
print('total change %+d / %+d / %+d\n' % tuple(d.sum(0)))
q = np.quantile(cl, [1 / 3, 2 / 3]); t = np.digitize(cl, q)
print('| tercile of max-channel clipped share | range | frames | dAP | dAT | dFA | frames FA up / down |'); print('|---|---|---|---|---|---|---|')
for k in range(3):
    m = t == k; print('| %d | %.4f - %.4f | %d | %+d | %+d | %+d | %d / %d |' % (k + 1, cl[m].min(), cl[m].max(), m.sum(), *d[m].sum(0), (d[m, 2] > 0).sum(), (d[m, 2] < 0).sum()))
print('\n| session | frames | mean clipped share R/G/B | dAP | dAT | dFA |'); print('|---|---|---|---|---|---|')
for s in ['morning', 'noon', 'afternoon']:
    m = np.array([TS.session_of(f) == s for f in fids]); c3 = np.array([S[f]['clip'] for f in fids])[m].mean(0)
    print('| %s | %d | %.4f / %.4f / %.4f | %+d | %+d | %+d |' % (s, m.sum(), *c3, *d[m].sum(0)))
print('\nSpearman(clipped share, dFA) = %.2f, (clipped share, d misses) = %.2f; frames with < 0.1%% clipped: %d, their dFA %+d' % (
    spearmanr(cl, d[:, 2])[0], spearmanr(cl, d[:, :2].sum(1))[0], (cl < 1e-3).sum(), d[cl < 1e-3, 2].sum()))
lam = lambda k: np.array([S[f][k][0] for f in fids]); nz = lambda k: np.array([S[f][k][0] for f in fids])
print('\nWeakest colour eigenvalue (grey^2), median over frames: unmodified %.2f, A %.2f, float map B %.2f (B/dev expected 0.81 = 0.9^2)' % (np.median(lam('ev_dev')), np.median(lam('ev_A')), np.median(lam('ev_B'))))
print('Noise share of the weakest whitened channel (var of row 2nd difference / 6), median: unmodified %.3f, A %.3f, B %.3f' % (np.median(nz('nz_dev')), np.median(nz('nz_A')), np.median(nz('nz_B'))))
r = lam('ev_A') / lam('ev_dev'); print('ratio of weakest eigenvalue A/unmodified: median %.2f, 10%% %.2f, 90%% %.2f; Spearman with dFA %.2f; Spearman(noise share A - unmodified, dFA) %.2f' % (
    np.median(r), *np.quantile(r, [0.1, 0.9]), spearmanr(r, d[:, 2])[0], spearmanr(nz('nz_A') - nz('nz_dev'), d[:, 2])[0]))
q = np.quantile(r, [1 / 3, 2 / 3]); t = np.digitize(r, q)
print('\n| tercile of weakest-eigenvalue ratio A/unmod | range | dFA | d misses | mean clipped share |'); print('|---|---|---|---|---|')
for k in range(3):
    m = t == k; print('| %d | %.2f - %.2f | %+d | %+d | %.4f |' % (k + 1, r[m].min(), r[m].max(), d[m, 2].sum(), d[m, :2].sum(), cl[m].mean()))
