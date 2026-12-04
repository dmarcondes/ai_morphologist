"""Reviewer E3 (constants), part (a) for the chain constants: re-run the lab's own estimation chain (work/r3/chain.py
estimate(), stages A, B, C, D0, D) on a COPY of the final candidate tables (cache fin2) inside the mirror built by
reviews/E3_const_setup.py, with the base configuration of cfg_final5 (as work/r3/loso.py reconstructs it, plus the
labelled tail shapes and mines_prior [1, 0.0867]); compare every estimate with cfg_final5 and with PARAMS of
operators/final/model.py (loaded by path); run the re-estimated configuration and count the errors.
The run results handed to the hyper.* estimators are stashed (pickled) in /tmp/revE3/const/stash_*.pkl for the
independent re-estimates (reviews/E3_const_indep.py).
  python3 -B reviews/E3_const_chain.py [nproc]"""
import os, sys, pickle, numpy as np
MR = '/tmp/revE3/const/root'; LAB = '/lab'; ST = '/tmp/revE3/const'
NP = int(sys.argv[1]) if len(sys.argv) > 1 else 2
sys.path.insert(0, MR + '/work/r3'); import lab, hyper, chain
assert lab.ROOT == MR, lab.ROOT
_run = lab.run
lab.run = lambda c, over=None, n_=None, path=None, keep=False, fids=None: _run(c, over, NP, path, keep, fids)
chain.lab.run = lab.run
# stash what the estimators see
def slim(res, what):
    out = {}
    for f, r in res.items():
        d = dict(y=r['y'], x=r['x'], L=r['L'], L_sensor=r['L_sensor'], r=r['r'], band=r['band'])
        if 'cand' in what and r.get('cand') is not None:
            c = r['cand']; d['cand'] = dict(U=c['U'], y=c['y'], x=c['x'], band=c['band'], L=c['L'], r=c['r'], stat=c['stat']); d['um'] = r['par']['um']
        if 'obj' in what: d['obj'] = {k: v for k, v in r['obj'].items() if isinstance(v, np.ndarray)}
        out[f] = d
    return out
_cp, _cpm, _op, _pl, _sl = hyper.cand_priors, hyper.cand_per_mine, hyper.obj_priors, hyper.pattern_law, hyper.spacing_laws
def cp(res, fids, which='r3', G0=None): pickle.dump(slim(res, 'cand'), open(ST + '/stash_A.pkl', 'wb')); return _cp(res, fids, which, G0)
def cpm(res, fids): pickle.dump(slim(res, 'cand'), open(ST + '/stash_B.pkl', 'wb')); return _cpm(res, fids)
def op(res, fids, which='r3', nb=4): pickle.dump(slim(res, 'obj'), open(ST + '/stash_C.pkl', 'wb')); return _op(res, fids, which, nb)
def pl(res, fids, P, split=6): pickle.dump(slim(res, ''), open(ST + '/stash_D.pkl', 'wb')); return _pl(res, fids, P, split)
hyper.cand_priors, hyper.cand_per_mine, hyper.obj_priors, hyper.pattern_law, hyper.spacing_laws = cp, cpm, op, pl, _sl
cfg0 = pickle.load(open(MR + '/work/r3/cache/cfg_final5.pkl', 'rb'))
base = {k: v for k, v in cfg0.items() if k in ('place', 'obj_group', 'obj_nlaw', 'obj_deconv', 'object_level', 'use_active', 'obj_stat')}
base['layout3'] = {k: v for k, v in cfg0['layout3'].items() if k in ('foreign', 'level', 'link', 'min_anchors', 'gate')}
base.update(tail_shape=cfg0['tail_shape'], mines_prior=[1.0, 0.0867])
print('base configuration:', base)
cfg = chain.estimate('fin2', base, 'r3', None, print)
sp = importlib_util = __import__('importlib.util').util.spec_from_file_location('E3_final_model', LAB + '/operators/final/model.py')
FM = __import__('importlib.util').util.module_from_spec(sp); sp.loader.exec_module(FM); PP = FM.PARAMS
def row(name, mine, lab5, par):
    mine = np.ravel(np.array(mine, float)); lab5 = np.ravel(np.array(lab5, float)); par = np.ravel(np.array(par, float))
    print('%-26s re-run %s | cfg_final5 %s | PARAMS %s | max |re-run - cfg_final5| %.2e | max |re-run - PARAMS| %.2e' % (
        name, np.array2string(mine, precision=5, max_line_width=300), np.array2string(lab5, precision=5, max_line_width=300),
        np.array2string(par, precision=5, max_line_width=300), np.abs(mine - lab5).max(), np.abs(mine - par).max()))
l3 = cfg['layout3']; l5 = cfg0['layout3']; sp_ = PP['spacing']
print('\n=== comparison (re-run on the copy | lab cfg_final5 | delivered PARAMS) ===')
row('prior_a', cfg['prior_a'], cfg0['prior_a'], PP['prior_a'])
row('prior_q', cfg['prior_q'], cfg0['prior_q'], PP['prior_q'])
row('unit_c', cfg['unit_c'], cfg0['unit_c'], PP['unit_c'])
row('mines (shape, rate)', (cfg['mines_shape'], cfg['mines_rate']), (cfg0['mines_shape'], cfg0['mines_rate']), PP['mines'])
row('obj_mines', cfg['obj_mines'], cfg0['obj_mines'], PP['mines'])
row('obj_prior_a', cfg['obj_prior_a'], cfg0['obj_prior_a'], PP['obj_prior_a'])
row('obj_prior_q', cfg['obj_prior_q'], cfg0['obj_prior_q'], PP['obj_prior_q'])
row('pattern m', l3['pat']['m'], l5['pat']['m'], sp_['pattern']['m'])
row('pattern s', l3['pat']['s'], l5['pat']['s'], sp_['pattern']['s'])
for nm in ('ans', 'miss'):
    for k in ('m', 's', 'm2', 's2', 'w'): row('spacing.%s.%s' % (nm, k), l3[nm][k], l5[nm][k], sp_[nm][k])
row('tail_shape V', cfg['tail_shape']['V'], cfg0['tail_shape']['V'], PP['tail_shape']['V'])
row('tail_shape Th', cfg['tail_shape']['Th'], cfg0['tail_shape']['Th'], PP['tail_shape']['Th'])
pickle.dump(cfg, open(ST + '/cfg_E3rerun.pkl', 'wb'))
res = lab.run('fin2', cfg, keep=False); E = lab.errors(res); Es = lab.errors(res, 'L_sensor')
print('\nre-estimated configuration on fin2: sensors only %s (%d); final %s (%d) [%s]' % (lab.triple(Es), Es.sum(), lab.triple(E), E.sum(), lab.by_session(E)))
pickle.dump(slim(res, ''), open(ST + '/stash_final.pkl', 'wb'))
res5 = lab.run('fin2', cfg0, keep=False); E5 = lab.errors(res5)
print('lab cfg_final5 on fin2 (copy): final %s (%d) [%s]' % (lab.triple(E5), E5.sum(), lab.by_session(E5)))
