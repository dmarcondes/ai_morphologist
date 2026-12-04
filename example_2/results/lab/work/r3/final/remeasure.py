"""The statistics that were not adopted, measured once more under the FINAL inference (every prior re-estimated by the
chain with the final flags: exponential prior on the number of mines, object level, placement, spacing law with the
test). Each variant is compared with its own reference statistics under the same flags, by the paired block bootstrap.
The variant caches are those of the helpers (work/r3/stats); those of R5, R9, R10 do not contain the registration step.
  python3 work/r3/final/remeasure.py [nproc] -> work/r3/tables/remeasure_final.txt ; runs f_<name>"""
import os, sys, pickle, numpy as np
ROOT = '/lab'; sys.path.insert(0, ROOT + '/work/r3'); import lab, chain
nproc = int(sys.argv[1]) if len(sys.argv) > 1 else 5
_run = lab.run
def run_n(cache, over=None, nproc_=None, path=None, keep=False, fids=None): return _run(cache, over, nproc, path, keep, fids)
lab.run = run_n
TS = {"V": [1.01, 1.03, 1.04, 1.10], "Th": [1.11, 1.07, 1.02, 1.08]}
def flags(**k): return dict(dict(place='visible', obj_group='L', obj_nlaw=None, obj_deconv=1, tail_shape=dict(TS), mines_prior=[1.0, 0.0867]), **k)
def ts_of(name): return pickle.load(open(ROOT + '/work/r3/cache/cfg_%s.pkl' % name, 'rb')).get('tail_shape') or dict(TS)
JOBS = [  # name, cache, flags, reference run (None: is a reference), what
    ('f_base', 'base', flags(), None, 'reference: round-2 statistics (no registration)'),
    ('f_dot', 'dot', flags(sensors=[[["V"]], [["Th"]], [["Dot"]]], use_active=True, q_mono=[False, True, False]), 'f_base', 'R10: lightness extremum as a third sensor in the two smallest bands'),
    ('f_dome', 'dome', flags(use_active=True, scale=dict(dome=True, size=False)), 'f_base', 'R9: dome read at the frame\'s scale as a second visible evidence'),
    ('f_c3D', 'c3dev_D', flags(), None, 'reference of the colour variants (helper\'s build of the delivered colours)'),
    ('f_c3B1', 'c3dev_B1', flags(), 'f_c3D', 'R5 b: whitened deviation Winsorised at the level of the frame'),
    ('f_c3A1', 'c3dev_A1', flags(), 'f_c3D', 'R5 a: pixels at the rails left out of the moments'),
    ('f_reg', 'th_reg', flags(), None, 'reference of the thermal variants (delivered statistic, registered)'),
    ('f_wc', 'th_wc', flags(sensors=[[["V"]], [["Tw"], ["Tc"]]], tail_shape=ts_of('th_wc')), 'f_reg', 'R7 b: warm and cold as exclusive states'),
    ('f_pal', 'th_pal', flags(sensors=[[["V"]], [["Tw"], ["Tc"]]], tail_shape=ts_of('th_pal')), 'f_reg', 'R7 c: palette position, exclusive states'),
]
if __name__ == '__main__':
    out = []; path = ROOT + '/work/r3/tables/remeasure_final.txt'; R = {}
    for name, cache, fl, ref, what in JOBS:
        try:
            cfg = chain.estimate(cache, fl, 'r3', None, lambda s: None); res = _run(cache, cfg, nproc); lab.save(res, name); R[name] = res; E = lab.errors(res); m = lab.matched(res)[0]
            line = '%-7s %s\n        %s (%d) [%s]; misses at 138: %d' % (name, what, lab.triple(E), E.sum(), lab.by_session(E), m[:, :2].sum())
            if ref: line += '\n        ' + '\n        '.join(lab.compare(R[ref], res, ref, name).split('\n')[2:])
        except Exception as e: line = '%-7s %s\n        FAILED: %r' % (name, what, e)
        out.append(line); print(line, flush=True); open(path, 'w').write('\n'.join(out) + '\n')
