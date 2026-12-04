"""Reviewer E3 (constants): the 8 tail shapes (kind E), PARAMS tail_shape V (1.01, 1.03, 1.04, 1.10), Th (1.11, 1.07,
1.02, 1.08).
(a) re-run the lab's work/r3/tailshape.py (copy in the mirror; its outputs land in the mirror) on a copy of cache 'base'
    (the cache the lab used: work/r3/cache/tailshape_base.pkl) and on a copy of 'fin2' (the final statistics);
(b) independent code: pooled Weibull-excess profile likelihood maximised continuously (scipy), per statistic and band,
    with my own labels of the peaks (box +-2 px; layout sites projected from layouts.pkl by my own code, 0.5 frame AT
    size), for (i) label-free type-II censored lists (largest 30% censored), (ii) non-mine peaks, nothing censored,
    tail level taken on the non-mine list (the lab's definition), (iii) non-mine peaks, nothing censored, tail level
    taken on the FULL list as the operator does (fit_law). 95% profile intervals (pooled) and session-out values.
  python3 -B reviews/E3_const_tail.py"""
import os, sys, pickle, subprocess, shutil, numpy as np
from scipy.optimize import minimize_scalar
MR = '/tmp/revE3/const/root'; LAB = '/lab'
C5 = MR + '/work/r3/cache'
# ---------------- (a) the lab's script on copies
if not os.path.exists(C5 + '/tailshape_base_LAB.pkl'): shutil.copy2(C5 + '/tailshape_base.pkl', C5 + '/tailshape_base_LAB.pkl')
for cache in ('base', 'fin2'):
    if not os.path.exists(MR + '/work/r3/tables/tailshape_%s.txt' % cache):
        subprocess.run(['python3', '-B', MR + '/work/r3/tailshape.py', cache], cwd='/tmp/revE3/const', check=True, stdout=subprocess.DEVNULL)
    print('=== (a) lab tailshape.py re-run on copy of cache %s (mirror tables/tailshape_%s.txt) ===' % (cache, cache))
    print(open(MR + '/work/r3/tables/tailshape_%s.txt' % cache).read())
L0 = pickle.load(open(C5 + '/tailshape_base_LAB.pkl', 'rb')); Lb = pickle.load(open(C5 + '/tailshape_base.pkl', 'rb')); Lf = pickle.load(open(C5 + '/tailshape_fin2.pkl', 'rb'))
print('lab pickle tailshape_base (original copy) shape_lab:', L0['shape_lab'].tolist())
print('re-run on base           shape_lab:', Lb['shape_lab'].tolist(), '| identical to lab pickle:', np.array_equal(L0['shape_lab'], Lb['shape_lab']), '| loso_lab identical:', np.array_equal(L0['loso_lab'], Lb['loso_lab']))
print('re-run on fin2 (final statistics) shape_lab:', Lf['shape_lab'].tolist(), '| loso_lab (morning/noon/afternoon out):', Lf['loso_lab'].tolist())
# ---------------- (b) independent code
lay = pickle.load(open(LAB + '/work/r3/layout/layouts.pkl', 'rb'))
FIDS = ['f%04d' % i for i in range(1, 218)]
def sess(f): n = int(f[1:]); return 0 if n <= 75 else (1 if n <= 158 else 2)
B = {f: np.load(LAB + '/data/%s/frame_target.npz' % f, allow_pickle=True)['boxes'].astype(float) for f in FIDS}
def sites_px(f):
    fr = lay['frames'][f]
    if not fr['registered']: return None
    a, c = fr['G']; S = [s for s in lay['sites'].values() if s['sess'] == fr['sess']]
    z = np.array([complex(*s['map_xy']) for s in S]); p = (z - c) / a; return np.column_stack([p.imag, p.real]), float(fr['scale'])
def nonmine(f, y, x):
    m = np.ones(len(y), bool)
    for b in B[f]: m &= ~((y >= b[0] - 2) & (y <= b[2] + 2) & (x >= b[1] - 2) & (x <= b[3] + 2))
    sp = sites_px(f); P, A = sp
    d = np.hypot(y[:, None] - P[None, :, 0], x[:, None] - P[None, :, 1]).min(1) / A
    return m & (d > 0.5)
def level(n): it = int(np.ceil(max(40, 0.3 * n))) - 1; return min(max(it, 1), n - 1)
def prof_cens(x):
    n = len(x)
    if n < 5: return None
    xs = np.sort(x)[::-1]; it = level(n); t = xs[it]; e = np.sort(xs[:it] - t); r = int(np.ceil(0.7 * it)); e = e[:r]
    if (e <= 0).sum() > 0.2 * r or e[-1] <= 0: return None
    e0 = e[e > 0]; return (e0, it - r, e0[-1])
def prof_lab(x, tfull=None):
    n = len(x)
    if n < 30: return None
    if tfull is None: xs = np.sort(x)[::-1]; t = xs[level(n)]
    else: t = tfull
    e0 = x[x > t] - t; e0 = e0[e0 > 0]
    return (e0, 0, 0.0) if len(e0) >= 10 else None
def ll(k, lists):
    tot = 0.0
    for e, cen, er in lists:
        r = len(e); S = (e ** k).sum() + cen * er ** k; tot += r * np.log(k) - r * np.log(S / r) + (k - 1) * np.log(e).sum() - r
    return tot
def khat(lists):
    o = minimize_scalar(lambda k: -ll(k, lists), bounds=(0.3, 3.0), method='bounded', options=dict(xatol=1e-6)); k = o.x; m = -o.fun
    lo = minimize_scalar(lambda q: abs(ll(q, lists) - (m - 1.92)), bounds=(0.3, k), method='bounded').x
    hi = minimize_scalar(lambda q: abs(ll(q, lists) - (m - 1.92)), bounds=(k, 3.0), method='bounded').x
    return k, lo, hi
for cache in ('base', 'fin2'):
    C = pickle.load(open(C5 + '/%s.pkl' % cache, 'rb')); names = C['names']
    print('\n=== (b) independent pooled profile likelihood, cache %s (k-hat [95%% profile interval]; k with morning / noon / afternoon left out) ===' % cache)
    for variant in ('censored, label-free (all 217 lists)', 'non-mine peaks, level on the non-mine list (lab definition)', 'non-mine peaks, level on the full list (operator fit_law)'):
        print(' ' + variant)
        for k, nm in enumerate(names):
            for b in range(4):
                lists = []; ss = []
                for f in FIDS:
                    T = C['T'][f]; sel = (T[:, 3] == k) & (T[:, 4] == b); x = T[sel, 5 + k]
                    if variant.startswith('censored'): p = prof_cens(x)
                    else:
                        if not lay['frames'][f]['registered']: continue
                        nmk = nonmine(f, T[sel, 0], T[sel, 1])
                        if variant.endswith('(lab definition)'): p = prof_lab(x[nmk])
                        else:
                            if len(x) < 5: continue
                            xs = np.sort(x)[::-1]; p = prof_lab(x[nmk], xs[level(len(x))]) if nmk.sum() >= 30 else None
                    if p is not None: lists.append(p); ss.append(sess(f))
                ss = np.array(ss); kh, lo, hi = khat(lists); ko = [khat([l for l, s in zip(lists, ss) if s != q])[0] for q in range(3)]
                print('   %-3s band %d | lists %3d | k %.3f [%.3f, %.3f] | out %.3f / %.3f / %.3f' % (nm, b, len(lists), kh, lo, hi, *ko))
print('\nPARAMS tail_shape (operators/final/model.py): V (1.01, 1.03, 1.04, 1.10), Th (1.11, 1.07, 1.02, 1.08)')
