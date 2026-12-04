"""Port check: the clean final model (work/r3/final/model.py or operators/final/model.py) against the staging pipeline.
  python3 work/r3/final/port_check.py infer [MODEL]   inference of the final model on the cached candidate tables 'fin2' with
                                                       the exact constants of cfg_final5 vs the staging run 'final5'
  python3 work/r3/final/port_check.py cand [MODEL]    candidates of the final model on every 12th frame vs the cache 'fin2'
"""
import os, sys, pickle, numpy as np
ROOT = '/lab'; sys.path.insert(0, ROOT + '/work/r3'); import lab
mode = sys.argv[1]; path = sys.argv[2] if len(sys.argv) > 2 else ROOT + '/work/r3/final/op/model.py'
M = lab.load_module(path, 'final_model'); cfg = pickle.load(open(ROOT + '/work/r3/cache/cfg_final5.pkl', 'rb'))
def exact():
    P = dict(M.PARAMS); l3 = cfg['layout3']
    P.update(prior_a=cfg['prior_a'], prior_q=cfg['prior_q'], unit_c=cfg['unit_c'], mines=(cfg['mines_shape'], cfg['mines_rate']),
             obj_prior_a=tuple(cfg['obj_prior_a']), obj_prior_q=tuple(cfg['obj_prior_q']), tail_shape=cfg['tail_shape'],
             spacing=dict(P['spacing'], ans=l3['ans'], miss=l3['miss'], pattern=dict(l3['pat'])))
    return P
if mode == 'infer':
    C = lab.load_cache('fin2'); ref = lab.load('final5'); P = exact(); worst = 0; nd = 0
    for f in lab.FIDS:
        out = M.infer(C['T'][f], C['names'], (512, 640), P); r = ref[f]
        if len(out) != len(r['y']): print(f, 'different number of objects', len(out), len(r['y'])); nd += 1; continue
        a = out[np.lexsort((out[:, 1], out[:, 0]))]; b = np.column_stack([r['y'], r['x'], r['L']]); b = b[np.lexsort((b[:, 1], b[:, 0]))]
        d = np.abs(a - b).max(); worst = max(worst, d)
        if d > 1e-6: print(f, 'max difference', d); nd += 1
    print('frames that differ: %d of %d; largest difference %.2e' % (nd, len(lab.FIDS), worst))
    res = {f: (lambda o: dict(y=o[:, 0], x=o[:, 1], L=o[:, 2]))(M.infer(C['T'][f], C['names'], (512, 640), M.PARAMS)) for f in lab.FIDS}
    E = lab.errors(res); print('with the rounded constants of the file:', lab.triple(E), '|', lab.by_session(E))
else:
    C = lab.load_cache('fin2'); sc = pickle.load(open(ROOT + '/work/r3/cache/statcfg_fin2.pkl', 'rb')); P = dict(M.PARAMS)
    print('statistics config of the cache:', {k: sc[k] for k in sc if k in ('prior_a', 'prior_q', 'unit_c', 'register', 'weights')})
    P.update(prior_a=sc['prior_a'], prior_q=sc['prior_q'], unit_c=sc['unit_c'])
    for f in lab.FIDS[::12]:
        d = ROOT + '/data/' + f; T, names = M.candidates(np.load(d + '/rgb.npy'), np.load(d + '/lwir.npy'), P); T0 = C['T'][f]
        if T.shape != T0.shape: print(f, 'shape', T.shape, T0.shape); continue
        k = lambda X: X[np.lexsort((X[:, 1], X[:, 0], X[:, 2], X[:, 4], X[:, 3]))]
        print(f, T.shape, 'max difference %.2e' % np.abs(k(T) - k(T0)).max())
