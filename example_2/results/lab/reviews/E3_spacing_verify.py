"""E3 spacing, step 0 + task 1. (a) model.infer with the delivered PARAMS on the cached candidate tables fin2 and fin3
reproduces organiser_runs/round_3/outputs? (b) per frame: anchors, main group, n, cv, d0, h, P1 (on the matching cache).
(c) errors by my evaluator (PROBLEM.md) vs the organiser's summary.
  python3 reviews/E3_spacing_verify.py  -> prints; pickle /tmp/revE3/spacing/dev_final.pkl"""
import os, sys, pickle, json, importlib.util
import numpy as np
L_ = importlib.util.spec_from_file_location('e3lib', '/lab/reviews/E3_spacing_lib.py'); E3 = importlib.util.module_from_spec(L_); L_.loader.exec_module(E3)
M = E3.model(); P = M.PARAMS; lp = P['spacing']

def job(args):
    cname, f = args; C = E3._C[cname]
    out, info = M.infer(C['T'][f], C['names'], (512, 640), P, return_all=True)
    org = np.load(os.path.join(E3.ROOT, 'organiser_runs', 'round_3', 'outputs', f + '.npz'))['mines']
    o2 = out[np.isfinite(out).all(1)][:5000]
    same = o2.shape == org.shape and np.array_equal(o2, org); dmax = np.abs(o2 - org).max() if o2.shape == org.shape else np.inf
    gs = E3.group_stats(out[:, 0], out[:, 1], info['L_sensor'], info['r'], (512, 640), lp)
    gs.pop('A', None)
    return cname, f, same, dmax, out, dict(gs, d0_info=info['d0'], P1_info=info['p_pattern'], L_sensor=info['L_sensor'], r=info['r'])

if __name__ == '__main__':
    E3._C = {c: E3.cache(c) for c in ('fin2', 'fin3')}
    with E3.pool(3) as p: R = p.map(job, [(c, f) for c in ('fin2', 'fin3') for f in E3.FIDS], chunksize=8)
    res = {}
    for c in ('fin2', 'fin3'):
        rr = [r for r in R if r[0] == c]; ns = sum(r[2] for r in rr); dm = max(r[3] for r in rr)
        print('cache %s: frames identical (bitwise) to organiser outputs: %d of 217; largest |difference| %.3g' % (c, ns, dm))
        res[c] = {r[1]: dict(out=r[4], **r[5]) for r in rr}
    # identical tables?
    nd = sum(1 for f in E3.FIDS if E3._C['fin2']['T'][f].shape != E3._C['fin3']['T'][f].shape or np.abs(E3._C['fin2']['T'][f] - E3._C['fin3']['T'][f]).max() > 0)
    print('frames whose candidate table differs fin2 vs fin3: %d' % nd)
    D = res['fin3']
    E = E3.errors({f: D[f]['out'] for f in E3.FIDS})
    print('my evaluator (Euclidean 2 px), threshold 0, fin3:', E3.triple(E), {s: list(v) for s, v in E3.by_session(E).items()})
    S = json.load(open(os.path.join(E3.ROOT, 'organiser_runs', 'round_3', 'summary.json')))
    print('organiser summary:', S['errors (three kinds, never added together)'])
    # with the lab's square tolerance for comparison (Chebyshev 2 px)
    sys.path.insert(0, os.path.join(E3.ROOT, 'work', 'lib')); import evalmines
    Ec = np.array([[evalmines.count(D[f]['out'], 0.0, *E3.targets(f))[k] for k in ('ap_miss', 'at_miss', 'fa')] for f in E3.FIDS])
    print('lab evaluator (work/lib/evalmines.py):', Ec.sum(0))
    # task 1 table
    rows = []
    for f in E3.FIDS:
        g = D[f]; assert (g['P1_info'] is None and not g['main']) or abs(g['P1_info'] - g['P1']) < 1e-12
        rows.append((f, E3.session(f), g['n_anchors'], int(g['main']), g['n'], g['cv'], g['d0'], g['h'], g['P1']))
    pickle.dump(dict(res=D, rows=rows, E=E), open(E3.SCR + '/dev_final.pkl', 'wb'))
    mainf = [r for r in rows if r[3]]
    P1 = np.array([r[8] for r in mainf])
    print('\nframes with a main group: %d of 217; P1 > 0.5 in %d; mean P1 %.3f; median %.3f' % (len(mainf), (P1 > 0.5).sum(), P1.mean(), np.median(P1)))
    print('mean P1 over all 217 (no group = 0): %.3f' % (P1.sum() / 217))
    print('frames without main group: %d; of which fewer than 4 anchors: %d' % (217 - len(mainf), sum(1 for r in rows if r[2] < 4)))
    print('session  frames  main  P1>0.5  meanP1  medianP1  q10  q90  n(median)  cv(median)  d0(median)')
    for s in E3.SE:
        rs = [r for r in rows if r[1] == s]; ms = [r for r in rs if r[3]]; p = np.array([r[8] for r in ms])
        print('%-9s %4d  %4d  %4d   %.3f   %.3f   %.3f %.3f   %4.1f   %.3f   %.1f' % (s, len(rs), len(ms), (p > 0.5).sum(), p.mean(), np.median(p), np.quantile(p, .1), np.quantile(p, .9),
              np.median([r[4] for r in ms]), np.median([r[5] for r in ms]), np.median([r[6] for r in ms])))
    print('P1 histogram (main-group frames), bins 0-.1-.25-.5-.75-.9-.99-1:', np.histogram(P1, [0, .1, .25, .5, .75, .9, .99, 1.0001])[0])
    for k, lo, hi in (('n<6', 0, 6), ('n>=6', 6, 999)):
        sel = [r for r in mainf if lo <= r[4] < hi]; p = np.array([r[8] for r in sel])
        print('%s: %d frames, P1>0.5 in %d, mean %.3f' % (k, len(sel), (p > .5).sum(), p.mean()))
    print('\nper frame: fid session anchors main n cv d0 h P1')
    for r in rows: print('%s %-9s %3d %d %3d %.3f %6.1f %5.1f %.3f' % r)
