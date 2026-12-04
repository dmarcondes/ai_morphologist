"""LOSO driver: re-run, for each held-out session, the lab's two-session estimation exactly as lab/work/r3/loso.py:8-17
(same base flags taken from cfg_final5, same tail shapes TS['loso_lab'][si], same mines_prior [1, 1/MEAN[S]], same
chain.estimate on cache fin2), from the copy of the lab's code in code/ (reads the lab in place, writes only to out/).
Then answer the held-out session with the staging operator (as loso.py:17) and print the lab's log line format.
Writes params_heldout_<S>.json (overrides for operators/final/model.py PARAMS) and out/cache/cfg_loso_<S>.pkl.
  python3 -B run_folds.py [session ...]"""
import os, sys, json, pickle, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, 'code'))
import lab, chain
cache = 'fin2'; name = 'final5'                                          # lab/work/r3/final/suite1.sh:23
cfg0 = pickle.load(open(os.path.join(lab.ROOT, 'work/r3/cache/cfg_%s.pkl' % name), 'rb'))
TS = pickle.load(open(os.path.join(lab.ROOT, 'work/r3/cache/tailshape_base.pkl'), 'rb')); MEAN = dict(morning=11.38, noon=11.69, afternoon=11.54)
base = {k: v for k, v in cfg0.items() if k in ('place', 'obj_group', 'obj_nlaw', 'obj_deconv', 'object_level', 'use_active', 'obj_stat')}
base['layout3'] = {k: v for k, v in cfg0['layout3'].items() if k in ('foreign', 'level', 'link', 'min_anchors', 'gate')}
F = lambda v: [float(x) for x in v]
def overrides(cfg):
    l3 = cfg['layout3']; sp = lambda d: dict(m=float(d['m']), s=float(d['s']), m2=float(d['m2']), s2=float(d['s2']), w=F(d['w']))
    assert tuple(cfg['obj_mines']) == (cfg['mines_shape'], cfg['mines_rate'])
    return dict(tail_shape=dict(V=F(cfg['tail_shape']['V']), Th=F(cfg['tail_shape']['Th'])),
                prior_a=[F(p) for p in cfg['prior_a']], prior_q=[F(p) for p in cfg['prior_q']], unit_c=float(cfg['unit_c']),
                mines=[float(cfg['mines_shape']), float(cfg['mines_rate'])],
                obj_prior_a=F(cfg['obj_prior_a']), obj_prior_q=F(cfg['obj_prior_q']),
                spacing=dict(pattern=dict(m=F(l3['pat']['m']), s=F(l3['pat']['s'])), ans=sp(l3['ans']), miss=sp(l3['miss'])))
out = []
def pr(s): print(s, flush=True); out.append(s); open(os.path.join(lab.OUT, 'tables', 'loso_folds.txt'), 'a').write(s + '\n')
for si, S in enumerate(lab.SE):
    if len(sys.argv) > 1 and S not in sys.argv[1:]: continue
    fids = [f for f in lab.FIDS if lab.session(f) != S]; te = [f for f in lab.FIDS if lab.session(f) == S]
    b = dict(base, tail_shape={'V': TS['loso_lab'][si, 0].tolist(), 'Th': TS['loso_lab'][si, 1].tolist()}, mines_prior=[1.0, 1.0 / MEAN[S]])
    cfg = chain.estimate(cache, b, 'r3', fids, lambda s: pr('  [%s] %s' % (S, s)))
    pickle.dump(cfg, open(os.path.join(lab.OUT, 'cache', 'cfg_loso_%s.pkl' % S), 'wb'))
    json.dump(overrides(cfg), open(os.path.join(HERE, 'params_heldout_%s.json' % S), 'w'), indent=1)
    res = lab.run(cache, cfg, fids=te); E = lab.errors(res); Es = lab.errors(res, 'L_sensor')
    pr('held out %s: sensors only %d/%d/%d ; final %d/%d/%d ; c = %.2f ; priors a_V Gamma(%.1f, %.1f), a_Th Gamma(%.1f, %.1f), object a Gamma(%.1f, %.1f)' % (
        (S,) + tuple(Es.sum(0)) + tuple(E.sum(0)) + (cfg['unit_c'],) + tuple(cfg['prior_a'][0]) + tuple(cfg['prior_a'][1]) + tuple(cfg['obj_prior_a'])))
