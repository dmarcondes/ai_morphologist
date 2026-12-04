# Reviewer M2 (T0 task): copy of work/scripts/k21_calib.py. Usage: t0_k21_calib.py grtag opdir (run from the lab dir).
# Change: detect, body, particles imported from opdir (an operator copy) instead of operators/r2. Writes only to stdout.
# k21_calib.py [grtag] : K21. Calibration of the score of fine objects (objects without a body: the six thin-top-hat cells of octaves 0-1)
#   under three tails: exponential with the image's own b (round 1), exponential with the shrunk b (K6), pooled shape G with the shrunk b (K21).
#   The count of fine objects with S >= s per image is bounded by 6 exp(-s) if the tail is right (six cells, each expects exp(-s)).
#   G was fitted on the PRIORS (grains >= 8 px from paint, not held by a body); the test material is the RECENT images:
#   (a) recent images of the 19 women without target regions, (b) recent images of the 19 women with target regions; objects >= 8 px from paint.
import sys, json, pickle, numpy as np
from scipy import ndimage as ndi
tag = sys.argv[1]; opdir = sys.argv[2]
sys.path.insert(0, opdir)
import detect, body, particles
print('opdir', opdir, 'T0', particles.T0)
IM = ['CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior']; WOMEN = ['w%02d' % i for i in range(1, 39)]
NOREG = [w for w in WOMEN if not any((np.load(f'data/{w}/{im}_target.npz')['region_mask'] > 0).any() for im in IM[:2])]
print('women without target regions on recent images (%d):' % len(NOREG), ' '.join(NOREG))
MODES = (('exponential, own b', False, False), ('exponential, shrunk b (K6)', True, False), ('pooled shape, shrunk b (K21)', True, True))
SS = (-1.5, 0, 1, np.log(7), 3, 4, 6, 8)
res = {m[0]: {g: [] for g in 'abp'} for m in MODES}; bod = {m[0]: {g: [] for g in 'abp'} for m in MODES}
for w in WOMEN:
    G = pickle.load(open(f'work/r2/gr_{tag}/{w}.pkl', 'rb'))
    for im in IM:
        gr, geo = G[im]; mm = np.load(f'data/{w}/{im}_target.npz')['mc_mask'] > 0
        far = ndi.distance_transform_edt(~mm) >= 8 if mm.any() else np.ones(mm.shape, bool)
        grp = 'p' if 'prior' in im else ('a' if w in NOREG else 'b')
        for nm, sh, shp in MODES:
            particles.SHRINK = sh; particles.SHAPE = shp
            o, S, ib = particles.objects(gr, geo)
            yy = np.clip(np.round(o[:, 0]).astype(int), 0, mm.shape[0]-1); xx = np.clip(np.round(o[:, 1]).astype(int), 0, mm.shape[1]-1)
            ok = far[yy, xx]
            res[nm][grp].append(S[ok & (ib < 0)]); bod[nm][grp].append(S[ok & (ib >= 0)])
GN = (('a', 'recent, women without target regions'), ('b', 'recent, women with target regions'), ('p', 'priors (the material of the fit)'))
for title, d in (('FINE objects (no body)', res), ('objects WITH a body (score max of the body score and of its grains; the body score is not changed)', bod)):
    print('\n%s, >= 8 px from paint: mean number per image with S >= s' % title)
    for g, gn in GN:
        n = len(d[MODES[0][0]][g]); print('  %s (%d images)' % (gn, n))
        print('    s                              | ' + ' | '.join('%6.2f' % s for s in SS))
        if d is res: print('    bound 6 exp(-s)                | ' + ' | '.join('%6.2f' % (6*np.exp(-s)) for s in SS))
        for nm, _, _ in MODES:
            c = np.array([[(x >= s).sum() for s in SS] for x in d[nm][g]])
            print('    %-30s | ' % nm + ' | '.join('%6.2f' % v for v in c.mean(0)))
            if d is res and nm == MODES[2][0]:
                print('    %-30s | ' % '  its standard error' + ' | '.join('%6.2f' % v for v in c.std(0, ddof=1)/np.sqrt(n)))
                print('    %-30s | ' % '  images with at least one' + ' | '.join('%6d' % v for v in (c > 0).sum(0)))
