"""th2 palette check (part (a) of thermal2.py). Analysis only, no targets used.
 1. do the three session curves (work/r2/tests/palette_curves.npz, fitted with the referee's method
    reviews/m_palette_fit.py) agree after a per-channel affine map onto the reference (noon) curve?
 2. per-frame fit (colours of that frame only): residuals per session, fitted (a, b) per session, agreement of the
    frame's t with the session-curve t of the test harness (testsets.t_image), slope of the lab scalar vs t.
 3. grey inputs.
usage: python3 work/r2/stats/th2_palette_check.py [step]   -> work/r2/tables/th2_palette_check.txt"""
import os
for k in ['OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS']: os.environ[k] = '1'
import sys, importlib.util, numpy as np
ROOT = '/lab'
def _load(path, name):
    spec = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m; spec.loader.exec_module(m); return m
T2 = _load(ROOT + '/work/r2/stats/thermal2.py', 'th2_mod')
TS = _load(ROOT + '/work/r2/tests/testsets.py', 'th2_testsets')
LOG = []
def log(*a):
    s = ' '.join(str(x) for x in a); print(s, flush=True); LOG.append(s)
def sess(i): return 'morning' if i <= 75 else ('noon' if i <= 158 else 'afternoon')
np.set_printoptions(linewidth=200, suppress=True, precision=3)
step = int(sys.argv[1]) if len(sys.argv) > 1 else 1
Z = np.load(ROOT + '/work/r2/tests/palette_curves.npz'); REF = T2.REF
log('== 1. session curves (fitted knots, no black/white extension) mapped onto the reference (noon, full curve)')
for s in ['morning', 'noon', 'afternoon']:
    K = Z[s + '_fit'].astype(np.float32)
    t0, d0 = T2.project(K, REF)
    a, b, t, res = T2._fit_affine(K, REF, iters=30, trim=0.0)
    log('  %-9s identity: dist median %.1f max %.1f | affine a=%s b=%s: dist median %.1f 90%% %.1f max %.1f ; t range %.3f..%.3f'
        % (s, np.median(d0), d0.max(), np.round(a, 3), np.round(b, 1), np.median(res), np.percentile(res, 90), res.max(), t.min(), t.max()))
# slope of the lab scalar along the reference
tg = np.linspace(0, 1, 21); s_ = T2.FM.thermal_scalar(T2.curve_at(REF, tg)[None].astype(np.float32)).ravel(); sl = np.diff(s_) / 0.05 / ((s_[-1] - s_[0]))
log('  lab scalar slope along the reference (per 0.05 of t, / mean):', ' '.join('%.2f' % x for x in sl))
log('\n== 2. per-frame fits (every %d-th frame)' % step)
rows = []
for i in range(1, 218, step):
    lw = np.load(ROOT + '/data/f%04d/lwir.npy' % i)
    t, info = T2.palette_position(lw, return_info=True)
    ts, dsess = TS.project(lw.reshape(-1, 3), TS.curves()[TS.session_of('f%04d' % i)]); ts = ts.reshape(lw.shape[:2])   # session-curve t (harness)
    dsess = np.percentile(dsess, [50, 90, 99])
    sub = (slice(None, None, 4), slice(None, None, 4))
    c = np.corrcoef(t[sub].ravel(), ts[sub].ravel())[0, 1]
    # monotone relation t vs ts: slope of t against ts in 5 quantile bins of ts
    q = np.percentile(ts[sub], [1, 20, 40, 60, 80, 99]); mt = [np.median(t[sub][(ts[sub] >= q[k]) & (ts[sub] <= q[k + 1])]) for k in range(5)]
    sl = np.diff(mt) / np.diff([np.median(ts[sub][(ts[sub] >= q[k]) & (ts[sub] <= q[k + 1])]) for k in range(5)])
    rows.append((i, *info['a'], *info['b'], *info['res_pix'], c, t.min(), t.max(), np.percentile(t, 50), *sl, *dsess))
    if i % 20 == 1: log('  f%04d %s a=%s b=%s res_pix 50/90/99 %s corr(t, t_session) %.4f t range %.3f..%.3f' % (i, sess(i), np.round(info['a'], 3), np.round(info['b'], 1), np.round(info['res_pix'], 1), c, t.min(), t.max()))
R = np.array(rows)
for s in ['morning', 'noon', 'afternoon']:
    m = np.array([sess(int(r)) == s for r in R[:, 0]])
    A = R[m]
    log('  %-9s n=%d  a median %s (IQR R %.3f-%.3f, G %.3f-%.3f, B %.3f-%.3f)  b median %s' % (s, m.sum(), np.round(np.median(A[:, 1:4], 0), 3),
        *np.percentile(A[:, 1], [25, 75]), *np.percentile(A[:, 2], [25, 75]), *np.percentile(A[:, 3], [25, 75]), np.round(np.median(A[:, 4:7], 0), 1)))
    log('            residual of pixels to the fitted curve (display units) 50/90/99%%: medians %s, worst-frame 90%% %.1f' % (np.round(np.median(A[:, 7:10], 0), 1), A[:, 8].max()))
    log('            same pixels to the SESSION curve of the harness (pooled fit on 30 frames) 50/90/99%%: medians %s' % np.round(np.median(A[:, 18:21], 0), 1))
    log('            corr(t, session-curve t): median %.4f min %.4f; t range median %.3f..%.3f, median t %.3f' % (np.median(A[:, 10]), A[:, 10].min(), np.median(A[:, 11]), np.median(A[:, 12]), np.median(A[:, 13])))
    log('            local slope dt/dt_session in 5 quantile bins: median %s, min %s, max %s' % (np.round(np.median(A[:, 14:], 0), 2), np.round(A[:, 14:].min(0), 2), np.round(A[:, 14:].max(0), 2)))
    # frame-to-frame stability of the fit
    da = np.abs(np.diff(A[:, 1:4], axis=0)); log('            |change of a| between consecutive sampled frames: median %s, 90%% %s' % (np.round(np.median(da, 0), 3), np.round(np.percentile(da, 90, 0), 3)))
log('\n== 3. grey inputs')
lw = np.load(ROOT + '/data/f0100/lwir.npy')
for nm in ['therm_arclen', 'therm_rank', 'therm_const']:
    g, _ = TS.thermal(nm, lw, 'f0100'); t = T2.palette_position(g)
    log('  %s: is_grey %s, t == grey/255: max |diff| %.2e' % (nm, T2.is_grey(g), np.abs(t - g[..., 0] / 255.0).max()))
open(ROOT + '/work/r2/tables/th2_palette_check.txt', 'w').write('\n'.join(LOG) + '\n')
