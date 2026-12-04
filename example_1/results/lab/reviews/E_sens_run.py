"""Reviewer E, sensitivity study, step 2-3: run the delivered operator (a COPY in /tmp/reviewE/sens/op) from cached
grains, with one constant perturbed, and score it with E's own implementation of PROBLEM.md's matching.

The operator's own run(unit) is called unchanged; only operator.grains (the name analyse() calls) is replaced by a stub
returning the cached (o, geo) of the image. Images are passed as zero-memory broadcast arrays of the right shape (run()
only uses their shape once the grains are given).

Usage: python E_sens_run.py NAME [CONST=VALUE ...] [GRAINS=dir] [SAVE=1]
  CONST in DELTA_COARSE T0 D_ZONE RLOC TOL_T TOL_V SUP CLEAR RHO SD_S E_SINGLE E_PAIR
Writes /tmp/reviewE/sens/res/NAME.json (per woman: errors, missed targets, false regions, prior regions, checks)."""
import os, sys, json, glob, math, time, importlib.util
os.environ.setdefault('OMP_NUM_THREADS', '1'); os.environ.setdefault('NUMBA_NUM_THREADS', '1')
OPDIR = '/tmp/reviewE/sens/op'
LAB = '/lab'
sys.path.insert(0, OPDIR)
import numpy as np
from scipy import ndimage as ndi

spec = importlib.util.spec_from_file_location('op_final_copy', f'{OPDIR}/operator.py')
opf = importlib.util.module_from_spec(spec); spec.loader.exec_module(opf)
import particles, groups, temporal, views, detect
for m in (opf, particles, groups, temporal, views, detect):
    assert os.path.abspath(m.__file__).startswith(OPDIR), m.__file__
assert opf.evidence is particles.evidence and opf.groups is groups and opf.temporal is temporal and opf.views is views

name = sys.argv[1]; GR = '/tmp/reviewE/sens/grains'; SAVE = False; pert = {}; ONLY = None
for a in sys.argv[2:]:
    k, v = a.split('=')
    if k == 'GRAINS': GR = v
    elif k == 'WOMEN': ONLY = v.split(',')
    elif k == 'SAVE': SAVE = bool(int(v))
    else: pert[k] = float(v)

# ---- perturbations (defaults bound at definition time are patched through __defaults__) ----
for k, v in pert.items():
    if k == 'DELTA_COARSE':
        particles.DELTA_COARSE = v; particles.evidence.__defaults__ = (v,)
    elif k == 'T0':
        particles.T0 = v; particles.tail_fit.__defaults__ = (v,)
    elif k in ('D_ZONE', 'E_SINGLE', 'E_PAIR'):
        setattr(opf, k, v)
    elif k in ('RLOC', 'SUP', 'CLEAR'):
        setattr(groups, k, v)
    elif k == 'TOL_T':
        temporal.TOL_T = v; temporal.stable.__defaults__ = (v,)
        temporal.constellation.__defaults__ = (v, temporal.constellation.__defaults__[1])
    elif k == 'RHO':
        temporal.RHO = v; temporal.constellation.__defaults__ = (temporal.constellation.__defaults__[0], v)
    elif k == 'SD_S':
        temporal.SD_S = v
    elif k == 'TOL_V':
        views.TOL_V = v; views.pairs.__defaults__ = (v,); views.band.__defaults__ = (v,)
    else:
        raise SystemExit(f'unknown constant {k}')
STATE = dict(delta=particles.evidence.__defaults__, T0=(particles.T0, particles.tail_fit.__defaults__), D_ZONE=opf.D_ZONE,
             RLOC=groups.RLOC, SUP=groups.SUP, CLEAR=groups.CLEAR, stable=temporal.stable.__defaults__,
             constellation=temporal.constellation.__defaults__, SD_S=temporal.SD_S, pairs=views.pairs.__defaults__,
             band=views.band.__defaults__, E_SINGLE=opf.E_SINGLE, E_PAIR=opf.E_PAIR)

# ---- instrumentation: count calls whose outcome a perturbation may change (to verify it acts) ----
CNT = dict(stable_true=0, stable_calls=0, old_true=0, old_calls=0, pairs=0, pairs_calls=0)
_stable, _old, _pairs = temporal.stable, temporal.old, views.pairs
def stable_w(*a, **k):
    r = _stable(*a, **k); CNT['stable_calls'] += 1; CNT['stable_true'] += bool(r); return r
def old_w(*a, **k):
    r = _old(*a, **k); CNT['old_calls'] += 1; CNT['old_true'] += bool(r); return r
def pairs_w(*a, **k):
    r = _pairs(*a, **k); CNT['pairs_calls'] += 1; CNT['pairs'] += len(r); CNT['pair_score_sum'] += sum(x[2] for x in r); return r
CNT.update(pair_score_sum=0.0, an_groups=0, an_score_sum=0.0, an_S_sum=0.0, an_members=0, final_sum=0.0)
_analyse = opf.analyse
def analyse_w(*a, **k):
    r = _analyse(*a, **k)
    CNT['an_groups'] += len(r['regions']); CNT['an_score_sum'] += sum(g['score'] for g in r['regions'])
    CNT['an_S_sum'] += float(r['S'][r['alive']].sum()); CNT['an_members'] += sum(len(g['mem']) for g in r['regions'])
    return r
opf.analyse = analyse_w
CNT.update(cons_calls=0, cons_j=0, cons_nfa_le1=0, cons_z_sum=0.0)
_cons = temporal.constellation
def cons_w(P, SP, *a, **k):
    r = _cons(P, SP, *a, **k); CNT['cons_calls'] += 1; CNT['cons_j'] += r[0]; CNT['cons_nfa_le1'] += r[1] <= 1.0
    CNT['cons_z_sum'] += r[2]*np.sqrt(len(P))/temporal.SD_S
    return r
temporal.constellation = cons_w                       # old() looks constellation up as a module global
temporal.stable = stable_w; temporal.old = old_w; views.pairs = pairs_w   # answer() looks them up as module attributes

CACHE = {}
def grains_stub(a, px=None):
    o, geo, pxc = CACHE[id(a)]
    assert abs(pxc-px) < 1e-12
    return o, geo
opf.grains = grains_stub


def load_grains(w, im):
    z = np.load(f'{GR}/{w}_{im}.npz')
    geo = dict(off=tuple(int(v) for v in z['off']), q=float(z['q']), d=z['d'], area=float(z['area']))
    return z['o'], geo, float(z['px'])


def targets(w, im):
    t = np.load(f'{LAB}/data/{w}/{im}_target.npz')['region_mask']
    lab, n = ndi.label(t, structure=np.ones((3, 3)))
    lab4, n4 = ndi.label(t)
    assert n == n4, (w, im, n, n4)
    return [np.argwhere(lab == i+1) for i in range(n)]


def score_image(lab, scores, thr, comps, px):
    """PROBLEM.md: answer region -> nearest target (distance centroid -> target pixels, 0 inside); found if <= 2 mm;
    each target found once, by the highest-scoring region assigned to it. Returns found flags, list of false regions."""
    ks = [k for k in range(len(scores)) if scores[k] >= thr]
    assign = {}; false = []
    for k in ks:
        yx = np.argwhere(lab == k+1)
        if len(yx) == 0: false.append((k, None, None)); continue
        c = yx.mean(0)
        if comps:
            ds = [float(np.sqrt(((cp-c)**2).sum(1)).min())*px for cp in comps]
            j = int(np.argmin(ds))
            if ds[j] <= 2.0: assign.setdefault(j, []).append(k); continue
        false.append((k, float(c[0]), float(c[1])))
    found = [False]*len(comps)
    for j, lst in assign.items():
        lst = sorted(lst, key=lambda k: -scores[k]); found[j] = True
        false += [(k, None, None) for k in lst[1:]]
    return found, false, len(ks)


def main():
    t0 = time.time()
    women = sorted(os.path.basename(d) for d in glob.glob(f'{LAB}/data/w*'))
    if ONLY: women = [w for w in women if w in ONLY]
    out = dict(name=name, pert=pert, state={k: str(v) for k, v in STATE.items()}, women={})
    savedir = f'/tmp/reviewE/sens/out/{name}'
    for w in women:
        ims = sorted(os.path.basename(f)[:-5] for f in glob.glob(f'{LAB}/data/{w}/*.json'))
        unit = dict(id='unit', images={}, meta={})
        for im in ims:
            meta = json.load(open(f'{LAB}/data/{w}/{im}.json'))
            a = np.broadcast_to(np.zeros((), np.uint16), (meta['rows'], meta['cols']))
            CACHE[id(a)] = load_grains(w, im)
            unit['images'][im] = a; unit['meta'][im] = meta
        res = opf.run(unit)
        rw = dict(missed=[], false=[], prior_regions=0, n_targets=0, recent_regions=0)
        for im in ims:
            r = res[im]; px = float(unit['meta'][im]['pixel_size_mm'])
            thr = float(r['region_threshold']); sc = np.asarray(r['region_scores'])
            if SAVE:
                os.makedirs(savedir, exist_ok=True)
                np.savez_compressed(f'{savedir}/{w}_{im}.npz', region_labels=r['region_labels'], region_scores=sc)
            CNT['final_sum'] += float(sc.sum())
            if unit['meta'][im]['round'] == 'prior':
                rw['prior_regions'] += int((sc >= thr).sum()); continue
            comps = targets(w, im)
            found, false, nans = score_image(r['region_labels'], sc, thr, comps, px)
            rw['n_targets'] += len(comps); rw['recent_regions'] += nans
            rw['missed'] += [f'{w} {im}' for f_ in found if not f_]
            rw['false'] += [f'{w} {im}' for _ in false]
        rw['has'] = rw['n_targets'] > 0; rw['diag'] = rw['recent_regions'] > 0
        rw['woman_missed'] = rw['has'] and not rw['diag']; rw['woman_false'] = (not rw['has']) and rw['diag']
        out['women'][w] = rw
        for k in list(CACHE): del CACHE[k]
        print(w, len(rw['missed']), len(rw['false']), rw['diag'], rw['prior_regions'], f'{time.time()-t0:.0f}s', flush=True)
    W = out['women'].values()
    out['totals'] = dict(missed=sum(len(r['missed']) for r in W), false=sum(len(r['false']) for r in W),
                         women_missed=sum(r['woman_missed'] for r in W), women_false=sum(r['woman_false'] for r in W),
                         prior_regions=sum(r['prior_regions'] for r in W),
                         prior_women=sum(r['prior_regions'] > 0 for r in W), targets=sum(r['n_targets'] for r in W))
    out['counters'] = CNT; out['time_s'] = time.time()-t0
    os.makedirs('/tmp/reviewE/sens/res', exist_ok=True)
    json.dump(out, open(f'/tmp/reviewE/sens/res/{name}.json', 'w'), indent=1)
    print('TOTALS', out['totals'], CNT, flush=True)


main()
