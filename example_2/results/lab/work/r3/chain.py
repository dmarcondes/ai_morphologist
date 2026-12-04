"""Round-3 chain: every dev-estimated parameter (kind E) estimated in order from the cached candidate tables, and
the resulting configuration. With `--out SESSION` the estimates use the other two sessions (leave one session out).
  python3 work/r3/chain.py CACHE NAME [--layout r2|r3] [--out morning|noon|afternoon] [k=v ...]
-> work/r3/cache/cfg_NAME.pkl (overrides for lab.run), work/r3/tables/chain_NAME.txt"""
import os, sys, json, pickle, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import lab, hyper
def estimate(cache, base, which='r3', fids=None, log=print, mines=(6.16, 0.534), foreign=None):
    fids = fids or lab.FIDS; cfg = dict(base)
    if cfg.get('mines_prior'): mines = tuple(cfg.pop('mines_prior'))
    # stage A: candidate mixture with weak priors -> priors of a, q on the mines in view (target candidate chosen without any fit)
    G = len([st for sens in lab.params(cfg)['sensors'] for st in sens])
    A = dict(cfg, prior_a=((1.5, 5.0),) * G, prior_q=((1.5, 1.5),) * G, unit_c=1.0, mines_shape=mines[0], mines_rate=mines[1], object_level='max', spacing_mode='none', scale=None)
    res = lab.run(cache, A, keep=True); pr, info = hyper.cand_priors(res, fids, which); cfg.update(pr)
    log('A. priors of the candidate mixture (%d frames): ' % info['frames'] + '; '.join('state %d: a mean %.3f sd %.3f -> Gamma(%.2f, %.2f), q mean %.3f sd %.3f -> Beta(%.2f, %.2f)' % (g, m[0], m[1], pr['prior_a'][g][0], pr['prior_a'][g][1], m[2], m[3], pr['prior_q'][g][0], pr['prior_q'][g][1]) for g, m in enumerate(info['moments'])))
    # stage B: candidates per mine, self-consistent
    c = 4.0; cfg.update(mines_shape=mines[0], mines_rate=mines[1])
    for it in range(4):
        res = lab.run(cache, dict(cfg, unit_c=c, object_level='max', spacing_mode='none', scale=None), keep=True); c2 = hyper.cand_per_mine(res, fids)
        log('B. candidates per mine: assumed %.2f -> measured %.2f' % (c, c2))
        if abs(c2 - c) < 0.05: c = round(c2, 2); break
        c = round(c2, 2)
    cfg['unit_c'] = c
    if base.get('scale'):
        # stage S: the frame's scale: size law and the priors of the dome state, from a run with the scale pass on
        sc = dict(base['scale']); G0 = G; dome = bool(sc.get('dome'))
        tmp = dict(cfg, scale=dict(sc, g=None), object_level='max', spacing_mode='none')
        if dome: tmp.update(prior_a=tuple(cfg['prior_a']) + ((1.5, 5.0),), prior_q=tuple(cfg['prior_q']) + ((1.5, 1.5),))
        res = lab.run(cache, tmp, keep=True)
        if sc.get('size', True):
            g, info = hyper.size_law(res, fids); sc['g'] = g; J0 = (len(g) - 1) // 2
            log('S. size law (n=%d mines): share by radius step relative to the frame\'s scale: ' % info['n'] + '  '.join('%+d: %.3f' % (j - J0, g[j]) for j in range(len(g)) if info['counts'][j] > 0))
        else: sc['g'] = None
        if dome:
            pr, info = hyper.cand_priors(res, fids, which, G0); cfg.update(prior_a=tuple(cfg['prior_a']) + (pr['prior_a'][G0],), prior_q=tuple(cfg['prior_q']) + (pr['prior_q'][G0],))
            m = info['moments'][G0]; log('S. dome state at the frame\'s scale: a mean %.3f sd %.3f -> Gamma(%.2f, %.2f); q mean %.3f sd %.3f -> Beta(%.2f, %.2f)' % (m[0], m[1], pr['prior_a'][G0][0], pr['prior_a'][G0][1], m[2], m[3], pr['prior_q'][G0][0], pr['prior_q'][G0][1]))
        kh = [r['khat'] for r in res.values() if r['khat'] is not None]; log('   frames with a scale: %d of %d' % (len(kh), len(res)))
        cfg['scale'] = sc
    if cfg.get('object_level', 'level3') == 'level3':
        # stage C: object mixture with weak priors -> its priors and the law of the number of candidates of a mine
        res = lab.run(cache, dict(cfg, object_level='level3', obj_prior_a=(1.5, 5.0), obj_prior_q=(1.5, 1.5), obj_nlaw=None, obj_mines=mines, spacing_mode='none'), keep=True)
        pr, info = hyper.obj_priors(res, fids, which); cfg.update(pr); cfg.update(object_level='level3', obj_mines=mines)
        if base.get('obj_nlaw', 'use') is None: cfg['obj_nlaw'] = None
        log('C. priors of the object mixture (%d frames): a mean %.3f sd %.3f -> Gamma(%.2f, %.2f); q mean %.3f sd %.3f -> Beta(%.2f, %.2f)' % ((info['frames'],) + tuple(info['moments'][:2]) + tuple(pr['obj_prior_a']) + tuple(info['moments'][2:]) + tuple(pr['obj_prior_q'])))
        log('   candidates per object of a boxed mine, by band (classes 1, 2, 3, 4, 5-6, 7-9, 10+): ' + ' | '.join(' '.join('%.2f' % v for v in row) for row in pr['obj_nlaw']))
    # stage D: spacing laws
    if cfg.get('spacing_mode', 'r3') != 'r2':
        l3 = dict(lab.params(cfg)['layout3']); l3.update(base.get('layout3') or {})
        if foreign is not None: l3['foreign'] = foreign
        res = lab.run(cache, dict(cfg, spacing_mode='none'), keep=True)
        if l3.get('gate') == 'bayes':
            pl, pinfo = hyper.pattern_law(res, fids, dict(lab.params(cfg), layout3=l3)); l3['pat'] = dict(dict(prior=0.5, cap=400.0), **dict(l3.get('pat') or {}, **pl))
            log('D0. law of ln cv of the main group on the dev frames: fewer than %d anchors (n=%d): Normal(%.2f, %.2f); at least (n=%d): Normal(%.2f, %.2f)' % (pl['split'], pinfo['n'][0], pl['m'][0], pl['s'][0], pinfo['n'][1], pl['m'][1], pl['s'][1]))
        laws, info = hyper.spacing_laws(res, fids, dict(lab.params(cfg), layout3=l3)); l3.update(laws)
        cfg.update(spacing_mode='r3', layout3=l3)
        for nm in ('ans', 'miss'):
            log('D. spacing law, %s boxes (n=%d in %d frames; by border class %s; rho quantiles 5/25/50/75/95/max %s): core LN(%.3f, %.3f), wide LN(%.3f, %.3f), weight of the wide part by border class %s' % (
                'answered' if nm == 'ans' else 'missed', info[nm]['n'], info['frames'], info[nm]['by_class'], info[nm]['q'], laws[nm]['m'], laws[nm]['s'], laws[nm]['m2'], laws[nm]['s2'], np.round(laws[nm]['w'], 3).tolist()))
    return cfg
if __name__ == '__main__':
    args = sys.argv[1:]; which = 'r3'; out = None; pos = []; kv = []; i = 0
    while i < len(args):
        if args[i] == '--layout': which = args[i + 1]; i += 1
        elif args[i] == '--out': out = args[i + 1]; i += 1
        elif '=' in args[i]: kv.append(args[i])
        else: pos.append(args[i])
        i += 1
    cache, name = pos; base = lab.parse_kv(kv); lines = []
    def log(s): print(s); lines.append(s)
    fids = [f for f in lab.FIDS if lab.session(f) != out] if out else lab.FIDS
    cfg = estimate(cache, base, which, fids, log)
    res = lab.run(cache, cfg, keep=True); lab.save(res, name); E = lab.errors(res); Es = lab.errors(res, 'L_sensor')
    log('E. result: sensors only %s (%d) [%s]; final %s (%d) [%s]' % (lab.triple(Es), Es.sum(), lab.by_session(Es), lab.triple(E), E.sum(), lab.by_session(E)))
    if out: s = lab.SE.index(out); log('   held-out session %s: sensors only %d/%d/%d ; final %d/%d/%d' % ((out,) + tuple(Es[lab.SIDX == s].sum(0)) + tuple(E[lab.SIDX == s].sum(0))))
    app = sum(bool(res[f]['spacing'].get('applied')) for f in res); log('   spacing law applied in %d of %d frames' % (app, len(res)))
    pickle.dump(cfg, open(os.path.join(lab.ROOT, 'work', 'r3', 'cache', 'cfg_%s.pkl' % name), 'wb'))
    open(os.path.join(lab.ROOT, 'work', 'r3', 'tables', 'chain_%s.txt' % name), 'w').write('\n'.join(lines) + '\n')
