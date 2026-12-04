"""Evidence for the assumptions on size, overlap and pattern, from the targets and a run of s04.
(1) half-sizes of the boxes against the radii of the operator; (2) pairs of boxes whose discs overlap; (3) the nearest-neighbour
distance between box centres in units of the frame's median (frames with >= 4 boxes), against uniform random points;
(4) the pattern probability P1 of the run and what the spacing law did to targets and to other objects.
usage: s23_pattern_sizes.py <run dir> ; writes <run dir>/pattern_sizes.txt"""
import numpy as np, pickle, sys, os, csv
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'lib')); from common import *; from labels import label
run = sys.argv[1]; L = []; hs = []; cls = []; ov = 0; npairs = 0; rho = []; cvs = []; rng = np.random.default_rng(0); rho0 = []; cv0 = []
for f in FRAMES:
    b, c = targets(f); h = 0.25 * ((b[:, 2] - b[:, 0] + 1) + (b[:, 3] - b[:, 1] + 1)); hs += list(h); cls += list(c)
    cy = (b[:, 0] + b[:, 2]) / 2; cx = (b[:, 1] + b[:, 3]) / 2; D = np.hypot(cy[:, None] - cy[None], cx[:, None] - cx[None]); n = len(b)
    iu = np.triu_indices(n, 1); npairs += len(iu[0]); ov += (D[iu] < (h[:, None] + h[None])[iu]).sum()
    if n >= 4:
        np.fill_diagonal(D, np.inf); nn = D.min(1); rho += list(nn / np.median(nn)); cvs.append(nn.std() / nn.mean())
        for _ in range(5):
            py = rng.random(n) * 512; px = rng.random(n) * 640; D0 = np.hypot(py[:, None] - py[None], px[:, None] - px[None]); np.fill_diagonal(D0, np.inf); n0 = D0.min(1); rho0 += list(n0 / np.median(n0)); cv0.append(n0.std() / n0.mean())
hs = np.array(hs); ap = np.array([c.startswith('ap') for c in cls])
L.append('(1) box half-size (mean of half height and half width), px: AP min %.1f, 5%% %.1f, median %.1f, max %.1f; AT min %.1f, 5%% %.1f, median %.1f, 95%% %.1f, max %.1f' % (hs[ap].min(), np.percentile(hs[ap], 5), np.median(hs[ap]), hs[ap].max(), hs[~ap].min(), np.percentile(hs[~ap], 5), np.median(hs[~ap]), np.percentile(hs[~ap], 95), hs[~ap].max()))
L.append('    boxes with half-size below 2 px: %d (AP %d); below 2.5 px: %d; above 29.1 px: %d; of %d' % ((hs < 2).sum(), (hs[ap] < 2).sum(), (hs < 2.5).sum(), (hs > 29.1).sum(), len(hs)))
L.append('(2) pairs of boxes in one frame: %d; pairs whose discs (radius = half-size) overlap: %d' % (npairs, ov))
rho = np.array(rho); rho0 = np.array(rho0)
L.append('(3) frames with >= 4 boxes: %d. rho = nearest-neighbour distance / median of the frame: share in [0.8, 1.25]: boxes %.2f, uniform points %.2f; sd of ln rho: boxes %.2f, uniform %.2f' % (len(cvs), ((rho >= .8) & (rho <= 1.25)).mean(), ((rho0 >= .8) & (rho0 <= 1.25)).mean(), np.log(rho).std(), np.log(rho0).std()))
L.append('    coefficient of variation of the nearest-neighbour distances: boxes median %.2f (10%% %.2f, 90%% %.2f); uniform points median %.2f (10%% %.2f, 90%% %.2f)' % (np.median(cvs), np.percentile(cvs, 10), np.percentile(cvs, 90), np.median(cv0), np.percentile(cv0, 10), np.percentile(cv0, 90)))
P1 = []; adm = np.zeros(3, int); rem = np.zeros(3, int); nomain = 0
for f in FRAMES:
    d = pickle.load(open(os.path.join(run, f + '.pkl'), 'rb')); b, c = targets(f); m = d['mines']
    if d['p_pattern'] is None: nomain += 1; continue
    P1.append(d['p_pattern']); lab = label(f, b, m[:, 0], m[:, 1]); a = (d['L_sensor'] < 0) & (m[:, 2] >= 0); r_ = (d['L_sensor'] >= 0) & (m[:, 2] < 0)
    for k, code in enumerate((1, 2, 0)): adm[k] += (a & (lab == code)).sum(); rem[k] += (r_ & (lab == code)).sum()
P1 = np.array(P1)
L.append('(4) frames without a main group of anchors (spacing law not applied): %d; with one: %d. P1: median %.2f, share below 1/2: %.2f, share above 0.9: %.2f' % (nomain, len(P1), np.median(P1), (P1 < .5).mean(), (P1 > .9).mean()))
L.append('    objects admitted by the spacing law (sensor log-odds < 0, final >= 0): on a box %d, on an unboxed site of the layout %d, on neither %d' % tuple(adm))
L.append('    objects removed by it (sensor log-odds >= 0, final < 0): on a box %d, on an unboxed site %d, on neither %d' % tuple(rem))
open(os.path.join(run, 'pattern_sizes.txt'), 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
