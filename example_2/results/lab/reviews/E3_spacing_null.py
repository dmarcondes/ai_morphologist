"""E3 spacing, task 3: the probability of a pattern P1 (operators/final/model.py, by path) on point sets that are NOT
regular, and the 5% test the lab dropped (work/r3/model.py null_cv, by path, same simulation as model.null_lncv).
 (i)   uniform non-overlapping points (sequential rejection, hard core h), n = 4..20, h drawn from the hard cores of
       the dev frames' main groups (E3_spacing_verify.py), 1000 sets per n; two readings:
       raw = P1 of all n points (exactly the null of model.pattern_probability), pipe = the points as anchors, main
       group formed as the operator does (model._main_group), P1 of the group;
 (ii)  clustered points: Thomas-like, k = 2 or 3 parents uniform in the frame, offspring N(parent, sigma^2) per axis,
       sigma = 20, 40, 80 px, same hard core, kept inside the frame; n = 4..20; 300 sets per (k, sigma, n); pipe reading;
 (iii) the operator's own anchors on the composites without boxed mines (cache fin2_minefree) and with 1-3 kept
       (fin2_fewmine); dev (fin3) for reference.
Reported: share of sets (with a main group) with P1 > 0.5, mean P1, mean ln(1 - P1) (the most the law can take from
an answered object), and the share that passes the 5% test (cv < 5% quantile of the null cv).
  python3 reviews/E3_spacing_null.py -> prints; /tmp/revE3/spacing/null.pkl"""
import os, sys, pickle, importlib.util
import numpy as np
L_ = importlib.util.spec_from_file_location('e3lib', '/lab/reviews/E3_spacing_lib.py'); E3 = importlib.util.module_from_spec(L_); L_.loader.exec_module(E3)
M = E3.model(); P = M.PARAMS; lp = P['spacing']; SH = (512, 640)
S = E3.load_by_path(os.path.join(E3.ROOT, 'work', 'r3', 'model.py'), 'e3_staging_model')   # for null_cv (the 5% test)
DEV = pickle.load(open(E3.SCR + '/dev_final.pkl', 'rb')); HDEV = np.array([r[7] for r in DEV['rows'] if r[3]])

def rsa(n, h, rng, tries=300):
    pts = np.zeros((0, 2))
    for j in range(n):
        for _ in range(tries):
            c = rng.random(2) * SH
            if len(pts) == 0 or np.hypot(pts[:, 0] - c[0], pts[:, 1] - c[1]).min() >= h: break
        pts = np.vstack([pts, c])
    return pts

def thomas(n, h, k, sig, rng, tries=2000):
    par = rng.random((k, 2)) * SH; lab = rng.integers(0, k, n); pts = np.zeros((0, 2))
    for j in range(n):
        for _ in range(tries):
            c = par[lab[j]] + rng.normal(0, sig, 2)
            if not (0 <= c[0] < SH[0] and 0 <= c[1] < SH[1]): continue
            if len(pts) == 0 or np.hypot(pts[:, 0] - c[0], pts[:, 1] - c[1]).min() >= h: break
        pts = np.vstack([pts, c])
    return pts

def p1_of(pts, h):
    nn = M._nn(pts); cv = float(nn.std() / max(nn.mean(), 1e-9)); n = len(pts)
    return M.pattern_probability(n, cv, h, SH, lp['pattern']), cv < S.null_cv(n, h, SH, 0.05), cv

def pipe(pts, h):
    mg = M._main_group(pts, lp)
    if mg is None: return None
    return p1_of(pts[mg], h) + (int(mg.sum()),)

def job_uniform(n):
    rng = np.random.default_rng(777000 + n); raw = []; pp = []
    for k in range(1000):
        h = float(rng.choice(HDEV)); pts = rsa(n, h, rng); raw.append(p1_of(pts, h)); pp.append(pipe(pts, h))
    return n, raw, pp

def job_thomas(args):
    k, sig, n = args; rng = np.random.default_rng(int(1e6) * k + 1000 * sig + n); pp = []
    for j in range(300):
        h = float(rng.choice(HDEV)); pts = thomas(n, h, k, sig, rng); pp.append(pipe(pts, h))
    return (k, sig, n), pp

def job_cache(args):
    cname, f = args; C = E3._CC[cname]; out, info = M.infer(C['T'][f], C['names'], SH, P, return_all=True)
    g = E3.group_stats(out[:, 0], out[:, 1], info['L_sensor'], info['r'], SH, lp)
    t5 = bool(g['cv'] < S.null_cv(g['n'], g['h'], SH, 0.05)) if g['main'] else None
    return cname, f, g['main'], g['P1'], t5, g['n'], g['cv'], g['n_anchors']

def stats(P1s, tests, label):
    P1s = np.array(P1s, float); tests = np.array(tests, bool)
    if len(P1s) == 0: return '%-44s no set with a main group' % label
    return '%-44s sets %5d | P1>0.5 %.3f | mean P1 %.3f | median P1 %.3f | mean ln(1-P1) %.2f | min ln(1-P1) %.2f | P1>0.9 %.3f | 5%% test passes %.3f' % (
        label, len(P1s), (P1s > .5).mean(), P1s.mean(), np.median(P1s), np.log(1 - P1s).mean(), np.log(1 - P1s).min(), (P1s > .9).mean(), tests.mean())

if __name__ == '__main__':
    res = {}
    with E3.pool(3) as p:
        U = p.map(job_uniform, range(4, 21)); Th = p.map(job_thomas, [(k, s, n) for k in (2, 3) for s in (20, 40, 80) for n in range(4, 21)], chunksize=3)
    print('hard cores of the dev main groups (h, px): median %.1f, range %.1f-%.1f' % (np.median(HDEV), HDEV.min(), HDEV.max()))
    print('== (i) uniform non-overlapping points, raw reading (all n points; the null of P1)')
    allr = []; allp = []
    for n, raw, pp in U:
        print(stats([r[0] for r in raw], [r[1] for r in raw], 'n = %d' % n)); allr += raw
    print(stats([r[0] for r in allr], [r[1] for r in allr], 'ALL n = 4..20 (raw)'))
    for lo, hi in ((4, 6), (6, 21)):
        sel = [r for n, raw, pp in U if lo <= n < hi for r in raw]; print(stats([r[0] for r in sel], [r[1] for r in sel], '  n in [%d, %d) (raw)' % (lo, hi)))
    print('== (i) uniform, pipeline reading (main group formed by the operator from the n points)')
    for n, raw, pp in U:
        q = [r for r in pp if r is not None]; print(stats([r[0] for r in q], [r[1] for r in q], 'n = %d (group found in %d of 1000; median size %d)' % (n, len(q), np.median([r[3] for r in q]) if q else 0))); allp += q
    print(stats([r[0] for r in allp], [r[1] for r in allp], 'ALL n = 4..20 (pipeline)'))
    print('== (ii) clustered points (pipeline reading)')
    for k in (2, 3):
        for s in (20, 40, 80):
            q = [r for (kk, ss, n), pp in Th if kk == k and ss == s for r in pp if r is not None]; tot = sum(len(pp) for (kk, ss, n), pp in Th if kk == k and ss == s)
            print(stats([r[0] for r in q], [r[1] for r in q], '%d clusters, sigma %d px (group in %d of %d)' % (k, s, len(q), tot)))
            for lo, hi in ((4, 8), (8, 14), (14, 21)):
                qq = [r for (kk, ss, n), pp in Th if kk == k and ss == s and lo <= n < hi for r in pp if r is not None]; print('   ' + stats([r[0] for r in qq], [r[1] for r in qq], 'n in [%d, %d)' % (lo, hi)))
    q = [r for (kk, ss, n), pp in Th for r in pp if r is not None]; print(stats([r[0] for r in q], [r[1] for r in q], 'ALL clustered'))
    print('== (iii) the operator\'s own anchors')
    E3._CC = {c: E3.cache(c) for c in ('fin2_minefree', 'fin2_fewmine', 'fin3')}
    with E3.pool(3) as p: R = p.map(job_cache, [(c, f) for c in E3._CC for f in sorted(E3._CC[c]['T'])], chunksize=6)
    for c in E3._CC:
        rr = [r for r in R if r[0] == c]; q = [r for r in rr if r[2]]
        print(stats([r[3] for r in q], [r[4] for r in q], '%s: %d frames, group in %d' % (c, len(rr), len(q))))
        for s in E3.SE:
            qs = [r for r in q if E3.session(r[1]) == s]; print('   ' + stats([r[3] for r in qs], [r[4] for r in qs], s))
        if c != 'fin3': print('   frames with P1 > 0.5: ' + ', '.join('%s(n=%d, cv=%.3f, P1=%.3f)' % (r[1], r[5], r[6], r[3]) for r in q if r[3] > .5))
    pickle.dump(dict(U=U, Th=Th, R=R), open(E3.SCR + '/null.pkl', 'wb'))
