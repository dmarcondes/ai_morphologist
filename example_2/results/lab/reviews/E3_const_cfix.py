"""Reviewer E3 (constants): is c = 3.48 a fixed point of the DELIVERED operator? The lab's chain (stage B) measures
c = sum sigma(candidate log-odds) / sum sigma(object log-odds) on runs with object_level 'max' (round-2 objects) and no
spacing law. Here the same ratio is iterated (as stage B does: start 3.48, stop when |change| < 0.05, at most 6 steps) on
the final configuration cfg_final5 (level-3 objects, its priors) with only unit_c changed and the spacing law off (it
does not enter either sum), in the mirror; then the final configuration with that c is counted (nothing re-estimated).
  python3 -B reviews/E3_const_cfix.py [nproc]"""
import sys, pickle, numpy as np
MR = '/tmp/revE3/const/root'; NP = int(sys.argv[1]) if len(sys.argv) > 1 else 2
sys.path.insert(0, MR + '/work/r3'); import lab
assert lab.ROOT == MR
cfg = pickle.load(open(MR + '/work/r3/cache/cfg_final5.pkl', 'rb')); sig = lambda v: 1 / (1 + np.exp(-np.clip(v, -50, 50)))
def ratio(c, level):
    res = lab.run('fin2', dict(cfg, unit_c=c, spacing_mode='none', **({} if level == 'level3' else dict(object_level='max'))), NP, keep=True)
    return sum(sig(r['cand']['L']).sum() for r in res.values()) / sum(sig(r['L_sensor']).sum() for r in res.values())
print('object_level max (lab stage B definition), c = 3.48 -> ratio %.4f' % ratio(3.48, 'max'))
c = 3.48
for it in range(6):
    c2 = ratio(c, 'level3'); print('level-3 objects (delivered): c assumed %.2f -> ratio %.4f' % (c, c2))
    if abs(c2 - c) < 0.05: c = round(c2, 2); break
    c = round(c2, 2)
print('fixed point on the delivered object level: c = %.2f' % c)
res = lab.run('fin2', dict(cfg, unit_c=c), NP); E = lab.errors(res); E0 = lab.errors(lab.run('fin2', cfg, NP)); b = lab.boot(E0, E)
print('final configuration with c = %.2f (nothing else re-estimated): %s (%d) ; minus final (c = 3.48): %+d +- %.1f' % (c, lab.triple(E), E.sum(), b['D'][0], b['sd'][0]))
