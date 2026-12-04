"""The inference rebuilt step by step from the round-2 operator, each step with every dev-estimated prior re-estimated
(chain.estimate) and compared with the step before and with round 2 by the paired block bootstrap.
  python3 work/r3/ladder.py CACHE TAG -> work/r3/tables/ladder_TAG.txt ; runs ladder_TAG_<k>"""
import sys, os, pickle, io, contextlib, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import lab, chain, calib
cache, tag = sys.argv[1:3]; out = []
def pr(s):
    print(s, flush=True); out.append(s); open(os.path.join(lab.ROOT, 'work/r3/tables/ladder_%s.txt' % tag), 'w').write('\n'.join(out) + '\n')
SH = {"V": [1.01, 1.03, 1.04, 1.10], "Th": [1.11, 1.07, 1.02, 1.08]}
STEPS = [('0 round-2 operator', None),
         ('1 R3: priors on the mines in view (repaired layout), weighed for c candidates per mine', dict(object_level='max', spacing_mode='r2', place='founder')),
         ('2 R2: + tail shape per band', dict(object_level='max', spacing_mode='r2', place='founder', tail_shape=SH)),
         ('3 R2: + object level (law of the frame\'s objects, one-pass deconvolution)', dict(object_level='level3', obj_group='L', obj_deconv=1, obj_nlaw=None, spacing_mode='r2', place='founder', tail_shape=SH)),
         ('4 R8: + object placed at its best visible member', dict(object_level='level3', obj_group='L', obj_deconv=1, obj_nlaw=None, spacing_mode='r2', place='visible', tail_shape=SH)),
         ('5 R6: + main group, two log-normal laws by border class, gate cv < 0.5', dict(object_level='level3', obj_group='L', obj_deconv=1, obj_nlaw=None, place='visible', tail_shape=SH, layout3=dict(level=None))),
         ('6 R6: + regularity test at 5%', dict(object_level='level3', obj_group='L', obj_deconv=1, obj_nlaw=None, place='visible', tail_shape=SH)),
         ('7 R6: + foreign body', dict(object_level='level3', obj_group='L', obj_deconv=1, obj_nlaw=None, place='visible', tail_shape=SH, layout3=dict(foreign=8.0e-4)))]
prev = None; first = None
def rel(res):
    o = []; buf = io.StringIO()
    with contextlib.redirect_stdout(buf): calib.tables(res, 'r3', o)
    k = [q for q, l in enumerate(o) if l.startswith('objects, final')][0]
    return ' '.join(r.split('|')[2].strip().split(' (')[0].replace(' ', '') for r in o[k + 2:k + 6])
for i, (nm, base) in enumerate(STEPS):
    if base is None: cfg = {}
    else: cfg = chain.estimate(cache, base, 'r3', None, lambda s: None)
    res = lab.run(cache, cfg, keep=True); lab.save(res, 'ladder_%s_%d' % (tag, i)); pickle.dump(cfg, open(os.path.join(lab.ROOT, 'work/r3/cache/cfg_ladder_%s_%d.pkl' % (tag, i)), 'wb'))
    E = lab.errors(res); Es = lab.errors(res, 'L_sensor'); m = lab.matched(res)[0]
    pr('%s' % nm); pr('    sensors %s | final %s (%d) [%s] | misses at 138: %d | reliability of objects (0.2-0.4 ... 0.8-0.95): %s | law applied in %d frames' % (lab.triple(Es), lab.triple(E), E.sum(), lab.by_session(E), m[:, :2].sum(), rel(res), sum(bool(r['spacing'].get('applied')) for r in res.values())))
    if prev is not None:
        for ref, rn in ((prev, 'previous step'), (first, 'round 2')):
            b = lab.boot(lab.errors(ref), E); mm = lab.boot_matched(ref, res)
            pr('    against %s: %+d +- %.1f (by session %s); misses at 138: %+.1f +- %.1f' % (rn, b['D'][0], b['sd'][0], ' / '.join('%+d +- %.1f' % (b['by_session'][j], b['sd_session'][j]) for j in range(3)), mm['D'], mm['sd']))
    prev = res; first = first or res
open(os.path.join(lab.ROOT, 'work/r3/tables/ladder_%s.txt' % tag), 'w').write('\n'.join(out) + '\n')
