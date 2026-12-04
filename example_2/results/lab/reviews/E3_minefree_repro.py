"""Reviewer E3 helper: mine-free composites. (1) per-session answers on no box of the round-2 operator (stored harness run
work/r2/runs/final_r2/minefree.npz) and of the round-3 delivered operator (operators/final/model.py infer on the cached
tables work/r3/cache/fin2_minefree.pkl with the delivered PARAMS; also checked against the stored harness run
work/r2/runs/final_r3/minefree.npz); (3) split of the answers by the repaired layout (work/r3/labels.py 'r3'), per
session; score distribution and frames of the morning answers.
Read-only on the lab. Run: python3 -B reviews/E3_minefree_repro.py  (writes /tmp/revE3/minefree/repro.pkl)"""
import os, sys, pickle, importlib.util, numpy as np
sys.dont_write_bytecode = True
ROOT = '/lab'; OUT = '/tmp/revE3/minefree'; os.makedirs(OUT, exist_ok=True)
def load(path, name):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sys.modules[name] = m; sp.loader.exec_module(m); return m
ev = load(ROOT + '/work/lib/evalmines.py', 'e3_evalmines')
labels = load(ROOT + '/work/r3/labels.py', 'e3_labels')
M = load(ROOT + '/operators/final/model.py', 'e3_final_model')
FIDS = ['f%04d' % i for i in range(1, 218)]; SE = ['morning', 'noon', 'afternoon']
def session(f): n = int(f[1:]); return 'morning' if n <= 75 else ('noon' if n <= 158 else 'afternoon')
tg = {f: np.load(ROOT + '/data/%s/frame_target.npz' % f, allow_pickle=True) for f in FIDS}
TB = {f: tg[f]['boxes'].astype(float) for f in FIDS}
C = pickle.load(open(ROOT + '/work/r3/cache/fin2_minefree.pkl', 'rb'))
assert sorted(C['T']) == FIDS and all(len(C['boxes'][f][0]) == 0 for f in FIDS)

def answers(rows, thr=0.0):
    rows = np.asarray(rows, float).reshape(-1, 3); c = ev.count(rows, thr, np.zeros((0, 4)), [])
    assert c['fa'] == len(c['kept']); return c['kept']

runs = {}
z = np.load(ROOT + '/work/r2/runs/final_r2/minefree.npz')
runs['round 2 (stored harness run final_r2)'] = {f: answers(z[f], float(z[f + '_thr'])) for f in FIDS}
z3 = np.load(ROOT + '/work/r2/runs/final_r3/minefree.npz')
runs['round 3 (stored harness run final_r3)'] = {f: answers(z3[f], float(z3[f + '_thr'])) for f in FIDS}
print('delivered PARAMS threshold', M.PARAMS['threshold'], '; mines prior', M.PARAMS['mines'])
r3 = {}; raw3 = {}
for f in FIDS:
    raw3[f] = M.infer(C['T'][f], C['names'], (512, 640), M.PARAMS); r3[f] = answers(raw3[f], M.PARAMS['threshold'])
runs['round 3 (delivered model.infer on fin2_minefree)'] = r3
# exactness of the cache against the end-to-end harness run of the delivered operator
nd = 0; worst = 0.0
for f in FIDS:
    a = raw3[f]; b = np.asarray(z3[f], float).reshape(-1, 3)
    if a.shape != b.shape: nd += 1; continue
    k = lambda X: X[np.lexsort((X[:, 2], X[:, 1], X[:, 0]))]; d = np.abs(k(a) - k(b)).max() if len(a) else 0.0; worst = max(worst, d); nd += d > 1e-6
print('delivered infer on cache vs harness final_r3, all rows: frames differing %d of 217 (largest difference %.2e)' % (nd, worst))

def lab_split(f, A):
    if len(A) == 0: return np.zeros(0, int)
    return labels.point_labels(f, A[:, 0], A[:, 1], TB[f], 'r3')[0]
NAMES = ['on a mine without box (1)', 'on/near a covered box (2,3)', 'on no mine (0)', 'unregistered (-1)']
def code(l): return np.select([l == 1, (l == 2) | (l == 3), l == 0, l == -1], [0, 1, 2, 3])
res = {}
for nm, R in runs.items():
    print('\n== %s' % nm)
    tot = sum(len(R[f]) for f in FIDS); print('  answers on no box: total %d | %s' % (tot, ' / '.join('%s %d' % (s, sum(len(R[f]) for f in FIDS if session(f) == s)) for s in SE)))
    S = {}
    for s in SE:
        fs = [f for f in FIDS if session(f) == s]; cnt = np.zeros(4, int); per = []
        for f in fs:
            l = lab_split(f, R[f]); cc = np.bincount(code(l), minlength=4) if len(l) else np.zeros(4, int); cnt += cc
            for (y, x, sc), li in zip(R[f], l): per.append((f, y, x, sc, int(li)))
        S[s] = (cnt, per)
        print('  %-9s %3d answers in %2d of %d frames | %s' % (s, cnt.sum(), sum(len(R[f]) > 0 for f in fs), len(fs), ', '.join('%s %d' % (n, c) for n, c in zip(NAMES, cnt))))
    allc = sum(S[s][0] for s in SE); print('  all       %s' % ', '.join('%s %d' % (n, c) for n, c in zip(NAMES, allc)))
    res[nm] = S
    # morning detail
    per = S['morning'][1]; sc = np.array([p[3] for p in per]); lb = np.array([p[4] for p in per]); cd = code(lb)
    print('  morning scores (posterior log-odds): quantiles 0/10/25/50/75/90/100%%: %s' % np.round(np.percentile(sc, [0, 10, 25, 50, 75, 90, 100]), 2).tolist())
    edges = [0, 1, 2, 5, 10, 20, np.inf]
    for j, n in enumerate(NAMES):
        m = cd == j
        if not m.any(): print('    %-30s 0' % n); continue
        h = np.histogram(sc[m], edges)[0]; fr = sorted(set(p[0] for p, mm in zip(per, m) if mm))
        print('    %-30s n %3d | score median %.2f, share >= 2: %.2f, >= 5: %.2f | bins [0,1) [1,2) [2,5) [5,10) [10,20) >=20: %s | frames %d' % (n, m.sum(), np.median(sc[m]), (sc[m] >= 2).mean(), (sc[m] >= 5).mean(), h.tolist(), len(fr)))
    h = np.histogram(sc, edges)[0]; print('    %-30s n %3d | bins [0,1) [1,2) [2,5) [5,10) [10,20) >=20: %s' % ('all morning', len(sc), h.tolist()))
    fc = {}
    for p in per: fc.setdefault(p[0], [0, 0, 0, 0]); fc[p[0]][code(np.array([p[4]]))[0]] += 1
    top = sorted(fc.items(), key=lambda kv: -sum(kv[1]))
    n_all = sum(sum(v) for v in fc.values()); cum = np.cumsum([sum(v) for _, v in top])
    print('  morning frames carrying answers: %d; the 5 largest carry %d of %d; per frame (unboxed mine / covered box / no mine / unreg): %s' % (
        len(fc), cum[min(4, len(cum) - 1)], n_all, '; '.join('%s %d=%s' % (f, sum(v), '/'.join(map(str, v))) for f, v in top)))
pickle.dump(dict(runs={k: {f: v for f, v in R.items()} for k, R in runs.items()}, res=res), open(OUT + '/repro.pkl', 'wb'))
# paired view: morning, per frame, round 2 vs round 3
R2 = runs['round 2 (stored harness run final_r2)']; R3 = runs['round 3 (delivered model.infer on fin2_minefree)']
mf = [f for f in FIDS if session(f) == 'morning']
both = [f for f in mf if len(R2[f]) or len(R3[f])]
print('\n== morning per frame, round 2 -> round 3 (frames with any answer in either): %s' % ', '.join('%s %d->%d' % (f, len(R2[f]), len(R3[f])) for f in both))
d = np.array([len(R3[f]) - len(R2[f]) for f in mf]); o = np.argsort(-d)
print('  frames where round 3 answers more: %d (sum +%d); fewer: %d (sum %d); the 5 largest increases %s sum to %+d of the %+d' % (
    (d > 0).sum(), d[d > 0].sum(), (d < 0).sum(), d[d < 0].sum(), [mf[i] for i in o[:5]], d[o[:5]].sum(), d.sum()))
