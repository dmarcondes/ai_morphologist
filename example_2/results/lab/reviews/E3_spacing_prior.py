"""E3 spacing, task 5: the prior on the number of mines. Delivered: mu ~ Gamma(1, 0.0867) (exponential, mean 11.5),
PARAMS['mines'], used by the candidate mixture (consistent unit c) and by the object mixture. Alternative: the lab's
Gamma(6.16, 0.534) (cfg_ref3: mines_shape/rate at candidate level and obj_mines at object level), here put into
PARAMS['mines'] of the delivered model (every other constant as delivered; the lab's ref3 had its own re-estimated
priors). Cache fin3 (= organiser outputs).
 (a) f0164, f0191, f0195 (no answer): boxes; lambda and mu of the candidate fit, mu of the object fit; top 5 objects
     under both priors and whether each is on a box; for each box the best object on it.
 (b) frames from above about 25 m: my definition (median AT box half-size, sqrt of the inclusive box area / 2, < 6.5 px)
     and the lab's list (work/r3/final/error_groups.py at_size: layout scale when registered); errors under both priors.
 (c) all 217 frames under both priors.
  python3 reviews/E3_spacing_prior.py -> prints"""
import os, sys, importlib.util
import numpy as np
L_ = importlib.util.spec_from_file_location('e3lib', '/lab/reviews/E3_spacing_lib.py'); E3 = importlib.util.module_from_spec(L_); L_.loader.exec_module(E3)
M = E3.model(); SH = (512, 640)
PE = M.PARAMS; PG = dict(M.PARAMS, mines=(6.16, 0.534))
C = E3.cache('fin3'); NOANS = ['f0164', 'f0191', 'f0195']

def bdist(B, y, x):
    return np.hypot(np.maximum(np.maximum(B[:, 0] - y, y - B[:, 2]), 0), np.maximum(np.maximum(B[:, 1] - x, x - B[:, 3]), 0))

def job(f):
    out = {}
    for tag, P in (('exp', PE), ('gam', PG)):
        y, x, Lo, r, aux = E3.sensor_stage(C['T'][f], C['names'], P); Lf, d0, P1 = M.spacing(y, x, Lo, r, SH, P['spacing'])
        out[tag] = dict(y=y, x=x, Ls=Lo, L=Lf, r=r, lam=aux['par']['lam'], a=aux['par']['a'], q=aux['par']['q'], obj=aux['obj'], P1=P1, d0=d0, c=P['unit_c'])
    return f, out

def at_half(f):
    B, cl = E3.targets(f); at = np.array([c.startswith('at') for c in cl]); s = np.sqrt((B[:, 2] - B[:, 0] + 1) * (B[:, 3] - B[:, 1] + 1)) / 2
    return float(np.median(s[at])) if at.any() else np.nan

if __name__ == '__main__':
    with E3.pool(3) as p: R = dict(p.map(job, E3.FIDS, chunksize=4))
    print('== (a) frames without an answer under the delivered prior')
    for f in NOANS:
        B, cl = E3.targets(f); print('%s (%s): %d boxes' % (f, E3.session(f), len(B)))
        for i in range(len(B)): print('   box %d %s [%d %d %d %d] half-size %.1f px' % (i, cl[i], *B[i], np.sqrt((B[i, 2] - B[i, 0] + 1) * (B[i, 3] - B[i, 1] + 1)) / 2))
        for tag in ('exp', 'gam'):
            d = R[f][tag]; o = d['obj']
            print('   prior %s: candidate fit lambda %.3f (mu = lambda/c = %.3f mines, c %.2f), a %s, q_V %.3f; object fit mu %.3f, a %.3f, q %.3f; P1 %s; answers %d; errors %s' % (
                tag, d['lam'], d['lam'] / d['c'], d['c'], np.round(d['a'], 3).tolist(), d['q'][0, 0], o.get('mu', np.nan), o.get('a', np.nan), o.get('q', np.nan),
                'none' if d['P1'] is None else '%.3f' % d['P1'], int((d['L'] >= 0).sum()), E3.count(np.column_stack([d['y'], d['x'], d['L']]), 0.0, B, cl)))
            for k, i in enumerate(np.argsort(-d['L'])[:5]):
                bd = bdist(B, d['y'][i], d['x'][i]); bi = int(np.argmin(bd))
                print('      top %d: y %3.0f x %3.0f r %4.1f sensor %6.2f final %6.2f  %s' % (k + 1, d['y'][i], d['x'][i], d['r'][i], d['Ls'][i], d['L'][i], ('ON box %d' % bi) if bd[bi] <= 2 else 'off boxes (nearest box %d at %.0f px)' % (bi, bd[bi])))
            for bi in range(len(B)):
                bd = np.array([bdist(B[bi:bi + 1], yy, xx)[0] for yy, xx in zip(d['y'], d['x'])]); on = np.nonzero(bd <= 2)[0]
                if len(on): i = on[np.argmax(d['L'][on])]; print('      box %d: best object on it final %.2f (sensor %.2f), rank %d of %d' % (bi, d['L'][i], d['Ls'][i], int((d['L'] > d['L'][i]).sum()) + 1, len(d['L'])))
                else: print('      box %d: no object within 2 px' % bi)
    print('\n== (b) frames from above about 25 m')
    mine = [f for f in E3.FIDS if at_half(f) < 6.5]
    sys.path.insert(0, os.path.join(E3.ROOT, 'work', 'r3')); import labels    # read-only: the layout's frame scale
    lt = labels.layout('r3')
    def lab_at(f):
        B, cl = E3.targets(f); at = np.array([c.startswith('at') for c in cl]); s = np.sqrt((B[:, 2] - B[:, 0] + 1) * (B[:, 3] - B[:, 1] + 1))
        if lt.registered(f): return float(lt.frame_at_size(f))
        return float(np.median(s[at])) if at.any() else float(np.median(s) / 0.45)
    labl = [f for f in E3.FIDS if lab_at(f) < 13]
    print('my definition (median AT box half-size < 6.5 px): %d frames: %s' % (len(mine), ' '.join('%s(%.1f)' % (f, at_half(f)) for f in mine)))
    print("lab's definition (error_groups.py, layout scale < 13 px): %d frames: %s" % (len(labl), ' '.join(labl)))
    print('in mine only: %s; in the lab\'s only: %s' % (sorted(set(mine) - set(labl)), sorted(set(labl) - set(mine))))
    for nm, fl in (('no-answer frames', NOANS), ('above 25 m (mine)', mine), ("above 25 m (lab's list)", labl), ('all 217', E3.FIDS)):
        for tag in ('exp', 'gam'):
            for key in ('Ls', 'L'):
                E = E3.errors({f: np.column_stack([R[f][tag]['y'], R[f][tag]['x'], R[f][tag][key]]) for f in fl}); t = E3.triple(E)
                extra = '' if nm != 'all 217' else ' | ' + ' '.join('%s %d/%d/%d' % (s, *v) for s, v in E3.by_session(E).items())
                print('%-26s prior %s %-12s %d / %d / %d (sum %d; boxes %d); frames without an answer %d%s' % (nm, tag, 'sensors only' if key == 'Ls' else 'final', *t, t.sum(), sum(len(E3.targets(f)[0]) for f in fl), sum((R[f][tag][key] >= 0).sum() == 0 for f in fl), extra))
    print('\nper frame above 25 m (my list U lab list): fid AT-half | exp final (AP/AT/nobox) | gam final | answers exp/gam | object mu exp/gam')
    for f in sorted(set(mine) | set(labl)):
        e = [E3.count(np.column_stack([R[f][t]['y'], R[f][t]['x'], R[f][t]['L']]), 0.0, *E3.targets(f)) for t in ('exp', 'gam')]
        print('  %s %.1f | %s | %s | %d/%d | %.2f/%.2f' % (f, at_half(f), e[0], e[1], (R[f]['exp']['L'] >= 0).sum(), (R[f]['gam']['L'] >= 0).sum(), R[f]['exp']['obj'].get('mu', np.nan), R[f]['gam']['obj'].get('mu', np.nan)))
    # paired block bootstrap of gam - exp on all 217 frames (blocks of 10 consecutive frames within a session, as lab.boot)
    Ee = np.array([E3.count(np.column_stack([R[f]['exp']['y'], R[f]['exp']['x'], R[f]['exp']['L']]), 0.0, *E3.targets(f)) for f in E3.FIDS])
    Eg = np.array([E3.count(np.column_stack([R[f]['gam']['y'], R[f]['gam']['x'], R[f]['gam']['L']]), 0.0, *E3.targets(f)) for f in E3.FIDS])
    dv = (Eg - Ee); dv = np.column_stack([dv.sum(1), dv]); ses = np.array([E3.session(f) for f in E3.FIDS]); rng = np.random.default_rng(20261129); B = 2000; tot = np.zeros((B, 4))
    for s in E3.SE:
        idx = np.nonzero(ses == s)[0]; bl = [idx[j:j + 10] for j in range(0, len(idx), 10)]; bs = np.array([dv[b].sum(0) for b in bl])
        tot += bs[rng.integers(0, len(bl), size=(B, len(bl)))].sum(1)
    print('\nGamma - exponential on 217 frames (final): sum %+d +- %.1f; AP %+d +- %.1f; AT %+d +- %.1f; no box %+d +- %.1f (paired block bootstrap, 2000 draws)' % tuple(np.ravel(np.column_stack([dv.sum(0), tot.std(0)]))))
