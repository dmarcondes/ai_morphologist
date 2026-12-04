"""E3 copy of work/r3/final/gate_tests.py: output to /tmp/revE3/spacing/labcopy, 3 processes. Run: python3 reviews/E3_spacing_labcopy_gate_tests.py final3 final5 fin2"""
"""The gate of the spacing law, two forms on the same sensor stage: the test at the 5% level (configuration A) and the
posterior probability of a pattern (configuration B), each with its own estimated laws: on the true positions, with the
anchors moved to random non-overlapping places, sheared and staggered, and with the unanswered objects mirrored (M).
After work/r3/r6.py.  python3 work/r3/final/gate_tests.py CFG_A CFG_B [CACHE] -> work/r3/tables/gate_tests_A__B.txt"""
import sys, os, pickle, numpy as np
ROOT = '/lab'; sys.path.insert(0, ROOT + '/work/r3'); import lab, labels
na, nb = sys.argv[1:3]; cache = sys.argv[3] if len(sys.argv) > 3 else 'fin2'; M = lab.model(); out = []; T = lab.targets()
def pr(s): print(s, flush=True); out.append(s)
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
for name in (na, nb):
    cfg = pickle.load(open(ROOT + '/work/r3/cache/cfg_%s.pkl' % name, 'rb')); P = lab.params(cfg); lp = dict(P['layout3']); res0 = lab.run(cache, dict(cfg, spacing_mode='none'), 3)
    LAB = {f: labels.point_labels(f, res0[f]['y'], res0[f]['x'], T[f][0], 'r3')[0] for f in lab.FIDS}
    def apply(lp, mod=None, seed=0):
        res = {}; rng = np.random.default_rng(seed)
        for f in lab.FIDS:
            r = res0[f]; y, x = (r['y'], r['x']) if mod is None else mod(f, r['y'].copy(), r['x'].copy(), r['L_sensor'], r['r'], rng)
            L, info = M.spacing3(y, x, r['L_sensor'], r['r'], (512, 640), lp); res[f] = dict(r, L=L, spacing=info)
        return res
    def summary(res, tag):
        E = lab.errors(res); adm = np.zeros(4, int); rem = np.zeros(4, int); pp = [r['spacing'].get('p_pattern', 1.0 if r['spacing'].get('applied') else 0.0) for r in res.values()]
        for f in lab.FIDS:
            s = res[f]['L_sensor'] >= 0; a = res[f]['L'] >= 0; l = LAB[f]
            for k, code in enumerate((2, 1, 0, -1)): adm[k] += ((~s) & a & ((l == code) | ((code == 2) & (l == 3)))).sum(); rem[k] += (s & ~a & ((l == code) | ((code == 2) & (l == 3)))).sum()
        pr('  %-52s %s (%d) [%s]; P(pattern): mean %.2f, above 1/2 in %d frames; admitted boxed/unboxed mine/no mine/unknown %s; removed %s' % (tag, lab.triple(E), E.sum(), lab.by_session(E), np.mean(pp), sum(p > 0.5 for p in pp), '/'.join(map(str, adm)), '/'.join(map(str, rem))))
        return E, res
    pr('== configuration %s: gate %s' % (name, 'posterior probability of a pattern (prior %.2f)' % lp['pat']['prior'] if lp.get('gate') == 'bayes' else 'test at the %g level' % lp['level']))
    E0, _ = summary(apply(dict(lp, min_anchors=10 ** 6)), 'no spacing law'); Et, rt = summary(apply(lp), 'true positions')
    Er, _ = summary(apply(lp, rand_anchors, 1), 'anchors moved to random non-overlapping places'); summary(apply(lp, shear), 'anchors sheared and staggered'); summary(apply(lp, mirror), 'unanswered objects mirrored through the centre')
    b = lab.boot(E0, Et); b2 = lab.boot(E0, Er); pr('  law against no law: %+d +- %.1f (by session %s); random anchors against no law: %+d +- %.1f' % (b['D'][0], b['sd'][0], ' / '.join('%+d +- %.1f' % (b['by_session'][i], b['sd_session'][i]) for i in range(3)), b2['D'][0], b2['sd'][0]))
    r43 = rt['f0043']; j = np.argmin((r43['y'] - 30) ** 2 + (r43['x'] - 482) ** 2); pr('  the person of f0043: sensors %.2f, final %.2f; P(pattern) in that frame %.3f' % (r43['L_sensor'][j], r43['L'][j], r43['spacing'].get('p_pattern', float(bool(r43['spacing'].get('applied'))))))
    if lp.get('gate') == 'bayes':
        for pr_ in (0.1, 0.25, 0.75):
            E, _ = summary(apply(dict(lp, pat=dict(lp['pat'], prior=pr_))), 'prior of a pattern %.2f, true positions' % pr_); summary(apply(dict(lp, pat=dict(lp['pat'], prior=pr_)), rand_anchors, 1), 'prior %.2f, random anchors' % pr_)
    open('/tmp/revE3/spacing/labcopy/gate_tests_%s__%s.txt' % (na, nb), 'w').write('\n'.join(out) + '\n')
