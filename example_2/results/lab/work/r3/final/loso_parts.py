"""Which dev-estimated numbers carry the cost of leaving a session out? For each session the full chain is estimated on
the other two (as work/r3/loso.py); then the session is answered with the all-frames configuration in which ONE family
of numbers is replaced by its two-session estimate: tail shapes; candidate priors and c; object priors; spacing laws;
mean number of mines; and all of them (= loso.py). Paired block bootstrap against the all-frames configuration.
Extra rows: the all-frames configuration with the priors of both mixtures at half weight and at a quarter, held out
likewise (two-session estimates, weight reduced), to see whether a weaker prior transfers better.
  python3 work/r3/final/loso_parts.py CACHE CFGNAME [nproc] -> work/r3/tables/loso_parts_CFGNAME.txt"""
import sys, os, pickle, numpy as np
ROOT = '/lab'; sys.path.insert(0, ROOT + '/work/r3'); import lab, chain
cache, name = sys.argv[1:3]; nproc = int(sys.argv[3]) if len(sys.argv) > 3 else 4
_run = lab.run
lab.run = lambda c, over=None, n_=None, path=None, keep=False, fids=None: _run(c, over, nproc, path, keep, fids)
cfg0 = pickle.load(open(ROOT + '/work/r3/cache/cfg_%s.pkl' % name, 'rb')); TS = pickle.load(open(ROOT + '/work/r3/cache/tailshape_base.pkl', 'rb')); MEAN = dict(morning=11.38, noon=11.69, afternoon=11.54)
base = {k: v for k, v in cfg0.items() if k in ('place', 'obj_group', 'obj_nlaw', 'obj_deconv', 'object_level')}; base['layout3'] = {k: v for k, v in cfg0['layout3'].items() if k in ('foreign', 'level', 'link', 'min_anchors', 'gate')}
def weak(cfg, f):
    c = dict(cfg); c['prior_a'] = tuple((1 + (s - 1) * f, r * f) for s, r in cfg['prior_a']); c['prior_q'] = tuple((1 + (x - 1) * f, 1 + (y - 1) * f) for x, y in cfg['prior_q'])
    c['obj_prior_a'] = (1 + (cfg['obj_prior_a'][0] - 1) * f, cfg['obj_prior_a'][1] * f); c['obj_prior_q'] = (1 + (cfg['obj_prior_q'][0] - 1) * f, 1 + (cfg['obj_prior_q'][1] - 1) * f); return c
FAM = {'tail shapes': ['tail_shape'], 'candidate priors and c': ['prior_a', 'prior_q', 'unit_c'], 'object priors': ['obj_prior_a', 'obj_prior_q'], 'spacing laws': ['layout3'],
       'mean number of mines': ['mines_shape', 'mines_rate', 'obj_mines'], 'all (leave one session out)': None}
ROWS = list(FAM) + ['all, priors of both mixtures at half weight', 'all, priors at a quarter', 'all, tail shape 1 (no shape estimated)']
res = {k: {} for k in ROWS}; ref = _run(cache, cfg0, nproc); ref_w = {0.5: _run(cache, weak(cfg0, 0.5), nproc), 0.25: _run(cache, weak(cfg0, 0.25), nproc), 'k1': _run(cache, dict(cfg0, tail_shape=None), nproc)}
for si, S in enumerate(lab.SE):
    tr = [f for f in lab.FIDS if lab.session(f) != S]; te = [f for f in lab.FIDS if lab.session(f) == S]
    b = dict(base, tail_shape={'V': TS['loso_lab'][si, 0].tolist(), 'Th': TS['loso_lab'][si, 1].tolist()}, mines_prior=[1.0, 1.0 / MEAN[S]]); lo = chain.estimate(cache, b, 'r3', tr, lambda s: None)
    for k, keys in FAM.items():
        cfg = dict(lo) if keys is None else dict(cfg0, **{q: lo[q] for q in keys}); res[k].update(_run(cache, cfg, nproc, fids=te))
    res['all, priors of both mixtures at half weight'].update(_run(cache, weak(lo, 0.5), nproc, fids=te)); res['all, priors at a quarter'].update(_run(cache, weak(lo, 0.25), nproc, fids=te))
    b1 = dict(b); b1.pop('tail_shape'); lo1 = chain.estimate(cache, b1, 'r3', tr, lambda s: None); res['all, tail shape 1 (no shape estimated)'].update(_run(cache, lo1, nproc, fids=te))
    print('done', S, flush=True)
E0 = lab.errors(ref); out = ['all-frames estimates: %s (%d) [%s]' % (lab.triple(E0), E0.sum(), lab.by_session(E0)), 'family replaced by its two-session estimate | held-out triple | by session | minus all-frames: sum +- sd ; misses at 138']
for k in ROWS:
    E = lab.errors(res[k]); A = ref
    if 'half' in k: A = ref_w[0.5]
    if 'quarter' in k: A = ref_w[0.25]
    if 'shape 1' in k: A = ref_w['k1']
    EA = lab.errors(A); b = lab.boot(EA, E); m = lab.boot_matched(A, res[k], B=400); b0 = lab.boot(E0, E)
    out.append('%-46s | %s (%d) | %s | %+d +- %.1f ; %+.1f +- %.1f%s' % (k, lab.triple(E), E.sum(), lab.by_session(E), b['D'][0], b['sd'][0], m['D'], m['sd'],
               '' if A is ref else ' (against the same weights estimated on all frames: %s (%d)); against the final operator %+d +- %.1f' % (lab.triple(EA), EA.sum(), b0['D'][0], b0['sd'][0])))
    open(ROOT + '/work/r3/tables/loso_parts_%s.txt' % name, 'w').write('\n'.join(out) + '\n')
print('\n'.join(out)); pickle.dump({k: {f: np.column_stack([r['y'], r['x'], r['L']]) for f, r in v.items()} for k, v in res.items()}, open(ROOT + '/work/r3/cache/loso_parts_%s.pkl' % name, 'wb'))
