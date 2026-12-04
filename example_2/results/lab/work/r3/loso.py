"""Leave one session out, for every number the operator takes from the dev targets: the model R weight tables, the
tail shapes, the priors of both mixtures, the candidates per mine, the mean number of mines in view and the spacing
laws are estimated on two sessions and the third is answered with them.
  python3 work/r3/loso.py CACHE_LO CFGNAME -> work/r3/tables/loso_CFGNAME.txt
CACHE_LO: candidate tables in which each frame used the weight tables estimated without its session."""
import sys, os, pickle, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import lab, chain
cache, name = sys.argv[1:3]; cfg0 = pickle.load(open(os.path.join(lab.ROOT, 'work/r3/cache/cfg_%s.pkl' % name), 'rb')); out = []
def pr(s): print(s, flush=True); out.append(s); open(os.path.join(lab.ROOT, 'work/r3/tables/loso_%s.txt' % name), 'w').write('\n'.join(out) + '\n')
TS = pickle.load(open(os.path.join(lab.ROOT, 'work/r3/cache/tailshape_base.pkl'), 'rb')); MEAN = dict(morning=11.38, noon=11.69, afternoon=11.54)   # work/r3/tables/mines_in_view_repaired.txt
base = {k: v for k, v in cfg0.items() if k in ('place', 'obj_group', 'obj_nlaw', 'obj_deconv', 'object_level', 'use_active', 'obj_stat')}
base['layout3'] = {k: v for k, v in cfg0['layout3'].items() if k in ('foreign', 'level', 'link', 'min_anchors', 'gate')}
ref = lab.run(cache if False else sys.argv[3] if len(sys.argv) > 3 else cache, cfg0); Eref = lab.errors(ref); tot = np.zeros(3, int); tots = np.zeros(3, int); res_all = {}
for si, S in enumerate(lab.SE):
    fids = [f for f in lab.FIDS if lab.session(f) != S]
    b = dict(base, tail_shape={'V': TS['loso_lab'][si, 0].tolist(), 'Th': TS['loso_lab'][si, 1].tolist()}, mines_prior=[1.0, 1.0 / MEAN[S]])
    cfg = chain.estimate(cache, b, 'r3', fids, lambda s: None); res = lab.run(cache, cfg); E = lab.errors(res); Es = lab.errors(res, 'L_sensor'); m = lab.SIDX == si
    tot += E[m].sum(0); tots += Es[m].sum(0); res_all.update({f: res[f] for f in lab.FIDS if lab.session(f) == S})
    pr('held out %s: sensors only %d/%d/%d ; final %d/%d/%d ; with the all-frames estimates %d/%d/%d ; c = %.2f ; priors a_V Gamma(%.1f, %.1f), a_Th Gamma(%.1f, %.1f), object a Gamma(%.1f, %.1f)' % (
        (S,) + tuple(Es[m].sum(0)) + tuple(E[m].sum(0)) + tuple(Eref[m].sum(0)) + (cfg['unit_c'],) + tuple(cfg['prior_a'][0]) + tuple(cfg['prior_a'][1]) + tuple(cfg['obj_prior_a'])))
Eh = lab.errors(res_all); b = lab.boot(Eref, Eh)
pr('all three held out: sensors only %d/%d/%d ; final %d/%d/%d (%d) ; all-frames estimates %s (%d) ; difference %+d +- %.1f' % (tuple(tots) + tuple(tot) + (tot.sum(), lab.triple(Eref), Eref.sum(), b['D'][0], b['sd'][0])))
lab.save(res_all, 'loso_' + name)
