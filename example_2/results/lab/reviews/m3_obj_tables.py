"""Reviewer M, round 3: tables from reviews/m3_obj.py outputs -> /tmp/revM3/obj/result.md (+ tables.pkl)
  python3 reviews/m3_obj_tables.py"""
import os, sys, pickle
for k in ['OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS']: os.environ[k] = '1'
import numpy as np
ROOT = '/lab'; sys.path.insert(0, ROOT + '/reviews'); sys.path.insert(0, ROOT + '/work/r3')
import m3_lib as L3, lab, labels
OUT = '/tmp/revM3/obj'; FIDS = L3.FIDS; SIDX = {f: L3.SE.index(L3.session(f)) for f in FIDS}
R = pickle.load(open(OUT + '/prep.pkl', 'rb')); PS_ = pickle.load(open(OUT + '/passes.pkl', 'rb'))
ST = pickle.load(open(OUT + '/starts.pkl', 'rb')) if os.path.exists(OUT + '/starts.pkl') else None
out = []; RAW = {}
def pr(s=''): print(s, flush=True); out.append(s)
def sig(L): return 1 / (1 + np.exp(-np.clip(L, -50, 50)))
BINS = [(0.2, 0.4), (0.4, 0.6), (0.6, 0.8), (0.8, 0.95)]
def preds_of(Lget): return {f: (lambda L: np.column_stack([R[f]['y'], R[f]['x'], L])[np.argsort(-L, kind='stable')])(Lget(f)) for f in FIDS}
def rel(Ls, codes, ses, persess=True):
    L = np.concatenate(Ls); c = np.concatenate(codes); s = np.concatenate(ses); k = c >= 0; p = sig(L[k]); mn = c[k] > 0; s = s[k]; cells = []
    for lo, hi in BINS:
        m = (p >= lo) & (p < hi)
        cell = '%.2f->%.2f (%d)' % (p[m].mean(), mn[m].mean(), m.sum()) if m.any() else '- (0)'
        if persess: cell += ' [' + ' / '.join('%.2f->%.2f (%d)' % (p[m & (s == i)].mean(), mn[m & (s == i)].mean(), (m & (s == i)).sum()) if (m & (s == i)).any() else '-' for i in range(3)) + ']'
        cells.append(cell)
    return cells
def relf(Lget, sel=None, persess=True):
    fs = [f for f in FIDS if sel is None or sel(f) is not None]
    def pick(f, a): return a if sel is None else a[sel(f)]
    return rel([pick(f, Lget(f)) for f in fs], [pick(f, R[f]['code']) for f in fs], [pick(f, np.full(len(R[f]['code']), SIDX[f])) for f in fs], persess)
def matched_miss(preds):
    res = {f: dict(y=p[:, 0], x=p[:, 1], L=p[:, 2]) for f, p in preds.items()}; E, t = lab.matched(res, 138); return E[:, :2].sum(), E[:, 2].sum(), t

# ------------------------------------------------ 1. passes
PS = [0, 1, 2, 3, 4, 6, 8, 12]
pr('# Object mixture: passes, starts, strata, null  (scripts reviews/m3_obj.py, reviews/m3_obj_tables.py; raw: /tmp/revM3/obj/*.pkl)')
pr(); pr('## 0. checks')
ref = L3.run_all(); pr('m3_lib.run_all (delivered): ' + L3.fmt(*L3.score(ref)))
P1f = preds_of(lambda f: PS_[f]['Lf'][1]); pr('this script, p = 1: ' + L3.fmt(*L3.score(P1f)))
mx = max(float(np.abs(np.sort(ref[f][:, 2]) - np.sort(P1f[f][:, 2])).max()) if len(ref[f]) else 0 for f in FIDS); pr('max |L diff| vs delivered over frames: %.2e' % mx)
pr('calib reproduction (all 7 lab bins not shown; final, bins %s): %s' % (BINS, ' | '.join(relf(lambda f: PS_[f]['Lf'][1], persess=False))))
pr(); pr('## 1. passes (p = number of re-weighting passes; p = 1 delivered)')
pr('p | sensors-only triple | final triple (sum) | answers (final L>=0) | d sum final vs p=1 +- sd | matched 138: misses (thr)')
RAW['passes'] = {}
for p in PS:
    ps = preds_of(lambda f: PS_[f]['Lo'][p]); pf = preds_of(lambda f: PS_[f]['Lf'][p]); ts, _ = L3.score(ps); tf, bf = L3.score(pf)
    nans = sum(int((pf[f][:, 2] >= 0).sum()) for f in FIDS); D, sd = L3.boot(P1f, pf); mm, fa, thr = matched_miss(pf)
    RAW['passes'][p] = dict(sens=ts, fin=tf, nans=nans, D=D, sd=sd, matched=mm, thr=thr)
    pr('%2d | %d/%d/%d | %d/%d/%d (%d) | %d | %+d +- %.1f | %d (%d on no box, thr %.2f)' % (p, *ts, *tf, tf.sum(), nans, D, sd, mm, fa, thr))
pr(); pr('reliability, bins ' + ', '.join('[%.2f,%.2f)' % b for b in BINS) + ': mean posterior -> share on a mine (n) [morning / noon / afternoon]')
for p in PS:
    pr('p=%d sensor: ' % p + ' | '.join(relf(lambda f: PS_[f]['Lo'][p])))
    pr('p=%d final : ' % p + ' | '.join(relf(lambda f: PS_[f]['Lf'][p])))
pr(); pr('convergence: per frame max|L_sensor(p) - L_sensor(p-1)| median / 95%% / max over frames; frames whose sensor answer set changes at p; answers total sensor')
conv = {}
for p in range(1, 13):
    dm = np.array([np.abs(PS_[f]['Lo'][p] - PS_[f]['Lo'][p - 1]).max() if len(PS_[f]['Lo'][p]) else 0 for f in FIDS])
    ch = [f for f in FIDS if not np.array_equal(PS_[f]['Lo'][p] >= 0, PS_[f]['Lo'][p - 1] >= 0)]
    na = sum(int((PS_[f]['Lo'][p] >= 0).sum()) for f in FIDS); conv[p] = dict(dmax=dm, changed=ch)
    pr('p=%2d: %.3g / %.3g / %.3g ; changed %d %s ; sensor answers %d' % (p, np.median(dm), np.percentile(dm, 95), dm.max(), len(ch), ch if len(ch) <= 12 else '', na))
RAW['conv'] = conv
for f in FIDS:
    d = [np.abs(PS_[f]['Lo'][p] - PS_[f]['Lo'][p - 1]).max() if len(PS_[f]['Lo'][p]) else 0 for p in range(8, 13)]
    if max(d) > 0.01: pr('not settled at p=8..12: %s max|dL| %s ; sensor answers %s ; L(12)-L(10) max %.2e' % (f, np.round(d, 3).tolist(), [int((PS_[f]['Lo'][p] >= 0).sum()) for p in range(8, 13)], np.abs(PS_[f]['Lo'][12] - PS_[f]['Lo'][10]).max()))
na = np.array([[int((PS_[f]['Lo'][p] >= 0).sum()) for p in range(13)] for f in FIDS])
dr = [(f, na[i].tolist()) for i, f in enumerate(FIDS) if na[i, 12] != na[i, 1] or (na[i, 12] == 0 and na[i, 1] > 0)]
pr('frames whose number of sensor answers at p=12 differs from p=1 (counts p=0..12):')
for f, c in dr: pr('   %s %s  (m=%d)' % (f, c, len(R[f]['Mstat'])))
mono = [(f, c) for f, c in dr if all(np.diff(c[1:]) >= 0) and c[12] > c[1] or (c[12] == 0 and c[1] > 0)]
pr('of which monotone growing from p=1 or collapsing to 0: %s' % [f for f, _ in mono])

# ------------------------------------------------ 2. starts
if ST is not None:
    pr(); pr('## 2. starts (48 starts (a, q, pi*m); J as stated by the reviewer, mu = pi*m; end points distinct if some L differs > 0.05)')
    for key, nm in (('first', 'first fit alone (law of all objects)'), ('second', 'pass-1 fit (z from the delivered first fit)')):
        fr = [f for f in FIDS if ST[f] is not None]; multi = [f for f in fr if len(ST[f][key]) > 1]
        notbest = []
        for f in fr:
            g = ST[f][key]; Js = [e['J'] for e in g]; dg = [i for i, e in enumerate(g) if ST[f]['deliv'] in e['members']][0]
            if Js[dg] < max(Js) - 1e-6: notbest.append((f, Js[dg] - max(Js), g[dg]['nans'], g[int(np.argmax(Js))]['nans']))
        pr('%s: frames %d; with >1 end point %d; delivered start not at best J %d' % (nm, len(fr), len(multi), len(notbest)))
        pr('   delivered not best (frame, J_deliv - J_best, answers deliv, answers best): ' + '; '.join('%s %.2f %d->%d' % t for t in notbest))
        spread = [max(e['J'] for e in ST[f][key]) - min(e['J'] for e in ST[f][key]) for f in multi]
        dans = [f for f in multi if len(set(e['nans'] for e in ST[f][key])) > 1]
        pr('   frames with >1 end point: J spread (max-min) median %.4f, max %.4f; frames whose end points differ in number of answers: %d %s' % (np.median(spread), max(spread), len(dans), [(f, [(round(e['J'], 3), e['nans'], len(e['members'])) for e in ST[f][key]]) for f in dans]))
        hist = np.bincount([len(ST[f][key]) for f in fr]); pr('   number of end points per frame (count of frames for 1,2,...): %s' % hist[1:].tolist())
    for f in ('f0164', 'f0191', 'f0195'):
        for key in ('first', 'second'):
            pr('%s %s (m=%d): ' % (f, key, len(R[f]['Mstat'])) + '; '.join('J=%.2f ans=%d a=%.3f q=%.2f mu=%.2f nstarts=%d%s' % (e['J'], e['nans'], e['par']['a'], e['par']['q'], e['par']['mu'], len(e['members']), ' *deliv' if ST[f]['deliv'] in e['members'] else '') for e in ST[f][key]))
    for k2, nm in (('Lf_best', 'best-J first fit and best-J pass-1 fit'), ('Lf_best1', 'best-J first fit, pass-1 fit from the delivered start')):
        pb = preds_of(lambda f: ST[f][k2] if ST[f] is not None else PS_[f]['Lf'][1]); ps = preds_of(lambda f: ST[f][k2.replace('Lf', 'Lo')] if ST[f] is not None else PS_[f]['Lo'][1])
        D, sd = L3.boot(P1f, pb); pr('every frame at %s: sensors %d/%d/%d ; final %s ; d vs delivered %+d +- %.1f' % ((nm,) + tuple(L3.score(ps)[0]) + (L3.fmt(*L3.score(pb)), D, sd)))

    # stationarity of J in mu at the delivered end points (code's mu step is the Poisson MAP, not the Bernoulli-pi maximiser of J)
    import m3_obj as O; dl = []; dmu = []
    for f in FIDS:
        Mst = R[f]['Mstat']; m = len(Mst)
        if m < 5 or PS_[f]['par'][1]['mu'] < 0.5: continue
        z1 = PS_[f]['z'][1]; pa = PS_[f]['par'][1]; a, q, mu = pa['a'], pa['q'], pa['mu']; mu = float(np.clip(mu / m, 1e-6, 0.5)) * m
        g = np.linspace(max(mu * 0.5, 1e-4), mu * 1.5 + 1e-3, 2001); Jg = [O.Jobj(z1, a, q, x, m) for x in g]; mb = g[int(np.argmax(Jg))]
        dmu.append(mb - mu); dl.append(abs(np.log(mb / (m - mb)) - np.log(mu / (m - mu))))
    pr('J in mu at the delivered pass-1 end point (a, q fixed; frames with mu >= 0.5): argmax_mu J - code mu: median %.4f, max |.| %.4f ; resulting |d L| max %.4f' % (np.median(dmu), np.max(np.abs(dmu)), max(dl)))

# ------------------------------------------------ 3. strata
pr(); pr('## 3. strata of the delivered posterior (p = 1); cells: mean posterior -> share on a mine (n), bins ' + ', '.join('[%.2f,%.2f)' % b for b in BINS))
def cls(n): return np.digitize(n, [3, 6, 11])   # 0: 1-2, 1: 3-5, 2: 6-10, 3: >10
CN = ['1-2', '3-5', '6-10', '>10']
T = lab.targets()
def atmax(f):
    B, cl = T[f]; a = np.array([c.startswith('at') for c in cl]); return np.max(np.maximum(B[a, 2] - B[a, 0], B[a, 3] - B[a, 1])) if a.any() else np.nan
pr('frames with largest AT box side < 13 px: %d %s' % (sum(atmax(f) < 13 for f in FIDS), [f for f in FIDS if atmax(f) < 13]))
lt = labels.layout('r3')
def at_size(f):   # the lab's definition (work/r3/final/error_groups.py): layout AT size of the frame, else median AT box sqrt(area)
    B, cl = T[f]; at = np.array([c.startswith('at') for c in cl]); s = np.sqrt((B[:, 2] - B[:, 0] + 1) * (B[:, 3] - B[:, 1] + 1))
    if lt.registered(f): return float(lt.frame_at_size(f))
    return float(np.median(s[at])) if at.any() else float(np.median(s) / 0.45)
high = [f for f in FIDS if at_size(f) < 13]; pr('frames above about 25 m by the lab definition (error_groups.at_size < 13): %d %s ; used below' % (len(high), high))
strata = [('owned ' + CN[k], lambda f, k=k: np.nonzero(cls(R[f]['nown']) == k)[0]) for k in range(4)]
strata += [('band %d' % b, lambda f, b=b: np.nonzero(R[f]['fband'] == b)[0]) for b in range(4)]
strata += [('founder ' + nm, lambda f, s=s: np.nonzero(R[f]['fstat'] == s)[0]) for s, nm in ((0, 'visible'), (1, 'thermal'))]
strata += [('high (AT<13px)', lambda f: None if f not in high else np.arange(len(R[f]['code']))), ('low', lambda f: None if f in high else np.arange(len(R[f]['code'])))]
RAW['strata'] = {}
for nm, sel in strata:
    a = relf(lambda f: PS_[f]['Lo'][1], sel, False); b = relf(lambda f: PS_[f]['Lf'][1], sel, False); RAW['strata'][nm] = (a, b)
    pr('%-16s sensor: %s' % (nm, ' | '.join(a))); pr('%-16s final : %s' % ('', ' | '.join(b)))

# ------------------------------------------------ 4. null of M by size
pr(); pr('## 4. null: objects with code 0 (registered frames, m >= 5); share with z > t over exp(-t), z of the delivered pass-1 law; t = 1, 2, 3, 4, 6')
Z = [];
for f in FIDS:
    if len(R[f]['Mstat']) < 5: continue
    Z.append(np.column_stack([PS_[f]['z'][1], R[f]['code'], cls(R[f]['nown']), R[f]['fband'], R[f]['nown']]))
Z = np.concatenate(Z); ts = (1, 2, 3, 4, 6); RAW['null'] = Z
def nrow(m): v = Z[m, 0]; return '  '.join('%.2f' % ((v > t).mean() / np.exp(-t)) for t in ts) + '  (n=%d)' % m.sum()
non = Z[:, 1] == 0; pr('all: ' + nrow(non))
for k in range(4): pr('owned %-4s: ' % CN[k] + nrow(non & (Z[:, 2] == k)))
for b in range(4): pr('band %d    : ' % b + nrow(non & (Z[:, 3] == b)))
mine = (Z[:, 1] >= 1) & (Z[:, 1] <= 3)
pr('mean candidates owned, per band 0..3: non-mine ' + ' / '.join('%.2f' % Z[non & (Z[:, 3] == b), 4].mean() for b in range(4)) + ' ; mine ' + ' / '.join('%.2f' % Z[mine & (Z[:, 3] == b), 4].mean() for b in range(4)))
pr('mean candidates owned all bands: non-mine %.2f (n=%d) ; mine %.2f (n=%d)' % (Z[non, 4].mean(), non.sum(), Z[mine, 4].mean(), mine.sum()))

# ------------------------------------------------ 5. held out
pr(); pr('## 5. held-out reliability: work/r3/runs/loso_final5/full.pkl (per frame y, x, L, L_sensor of the held-out frames)')
H = lab.load('loso_final5'); Ls = []; Lf = []; cs = []; ss = []
for f in FIDS:
    r = H[f]; B = T[f][0]; c, _, _ = labels.point_labels(f, r['y'], r['x'], B, 'r3'); Ls.append(r['L_sensor']); Lf.append(r['L']); cs.append(c); ss.append(np.full(len(c), SIDX[f]))
pr('held-out triple final: ' + L3.fmt(*L3.score({f: np.column_stack([H[f]['y'], H[f]['x'], H[f]['L']]) for f in FIDS})))
pr('held out sensor: ' + ' | '.join(rel(Ls, cs, ss))); pr('held out final : ' + ' | '.join(rel(Lf, cs, ss)))
open(OUT + '/result.md', 'w').write('\n'.join(out) + '\n'); pickle.dump(RAW, open(OUT + '/tables.pkl', 'wb'))
