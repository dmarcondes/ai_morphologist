"""E3 spacing, task 2: anchors without a pattern, on the delivered model (operators/final/model.py, loaded by path)
and the cached candidate tables fin3 (= organiser outputs, see E3_spacing_verify.py).
 own : in each frame with a main group, the n main-group anchors are replaced (for the law only; answers are scored
       at their true positions) by n uniform random points in the frame, no two closer than the operator's hard core
       h = 2 median radius of the group (sequential rejection, as the null of model.null_lncv); P1, d0 and the
       spacing evidence are recomputed from them; the growth loop of model.spacing runs unchanged.
 labl: lab-like (work/r3/final/gate_tests.py rand_anchors): ALL anchors (L >= 0) moved to random non-overlapping
       places (500 tries each), then model.spacing (main group re-formed) unchanged.
Seeds 1..5. Errors by my evaluator (E3_spacing_lib.count, from PROBLEM.md).
  python3 reviews/E3_spacing_random.py -> prints; /tmp/revE3/spacing/random.pkl"""
import os, sys, pickle, importlib.util
import numpy as np
L_ = importlib.util.spec_from_file_location('e3lib', '/lab/reviews/E3_spacing_lib.py'); E3 = importlib.util.module_from_spec(L_); L_.loader.exec_module(E3)
M = E3.model(); P = M.PARAMS; lp = P['spacing']; SH = (512, 640); SEEDS = [1, 2, 3, 4, 5]

def law_given(y, x, L, r, A, P1, d0, shape=SH):
    """the growth loop of model.spacing, with the anchors A, P1 and d0 given (positions y, x seen by the law)"""
    sensor = L >= 0; Ln = L.copy()
    for it in range(lp['max_iter']):
        ev = M._spacing_evidence(y, x, A, d0, shape, lp, sensor); Ln = L + np.log(P1 * np.exp(np.clip(ev, -50, 50)) + 1 - P1); A2 = np.nonzero(Ln >= 0)[0]
        if len(A2) >= 2:
            lab = M._groups(np.column_stack([y[A2], x[A2]]), lp['link'] * d0); A2 = A2[lab == int(np.argmax(np.bincount(lab)))]
        if len(A2) < 2 or set(A2) == set(A): break
        A = A2
    return Ln

def rsa(n, h, rng, shape=SH, tries=300):
    pts = np.zeros((0, 2))
    for j in range(n):
        for _ in range(tries):
            c = rng.random(2) * shape
            if len(pts) == 0 or np.hypot(pts[:, 0] - c[0], pts[:, 1] - c[1]).min() >= h: break
        pts = np.vstack([pts, c])
    return pts

def lab_move(y, x, L, r, rng):
    A = np.nonzero(L >= 0)[0]; h = 2 * np.median(r[A]) if len(A) else 0; pts = []
    for i in A:
        for _ in range(500):
            c = rng.random(2) * [512, 640]
            if all(np.hypot(c[0] - p[0], c[1] - p[1]) >= h for p in pts): break
        pts.append(c); y[i], x[i] = c
    return y, x

def job(f):
    C = E3._C; y, x, Lo, r, _ = E3.sensor_stage(C['T'][f], C['names'], P)
    Lf, d0, P1 = M.spacing(y, x, Lo, r, SH, lp)
    out = dict(y=y, x=x, Ls=Lo, Lt=Lf, P1t=P1, own={}, labl={}, P1own={}, P1lab={}, check=None)
    g = E3.group_stats(y, x, Lo, r, SH, lp)
    if g['main']:
        A = g['A']; out['check'] = float(np.abs(law_given(y, x, Lo, r, A, g['P1'], g['d0']) - Lf).max())
    for s in SEEDS:
        rng = np.random.default_rng(10000 * s + int(f[1:]))
        if g['main']:
            A = g['A']; n = len(A); pts = rsa(n, g['h'], rng); y2 = y.copy(); x2 = x.copy(); y2[A] = pts[:, 0]; x2[A] = pts[:, 1]
            nn = M._nn(pts); d0r = float(np.median(nn)); cv = float(nn.std() / max(nn.mean(), 1e-9)); P1r = M.pattern_probability(n, cv, g['h'], SH, lp['pattern'])
            out['own'][s] = law_given(y2, x2, Lo, r, A, P1r, d0r); out['P1own'][s] = P1r
        else: out['own'][s] = Lo.copy(); out['P1own'][s] = None
        rng = np.random.default_rng(20000 * s + int(f[1:])); y3, x3 = lab_move(y.copy(), x.copy(), Lo, r, rng)
        L3, _, P13 = M.spacing(y3, x3, Lo, r, SH, lp); out['labl'][s] = L3; out['P1lab'][s] = P13
    return f, out

def summarise(R, key, tag):
    E = E3.errors({f: np.column_stack([R[f]['y'], R[f]['x'], key(R[f])]) for f in E3.FIDS})
    t = E3.triple(E); bs = E3.by_session(E)
    adm = sum(int(((R[f]['Ls'] < 0) & (key(R[f]) >= 0)).sum()) for f in E3.FIDS); rem = sum(int(((R[f]['Ls'] >= 0) & (key(R[f]) < 0)).sum()) for f in E3.FIDS)
    return t, bs, adm, rem

if __name__ == '__main__':
    E3._C = E3.cache('fin3')
    with E3.pool(3) as p: R = dict(p.map(job, E3.FIDS, chunksize=4))
    pickle.dump(R, open(E3.SCR + '/random.pkl', 'wb'))
    chk = [R[f]['check'] for f in E3.FIDS if R[f]['check'] is not None]
    print('check: own loop at the true positions vs model.spacing: largest |difference| %.2e over %d frames' % (max(chk), len(chk)))
    for tag, key in (('no law (sensors only)', lambda d: d['Ls']), ('law, true positions', lambda d: d['Lt'])):
        t, bs, adm, rem = summarise(R, key, tag)
        print('%-28s %d / %d / %d (sum %d) | %s | admitted %d removed %d' % (tag, *t, t.sum(), ' '.join('%s %d/%d/%d' % (s, *v) for s, v in bs.items()), adm, rem))
    P1t = np.array([R[f]['P1t'] for f in E3.FIDS if R[f]['P1t'] is not None]); print('   P1 true: mean over %d frames with a group %.3f, over 217 (0 if none) %.3f, >0.5 in %d' % (len(P1t), P1t.mean(), P1t.sum() / 217, (P1t > .5).sum()))
    E0 = E3.errors({f: np.column_stack([R[f]['y'], R[f]['x'], R[f]['Ls']]) for f in E3.FIDS}); t0 = E3.triple(E0)
    for proto, pk in (('own', 'P1own'), ('labl', 'P1lab')):
        rows = []
        for s in SEEDS:
            t, bs, adm, rem = summarise(R, lambda d: d[proto][s], '')
            p1 = np.array([R[f][pk][s] for f in E3.FIDS if R[f][pk][s] is not None])
            rows.append(list(t) + [t.sum(), t.sum() - t0.sum(), adm, rem, len(p1), p1.mean(), p1.sum() / 217, (p1 > .5).sum(), np.mean(np.log(1 - p1)), bs['morning'].sum(), bs['noon'].sum(), bs['afternoon'].sum()])
            print('  %s seed %d: %d / %d / %d (sum %d, vs no law %+d) | admitted %d removed %d | frames with group %d, P1 mean %.3f (over 217: %.3f), >0.5 in %d, mean ln(1-P1) %.2f | sums by session %d/%d/%d' % (proto, s, *rows[-1]))
        a = np.array(rows, float); m = a.mean(0); sd = a.std(0, ddof=1)
        names = ['AP', 'AT', 'nobox', 'sum', 'sum-nolaw', 'admitted', 'removed', 'groups', 'P1mean(group)', 'P1mean(217)', 'P1>0.5', 'mean ln(1-P1)', 'sum morning', 'sum noon', 'sum afternoon']
        print('%s: mean +- sd over %d seeds: ' % (proto, len(SEEDS)) + '; '.join('%s %.2f +- %.2f' % (n_, m[i], sd[i]) for i, n_ in enumerate(names)))
