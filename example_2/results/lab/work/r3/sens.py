"""Sensitivity of the final configuration to its constants: each row changes one constant (nothing else re-estimated),
answers every dev frame from the cached candidate tables and reports the triple with the paired block bootstrap of
the difference with the final configuration.  python3 work/r3/sens.py CACHE CFG [nproc] -> work/r3/tables/sens_CFG.txt"""
import os, sys, pickle, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import lab
cache, cfgn = sys.argv[1:3]; nproc = int(sys.argv[3]) if len(sys.argv) > 3 else 4
cfg = pickle.load(open(os.path.join(lab.ROOT, 'work/r3/cache/cfg_%s.pkl' % cfgn), 'rb')); l3 = cfg['layout3']
def sp(f): return dict(prior_a=tuple((1 + (s - 1) * f, r * f) for s, r in cfg['prior_a']), prior_q=tuple((1 + (x - 1) * f, 1 + (y - 1) * f) for x, y in cfg['prior_q']))
def so(f): return dict(obj_prior_a=(1 + (cfg['obj_prior_a'][0] - 1) * f, cfg['obj_prior_a'][1] * f), obj_prior_q=(1 + (cfg['obj_prior_q'][0] - 1) * f, 1 + (cfg['obj_prior_q'][1] - 1) * f))
def L3(**k): return dict(layout3=dict(l3, **k))
def mines(mean): return dict(mines_rate=1.0 / mean, obj_mines=(1.0, 1.0 / mean))
ROWS = [('final configuration', {}),
        ('tail = top 20% of the list', dict(tail_frac=0.2)), ('tail = top 40%', dict(tail_frac=0.4)),
        ('tail at least 25 values', dict(tail_min=25)), ('tail at least 60 values', dict(tail_min=60)),
        ('largest 50% of the excesses censored', dict(tail_keep=0.5)), ('largest 10% censored', dict(tail_keep=0.9)),
        ('tail shape 1 in every list (exponential excesses)', dict(tail_shape=None)),
        ('tail shapes moved by -0.03', dict(tail_shape={k: [x - 0.03 for x in v] for k, v in cfg['tail_shape'].items()})),
        ('tail shapes moved by +0.03', dict(tail_shape={k: [x + 0.03 for x in v] for k, v in cfg['tail_shape'].items()})),
        ('s_ref = 1.5', dict(s_ref=1.5)), ('s_ref = 3', dict(s_ref=3.0)),
        ('link at log-odds -1', dict(link=-1.0)), ('link at log-odds -3', dict(link=-3.0)),
        ('band pseudo-count 0.1', dict(band_smooth=0.1)), ('band pseudo-count 1', dict(band_smooth=1.0)),
        ('candidate priors of a, q at half weight', sp(0.5)), ('candidate priors of a, q at double weight', sp(2.0)), ('candidate priors at one tenth', sp(0.1)),
        ('visible q: flat prior, predictive form Beta(2, 2) (referee M)', dict(prior_q=((2.0, 2.0), cfg['prior_q'][1]))),
        ('candidates per mine c = 2.5', dict(unit_c=2.5)), ('c = 4.5', dict(unit_c=4.5)), ('c = 1 (candidates counted as mines)', dict(unit_c=1.0)),
        ('mean number of mines in view 5.8 (half)', mines(5.77)), ('mean number of mines 23 (double)', mines(23.08)),
        ('object priors of a, q at half weight', so(0.5)), ('object priors at double weight', so(2.0)), ('object priors at one tenth', so(0.1)),
        ('object law: no second pass (law of all objects)', dict(obj_deconv=0)), ('object law: a second pass', dict(obj_deconv=2)),
        ('object placed at its best visible member (R8)', dict(place='visible')),
        ('thermal q free across bands', dict(q_mono=(False, False))),
        ('spacing: at least 3 hanging anchors', L3(min_anchors=3)), ('spacing: at least 6', L3(min_anchors=6)),
        ('spacing: prior probability of a pattern 0.1', L3(pat=dict(l3.get('pat') or {}, prior=0.1))), ('spacing: prior 0.25', L3(pat=dict(l3.get('pat') or {}, prior=0.25))), ('spacing: prior 0.75', L3(pat=dict(l3.get('pat') or {}, prior=0.75))),
        ('spacing: likelihood ratio of the pattern capped at 20', L3(pat=dict(l3.get('pat') or {}, cap=20.0))),
        ('spacing: the test at the 5% level in place of the posterior probability (same laws)', L3(gate=None)),
        ('spacing: groups linked at 2 spacings', L3(link=2.0)), ('spacing: linked at 4 spacings', L3(link=4.0)),
        ('spacing: one pass (no growth)', L3(max_iter=1)),
        ('spacing: one law for all objects (that of answered mines)', L3(miss=l3['ans'])),
        ('no spacing law', dict(spacing_mode='none'))]
if __name__ == '__main__':
    out = []; ref = None; EA = None; path = os.path.join(lab.ROOT, 'work/r3/tables/sens_%s.txt' % cfgn)
    for nm, over in ROWS:
        res = lab.run(cache, dict(cfg, **over), nproc); E = lab.errors(res); Es = lab.errors(res, 'L_sensor')
        if ref is None: ref = res; EA = E; d = ''
        else:
            b = lab.boot(EA, E); m = lab.boot_matched(ref, res, B=300); d = ' | difference %+d +- %.1f ; misses at 138: %+.1f +- %.1f' % (b['D'][0], b['sd'][0], m['D'], m['sd'])
        out.append('%-62s sensors %s | final %s (%d)%s' % (nm, lab.triple(Es), lab.triple(E), E.sum(), d)); print(out[-1], flush=True); open(path, 'w').write('\n'.join(out) + '\n')
