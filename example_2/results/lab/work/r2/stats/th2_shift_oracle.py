"""th2 EVALUATION ONLY (uses the boxes): the box-based shift t* of the referee (reviews/S1_D_run.py: best_shift over
the boxes with radii within a factor 1.6 of the box half-size, frames with >= 3 boxes), computed here on the thermal
group field of variant V5 (lab scalar, one-sided Th/Tc, max of the two), |t| <= 10 px; compared with the two-pass
estimates of a shift log.  usage: python3 work/r2/stats/th2_shift_oracle.py SHIFTLOG -> work/r2/tables/th2_shift_oracle.txt"""
import os
for k in ['OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS']: os.environ[k] = '1'
import sys, pickle, importlib.util, numpy as np
ROOT = '/lab'
def _load(path, name):
    spec = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m; spec.loader.exec_module(m); return m
T2 = _load(ROOT + '/work/r2/stats/thermal2.py', 'th2_o'); SS = _load(ROOT + '/work/r2/stats/th2_shift_summary.py', 'th2_ss')
P = dict(T2.FM.PARAMS); RADII = P['radii']; SM = T2.SMAX
def sess(i): return 'morning' if i <= 75 else ('noon' if i <= 158 else 'afternoon')
cache = ROOT + '/work/r2/cache/th2_shift_oracle.pkl'
O = pickle.load(open(cache, 'rb')) if os.path.exists(cache) else {}
for i in range(1, 218):
    if i in O: continue
    d = ROOT + '/data/f%04d/' % i; t = np.load(d + 'frame_target.npz'); boxes = t['boxes'].astype(float).reshape(-1, 4)
    if len(boxes) < 3: O[i] = None; continue
    TF = T2.thermal_fields(np.load(d + 'lwir.npy'), P, 'lab', True, False); G = np.maximum(TF['Th'], TF['Tc'])
    cy = np.round((boxes[:, 0] + boxes[:, 2]) / 2).astype(int); cx = np.round((boxes[:, 1] + boxes[:, 3]) / 2).astype(int)
    hs = 0.5 * np.sqrt((boxes[:, 2] - boxes[:, 0] + 1) * (boxes[:, 3] - boxes[:, 1] + 1))
    S = np.arange(-SM, SM + 1); E = np.zeros((2 * SM + 1, 2 * SM + 1))
    for y, x, h in zip(cy, cx, hs):
        rs = np.nonzero((RADII >= h / 1.6) & (RADII <= h * 1.6))[0]
        if len(rs) == 0: rs = np.array([np.argmin(np.abs(np.log(RADII / h)))])
        Mp = np.pad(G[rs].max(0), SM, mode='constant'); E += Mp[y:y + 2 * SM + 1, x:x + 2 * SM + 1]
    dd = np.hypot(*np.meshgrid(S, S, indexing='ij')); E = np.where(dd <= SM, E, -np.inf)
    o = np.lexsort((dd.ravel(), -E.ravel()))[0]; a, b = np.unravel_index(o, E.shape); O[i] = (int(S[a]), int(S[b]))
    if i % 20 == 0: pickle.dump(O, open(cache, 'wb')); print(i, O[i], flush=True)
pickle.dump(O, open(cache, 'wb'))
lines = []
for lg in sys.argv[1:]:
    _, rows = SS.summary(lg); lines.append('shift log %s vs box-based t* (V5 thermal group field)' % lg)
    for s in ['morning', 'noon', 'afternoon', 'all']:
        ids = [i for i in rows if O.get(i) is not None and (s == 'all' or sess(i) == s)]
        ts = np.array([O[i] for i in ids], float); te = np.array([rows[i][:2] for i in ids], float); tr = np.array([rows[i][5:7] for i in ids], float)
        app = np.hypot(*te.T) > 0; err = np.hypot(*(te - ts).T); err0 = np.hypot(*ts.T); errr = np.hypot(*(tr - ts).T)
        lines.append('  %-9s n=%3d |t*| median %.1f (quartiles %.1f-%.1f); applied estimate within 2 px of t*: %d/%d; |t_hat - t*| median %.1f (zero shift: %.1f); '
                     'ungated argmax within 2 px of t*: %d/%d' % (s, len(ids), np.median(err0), *np.percentile(err0, [25, 75]), (err[app] <= 2).sum(), app.sum(),
                                                                  np.median(err), np.median(err0), (errr <= 2).sum(), len(ids)))
open(ROOT + '/work/r2/tables/th2_shift_oracle.txt', 'w').write('\n'.join(lines) + '\n'); print('\n'.join(lines))
