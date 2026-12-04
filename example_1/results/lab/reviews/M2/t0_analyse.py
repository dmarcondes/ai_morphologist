# Reviewer M2 (T0 task). t0_analyse.py base_tag tag1 [tag2 ...] : comparison of operator runs that differ only in T0 (and the tables
# re-estimated at it). Run from the lab directory with PYTHONDONTWRITEBYTECODE=1. Reads /tmp/M2/t0/out_<tag>/<w>.pkl, the operator copies
# /tmp/M2/t0/op_<tag>/particles.py and the grain cache work/r2/gr_x1 (read only). Writes only to stdout.
#   1. four error counts + regions on priors (t0_eval.summary = r2_eval.summary)
#   2. answer regions that appear / disappear against the base run (matched within 40 px = 2.8 mm on the same image): place, score in
#      the base and in the variant (score of the nearest region of the other run, answer or not, within 40 px; '-' none), target or not
#   3. calcification answers (mc with score >= mc_threshold) per image class, and how many are common (same place within 1 px)
#   4. score change S(T0') - S(4) of the objects (particles.objects on the cache) that are answers (S >= ln 7) under either
#   5. per cell: b0, tau, ln G at x = 5 and 10
import sys, os, pickle, importlib.util, numpy as np
LAB = '/lab'; os.chdir(LAB)
sys.path.insert(0, f'{LAB}/reviews/M2')
import t0_eval as E
from t0_evalreg import targets
IM = E.IM; WOMEN = E.WOMEN; LN7 = np.log(7.0)
base, tags = sys.argv[1], sys.argv[2:]
OUT = lambda t: f'/tmp/M2/t0/out_{t}'; OP = lambda t: f'/tmp/M2/t0/op_{t}'

sys.path.insert(0, OP(base))                       # detect, body: unchanged in every copy
def load_particles(t):
    spec = importlib.util.spec_from_file_location(f'particles_{t.replace(".", "_")}', f'{OP(t)}/particles.py')
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
P = {t: load_particles(t) for t in [base]+tags}
R = {t: E.load(OUT(t)) for t in [base]+tags}

def intarget(w, im, cy, cx):
    n, dts = targets(w, im)
    return bool(n) and min(dt[int(round(cy)), int(round(cx))] for dt in dts) <= 2.0

print('=== 1. error counts (missed regions / false regions / women missed / false women / regions on priors)')
ANS = {}
for t in [base]+tags:
    line, ans, e = E.summary(R[t], verbose=False); ANS[t] = ans
    print(f'  T0 tag {t:6s} T0 = {P[t].T0}: {line}')

def nearest(regs, cy, cx, rad=40.0):
    best = None
    for r in regs:
        d = np.hypot(r[0]-cy, r[1]-cx)
        if d <= rad and (best is None or d < best[0]): best = (d, r)
    return best[1] if best else None

def why(Rw, im, cy, cx, rad=40.0):
    """what the run that does not answer the place has there: the group without time rules (operator.INFO: final score), dismissals
    by the frame rules (DISMISSED: stable / old, group score), the registered rule (LOG groups: unchanged?), the registration (NFA, m)."""
    out = []
    g = [x for x in Rw['groups'].get(im, []) if np.hypot(x[0]-cy, x[1]-cx) <= rad]
    out.append('group w/o time rules final %.2f' % max(x[2] for x in g) if g else 'no group >= threshold w/o time rules')
    for d in Rw['dismissed'].get(im, []):
        if np.hypot(d[1]-cy, d[2]-cx) <= rad: out.append(f'dismissed {d[0]} (group score {d[3]:.2f})')
    L = Rw['log'].get(im)
    if L:
        for x in L['groups']:
            if np.hypot(x[0]-cy, x[1]-cx) <= rad: out.append(f'registered rule: unchanged={x[3]} (group score {x[2]:.2f})')
        if L['reg'] is not None: out.append('registration NFA %.2f (m %d)' % (L['reg'][0], L['reg'][1]))
    return '; '.join(out)

print('\n=== 2. answer regions that appear (+) / disappear (-) against the base run (matched within 40 px)')
for t in tags:
    print(f'  --- T0 = {P[t].T0} (tag {t}) vs T0 = {P[base].T0} (tag {base})')
    n = 0
    for w in WOMEN:
        for im in IM:
            a0 = ANS[base][(w, im)]; a1 = ANS[t][(w, im)]
            for sgn, A, B, tb in (('-', a0, a1, t), ('+', a1, a0, base)):
                for r in A:
                    if nearest(B, r[0], r[1]) is not None: continue
                    o = nearest(R[tb][w][im]['regs'], r[0], r[1])       # the other run's region there (answer or not)
                    so = '%.2f' % o[2] if o is not None else '-'
                    s0, s1 = (r[2], so) if sgn == '-' else (so, r[2])
                    s0 = s0 if isinstance(s0, str) else '%.2f' % s0; s1 = s1 if isinstance(s1, str) else '%.2f' % s1
                    tg = ('target' if intarget(w, im, r[0], r[1]) else 'not target') if 'recent' in im else 'prior image'
                    print(f'    {sgn} {w} {im:10s} ({r[0]:.0f},{r[1]:.0f}) score T0=4: {s0:>6s}  variant: {s1:>6s}  {tg}  | in the run without it: {why(R[tb][w], im, r[0], r[1])}'); n += 1
    print(f'    ({n} changes; region threshold base {R[base]["w01"]["CC_recent"]["region_threshold"]}, variant {R[t]["w01"]["CC_recent"]["region_threshold"]})')
    # matched answer regions: largest score changes
    d = []; big = []
    for w in WOMEN:
        for im in IM:
            for r in ANS[base][(w, im)]:
                o = nearest(ANS[t][(w, im)], r[0], r[1])
                if o is not None:
                    d.append(o[2]-r[2])
                    if abs(o[2]-r[2]) > 0.5: big.append(f'{w} {im} ({r[0]:.0f},{r[1]:.0f}) {r[2]:.2f} -> {o[2]:.2f}')
    d = np.array(d); print(f'    matched answer regions: {len(d)}; score change median {np.median(d):+.3f}, |change| max {np.abs(d).max():.3f}, '
                           f'quartiles {np.quantile(d, .25):+.3f} {np.quantile(d, .75):+.3f}' if len(d) else '    no matched regions')
    print('    matched answer regions with |score change| > 0.5: ' + ('; '.join(big) if big else 'none'))

def mcs(Rt, w, im):
    o = Rt[w][im]; mc = np.asarray(o['mc'], float).reshape(-1, 3); return mc[mc[:, 2] >= o['mc_threshold']]

print('\n=== 3. calcification answers (mc >= mc_threshold) per image class: base / variant / common (same place within 1 px)')
for t in tags:
    print(f'  --- T0 = {P[t].T0} (tag {t}); mc_threshold base {R[base]["w01"]["CC_recent"]["mc_threshold"]:.4f}, variant {R[t]["w01"]["CC_recent"]["mc_threshold"]:.4f}')
    tot = np.zeros(3, int)
    for im in IM:
        c = np.zeros(3, int)
        for w in WOMEN:
            m0 = mcs(R[base], w, im); m1 = mcs(R[t], w, im); c[0] += len(m0); c[1] += len(m1)
            if len(m0) and len(m1):
                from scipy.spatial import cKDTree
                d, _ = cKDTree(m0[:, :2]).query(m1[:, :2]); c[2] += int((d <= 1.0).sum())
        tot += c
        print(f'    {im:10s}: {c[0]:5d} / {c[1]:5d} / common {c[2]:5d}  (lost {c[0]-c[2]}, new {c[1]-c[2]})')
    print(f'    {"all":10s}: {tot[0]:5d} / {tot[1]:5d} / common {tot[2]:5d}  (lost {tot[0]-tot[2]}, new {tot[1]-tot[2]})')

print('\n=== 4. score change S(T0\') - S(4) of objects (particles.objects on cache x1, all 152 images) with S >= ln 7 under either')
import pickle
DS = {t: {'fine': [], 'body': []} for t in tags}; MISS = {t: 0 for t in tags}; NANS = {t: [0, 0] for t in tags}
for w in WOMEN:
    G = pickle.load(open(f'work/r2/gr_x1/{w}.pkl', 'rb'))
    for im in IM:
        gr, geo = G[im]
        o0, S0, ib0 = P[base].objects(gr, geo)
        k0 = {(round(y, 1), round(x, 1), b >= 0): s for y, x, b, s in zip(o0[:, 0], o0[:, 1], ib0, S0)}
        for t in tags:
            o1, S1, ib1 = P[t].objects(gr, geo)
            k1 = {(round(y, 1), round(x, 1), b >= 0): s for y, x, b, s in zip(o1[:, 0], o1[:, 1], ib1, S1)}
            NANS[t][0] += int((S0 >= LN7).sum()); NANS[t][1] += int((S1 >= LN7).sum())
            for k in set(k0) | set(k1):
                s0 = k0.get(k, -np.inf); s1 = k1.get(k, -np.inf)
                if max(s0, s1) < LN7: continue
                if not (np.isfinite(s0) and np.isfinite(s1)): MISS[t] += 1; continue
                DS[t]['body' if k[2] else 'fine'].append(s1-s0)
q = lambda d: 'n %5d | median %+.3f | quartiles %+.3f %+.3f | 5 %% %+.3f | 95 %% %+.3f | min %+.3f max %+.3f' % (
    len(d), np.median(d), *np.quantile(d, [.25, .75, .05, .95]), d.min(), d.max()) if len(d) else 'n 0'
for t in tags:
    a = np.array(DS[t]['fine']); b = np.array(DS[t]['body'])
    print(f'  --- T0 = {P[t].T0}: objects with S >= ln 7: base {NANS[t][0]}, variant {NANS[t][1]}; present in one run only (below SMIN in the other): {MISS[t]}')
    print('    all objects   ' + q(np.r_[a, b]))
    print('    fine (no body)' + q(a))
    print('    with body     ' + q(b) + '   (score = max(body sharpness S_G, grain scores); S_G does not depend on T0)')
    if len(a):
        print('    fine: share with |dS| > 0.5: %.3f, > 1: %.3f, > 2: %.3f' % ((np.abs(a) > .5).mean(), (np.abs(a) > 1).mean(), (np.abs(a) > 2).mean()))

print('\n=== 5. per cell (octave, length): b0, tau (B_PRIOR) and ln G at x = 5 and x = 10 (ln_tail; exponential: -5, -10)')
TL = P[base].TL
print('  cell        | ' + ' | '.join(f'T0 = {P[t].T0}: b0 tau lnG(5) lnG(10)' for t in [base]+tags))
for k in range(2):
    for j in range(3):
        row = []
        for t in [base]+tags:
            b0, tau = P[t].B_PRIOR[(k, j)]; g5 = float(P[t].ln_tail(5.0, (k, j))); g10 = float(P[t].ln_tail(10.0, (k, j)))
            xm = P[t].G_STEP*(len(P[t].G_SHAPE[(k, j)])-1)
            row.append(f'{b0:.3f} {tau:.3f} {g5:+.2f} {g10:+.2f}{"*" if xm < 10 else " "}')
        print(f'  ({k}, {TL[j]:3s})    | ' + ' | '.join(row))
print('  * : x = 10 beyond the tabulated range of G (extrapolated with the slope over its last two units)')
print('  octaves 2-3 (not used for scores: coarse objects are bodies) b0 tau: ' + ' | '.join(
    f'T0={P[t].T0}: ' + ' '.join('%.3f/%.3f' % P[t].B_PRIOR[(k, j)] for k in (2, 3) for j in range(3)) for t in [base]+tags))
print('  tabulated x_max of G per cell: ' + ' | '.join(f'T0={P[t].T0}: ' + ' '.join('%.1f' % (P[t].G_STEP*(len(P[t].G_SHAPE[(k, j)])-1)) for k in range(2) for j in range(3)) for t in [base]+tags))
