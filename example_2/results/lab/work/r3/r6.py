"""R6: the spacing law taken apart and tested where it can fail.  python3 work/r3/r6.py CFG_NAME -> work/r3/tables/r6_CFG.txt
(CFG_NAME: a configuration saved by chain/quick, e.g. ref3; its sensor stage is run once and the spacing step varied.)
Parts: (1) ladder: no law / gate cv < 0.5 / test at 5% / + foreign body; one weight of the wide part for all border
classes against one per class; (2) what the law admits and removes, by label; (3) tests on anchors without a pattern:
random non-overlapping anchors, sheared anchors, and referee M's mirror test (unanswered objects mirrored)."""
import sys, os, pickle, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import lab, labels
name = sys.argv[1]; cfg = pickle.load(open(os.path.join(lab.ROOT, 'work/r3/cache/cfg_%s.pkl' % name), 'rb')); cache = sys.argv[2] if len(sys.argv) > 2 else 'base'
M = lab.model(); P = lab.params(cfg); out = []
def pr(s): print(s); out.append(s)
res0 = lab.run(cache, dict(cfg, spacing_mode='none'), keep=False); T = lab.targets()
LAB = {f: labels.point_labels(f, res0[f]['y'], res0[f]['x'], T[f][0], 'r3')[0] for f in lab.FIDS}
def apply(lp, mod=None, seed=0):
    """spacing step on every frame with layout parameters lp; mod(f, y, x, L, r, rng) -> (y, x) may move objects"""
    res = {}; rng = np.random.default_rng(seed)
    for f in lab.FIDS:
        r = res0[f]; y, x = (r['y'], r['x']) if mod is None else mod(f, r['y'].copy(), r['x'].copy(), r['L_sensor'], r['r'], rng)
        L, info = M.spacing3(y, x, r['L_sensor'], r['r'], (512, 640), lp); res[f] = dict(r, L=L, spacing=info)
    return res
def summary(res, tag):
    E = lab.errors(res); app = sum(bool(r['spacing'].get('applied')) for r in res.values()); adm = np.zeros(4, int); rem = np.zeros(4, int)
    for f in lab.FIDS:
        s = res[f]['L_sensor'] >= 0; a = res[f]['L'] >= 0; l = LAB[f]
        for k, code in enumerate((2, 1, 0, -1)): adm[k] += ((~s) & a & ((l == code) | ((code == 2) & (l == 3)))).sum(); rem[k] += (s & ~a & ((l == code) | ((code == 2) & (l == 3)))).sum()
    pr('%-58s %s (%d) [%s] applied in %d frames; admitted boxed/unboxed mine/no mine/unknown %s; removed %s' % (tag, lab.triple(E), E.sum(), lab.by_session(E), app, '/'.join(map(str, adm)), '/'.join(map(str, rem))))
    return E
lp = dict(P['layout3']); wm = lambda law: dict(law, w=(float(np.mean(law['w'])),) * 3)
pr('== 1. ladder (the sensor stage is that of %s)' % name)
E0 = summary(apply(dict(lp, min_anchors=10 ** 6)), 'no spacing law')
Eg = summary(apply(dict(lp, level=None, foreign=0.0)), 'gate of round 2 (cv < 0.5), no foreign body')
Et = summary(apply(dict(lp, foreign=0.0)), 'test of regularity at 5%, no foreign body'); rt = apply(dict(lp, foreign=0.0))
Ef = summary(apply(dict(lp, foreign=8.0e-4)), 'test at 5%, foreign bodies 8e-4 per mine'); rf = apply(dict(lp, foreign=8.0e-4))
Ee = summary(apply(dict(lp, foreign=8.0e-4, ans=wm(lp['ans']), miss=wm(lp['miss']))), 'same, one weight for all border classes (no edge)')
for tag, A, B in (('gate -> test at 5%', Eg, Et), ('no law -> law with the test', E0, Et), ('foreign body', Et, Ef), ('edge classes (with - without)', Ee, Ef)):
    b = lab.boot(A, B); pr('   %s: difference of the equal-cost count %+d +- %.1f; by session %s' % (tag, b['D'][0], b['sd'][0], ' / '.join('%+d +- %.1f' % (b['by_session'][i], b['sd_session'][i]) for i in range(3))))
r43 = rf['f0043']; j = np.argmin((r43['y'] - 30) ** 2 + (r43['x'] - 482) ** 2); j0 = np.argmin((rt['f0043']['y'] - 30) ** 2 + (rt['f0043']['x'] - 482) ** 2)
pr('   the person of f0043 (30, 482): sensors %.2f; with the law, no foreign body %.2f; with the foreign body %.2f; law applied in f0043: %s (%s)' % (r43['L_sensor'][j], rt['f0043']['L'][j0], r43['L'][j], r43['spacing'].get('applied'), r43['spacing'].get('why', '')))
# border: answered/unanswered boxed objects near the border
pr('== 2. boxed objects the sensors do not answer, by distance to the border in spacings (final configuration): admitted / all')
for tagc, rr in (('with edge classes', rf), ('one weight', apply(dict(lp, foreign=8.0e-4, ans=wm(lp['ans']), miss=wm(lp['miss']))))):
    c = np.zeros((3, 2), int)
    for f in lab.FIDS:
        r = rr[f]
        if not r['spacing'].get('applied'): continue
        d0 = r['spacing']['d0']; bd = np.minimum(np.minimum(r['y'], 511 - r['y']), np.minimum(r['x'], 639 - r['x'])) / d0; k = np.searchsorted([0.5, 1.0], bd, side='right')
        m = (LAB[f] == 2) & (r['L_sensor'] < 0) & (r['L_sensor'] > -4)
        for q in range(3): c[q, 0] += (m & (k == q) & (r['L'] >= 0)).sum(); c[q, 1] += (m & (k == q)).sum()
    pr('   %s: border < 0.5 d0: %d/%d; 0.5-1: %d/%d; > 1: %d/%d' % (tagc, c[0, 0], c[0, 1], c[1, 0], c[1, 1], c[2, 0], c[2, 1]))
pr('== 3. anchors without a pattern (law with the test at 5% and the foreign body; unanswered objects stay where they are unless said)')
lpf = dict(lp, foreign=8.0e-4)
def rand_anchors(f, y, x, L, r, rng):
    A = np.nonzero(L >= 0)[0]; h = 2 * np.median(r[A]) if len(A) else 0; pts = []
    for i in A:
        for _ in range(500):
            c = rng.random(2) * [512, 640]
            if all(np.hypot(c[0] - p[0], c[1] - p[1]) >= h for p in pts): break
        pts.append(c); y[i], x[i] = c
    return y, x
def shear(f, y, x, L, r, rng):
    A = L >= 0; x2 = x.copy(); x2[A] = (x[A] + 0.6 * (y[A] - 256)) % 640; y2 = y.copy(); y2[A] = (y[A] * 0.7 + 0.3 * 512 * ((x[A] // 80) % 2)) % 512; return y2, x2
def mirror(f, y, x, L, r, rng):
    U = L < 0; y[U] = 511 - y[U]; x[U] = 639 - x[U]; return y, x
summary(apply(lpf), 'true positions')
summary(apply(lpf, rand_anchors, 1), 'anchors moved to random non-overlapping places')
summary(apply(lpf, shear), 'anchors sheared and staggered')
summary(apply(lpf, mirror), 'unanswered objects mirrored through the centre (M)')
summary(apply(dict(lpf, level=None), rand_anchors, 1), 'random anchors under the round-2 gate (cv < 0.5)')
open(os.path.join(lab.ROOT, 'work/r3/tables/r6_%s.txt' % name), 'w').write('\n'.join(out) + '\n')
