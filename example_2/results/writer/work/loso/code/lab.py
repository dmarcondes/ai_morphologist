"""Round-3 lab utilities: candidate-table caches, runs of the inference from a cache, evaluation, paired bootstrap.
The staging operator is work/r3/model.py (candidates(rgb, lwir, P) and infer(T, names, shape, P)).
  python3 work/r3/lab.py build CACHE [nproc] [k=v ...]      statistics + candidate tables -> work/r3/cache/CACHE.pkl
  python3 work/r3/lab.py run CACHE RUN [nproc] [k=v ...]    inference from the cache -> work/r3/runs/RUN/{full.pkl,dev.npz,report.txt}
  python3 work/r3/lab.py cmp RUN_A RUN_B                    paired block bootstrap of B - A (threshold and matched point)
Never put a directory holding an operator.py on sys.path."""
import os
for _k in ['OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS']: os.environ[_k] = '1'
import sys, json, pickle, time, importlib.util
import numpy as np, multiprocessing as mp
ROOT = '/lab_writer/lab'   # REPRO: lab read in place
OUT = '/lab_writer/writer/work/loso/out'   # LOSO copy: all writes here
sys.path.insert(0, os.path.join(ROOT, 'work', 'lib')); import evalmines
FIDS = ['f%04d' % i for i in range(1, 218)]; SE = ['morning', 'noon', 'afternoon']
def session(f): n = int(f[1:]); return 'morning' if n <= 75 else ('noon' if n <= 158 else 'afternoon')
SIDX = np.array([SE.index(session(f)) for f in FIDS])
def load_module(path, name):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sys.modules[name] = m; sp.loader.exec_module(m); return m
_M = {}
def model(path=None):
    path = os.path.abspath(path or os.path.join(os.path.dirname(os.path.abspath(__file__)), 'model.py'))
    if path not in _M: _M[path] = load_module(path, 'r3_model_%d' % len(_M))
    return _M[path]
def params(over=None, path=None):
    P = dict(model(path).PARAMS)
    for k, v in (over or {}).items():
        if isinstance(v, dict) and isinstance(P.get(k), dict): d = dict(P[k]); d.update(v); P[k] = d
        else: P[k] = v
    return P
_T = None
def targets():
    global _T
    if _T is None: _T = {f: (lambda t: (t['boxes'].astype(float), np.array([str(c) for c in t['classes']])))(np.load(os.path.join(ROOT, 'data', f, 'frame_target.npz'), allow_pickle=True)) for f in FIDS}
    return _T
# ------------------------------------------------------------------ caches
_G = {}
def _build_job(f):
    M = model(_G['path']); d = os.path.join(ROOT, 'data', f)
    fn = _G.get('fn') or M.candidates
    if _G.get('fn') is None: _G['meta'] = True
    out = fn(np.load(d + '/rgb.npy'), np.load(d + '/lwir.npy'), _G['P']) if not _G.get('meta') else fn(np.load(d + '/rgb.npy'), np.load(d + '/lwir.npy'), _G['P'], json.load(open(d + '/frame.json')))
    return (f,) + tuple(out) + ((None,) if len(out) == 2 else ())
def build(cache, over=None, nproc=4, path=None, fn=None, meta=False):
    """fn: optional callable(rgb, lwir, P[, meta]) -> (T, names) from a statistics module (spec 'file.py:function')"""
    _G.update(path=path, P=params(over, path), fn=fn, meta=meta)
    with mp.get_context('fork').Pool(nproc) as p: R = p.map(_build_job, FIDS, chunksize=2)
    C = dict(T={r[0]: r[1] for r in R}, names=R[0][2], aux={r[0]: r[3] for r in R}, over=over or {}, model=path)
    pickle.dump(C, open(os.path.join(OUT, 'cache', cache + '.pkl'), 'wb')); return C
def load_cache(cache):
    return pickle.load(open(os.path.join(ROOT, 'work', 'r3', 'cache', cache + '.pkl'), 'rb'))
# ------------------------------------------------------------------ runs
def _run_job(f):
    M = model(_G['path']); C = _G['C']; t = time.time()
    out, info = M.infer(C['T'][f], C['names'], (512, 640), _G['P'], True, (C.get('aux') or {}).get(f))
    T = info['T']; dec = info['decider']
    return f, dict(y=out[:, 0], x=out[:, 1], L=out[:, 2], L_sensor=info['L_sensor'], r=info['r'], band=T[dec, 4].astype(int), stat=T[dec, 3].astype(int),
                   U=info['U'][dec], par=info['par'], khat=info.get('khat'), spacing=info['spacing'], obj=info['obj'], seconds=time.time() - t,
                   cand=dict(L=info['Lc'], U=info['U'], owner_rank=np.argsort(info['order'])[info['owner']], y=T[:, 0], x=T[:, 1], r=T[:, 2], stat=T[:, 3].astype(int), band=T[:, 4].astype(int), own=info['own']) if _G.get('keep') else None)
def run(cache, over=None, nproc=6, path=None, keep=False, fids=None):
    """returns {fid: dict(y, x, L (final log-odds), L_sensor, r, band, stat, U, par, spacing, obj, [cand])}"""
    C = load_cache(cache) if isinstance(cache, str) else cache
    _G.update(path=path, P=params(over, path), C=C, keep=keep)
    nproc = min(nproc, 4)   # LOSO copy: at most 4 processes
    with mp.get_context('fork').Pool(nproc) as p: return dict(p.map(_run_job, fids or FIDS, chunksize=4))
def save(res, name):
    d = os.path.join(OUT, 'runs', name); os.makedirs(d, exist_ok=True)
    pickle.dump(res, open(d + '/full.pkl', 'wb'))
    np.savez(d + '/dev.npz', **{f: np.column_stack([r['y'], r['x'], r['L']]) for f, r in res.items()}, **{f + '_thr': np.array(0.0) for f in res})
def load(name, r2=False):
    return pickle.load(open(os.path.join(ROOT, 'work', 'r2' if r2 else 'r3', 'runs', name, 'full.pkl'), 'rb'))
# ------------------------------------------------------------------ evaluation
def errors(res, key='L', thr=0.0):
    """per-frame array (217, 3): AP missed, AT missed, answers on no box"""
    T = targets(); E = np.zeros((len(FIDS), 3), int)
    for i, f in enumerate(FIDS):
        if f not in res: continue
        r = res[f]; c = evalmines.count(np.column_stack([r['y'], r['x'], r[key]]), thr, *T[f]); E[i] = [c['ap_miss'], c['at_miss'], c['fa']]
    return E
def triple(E): return '%d / %d / %d' % tuple(E.sum(0))
def by_session(E): return '  '.join('%s %d/%d/%d' % ((SE[s],) + tuple(E[SIDX == s].sum(0))) for s in range(3))
def matched(res, fa=138, key='L'):
    """per-frame errors at the threshold where the total of answers on no box is `fa` (largest threshold reaching it)"""
    allv = np.sort(np.concatenate([res[f][key] for f in res]))[::-1]; lo, hi = 0, min(len(allv) - 1, 20000)
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if errors(res, key, allv[mid])[:, 2].sum() > fa: hi = mid
        else: lo = mid
    return errors(res, key, allv[lo]), float(allv[lo])
_BL = None; _CURVES = {}
def _blocks():
    global _BL
    if _BL is None:
        _BL = []
        for s in range(3):
            idx = np.nonzero(SIDX == s)[0]; _BL.append([idx[j:j + 10] for j in range(0, len(idx), 10)])
    return _BL
def boot(EA, EB, B=2000, seed=20261128):
    """paired block bootstrap (blocks of ten consecutive frames within a session; after reviews/m2_boot.py of referee M)
    of the difference B - A of the equal-cost count and of each of the three counts.
    returns dict(D (4,), sd (4,), by_session (3,), sd_session (3,)); order: sum, AP, AT, no box"""
    rng = np.random.default_rng(seed); dv = (EB - EA).astype(float); dv = np.column_stack([dv.sum(1), dv]); out = np.zeros((B, 4)); ses = np.zeros((B, 3))
    for s, bl in enumerate(_blocks()):
        bs = np.array([dv[b].sum(0) for b in bl]); dr = rng.integers(0, len(bl), size=(B, len(bl))); x = bs[dr].sum(1); out += x; ses[:, s] = x[:, 0]
    return dict(D=dv.sum(0), sd=out.std(0), by_session=np.array([dv[SIDX == s, 0].sum() for s in range(3)]), sd_session=ses.std(0))
def boot_matched(resA, resB, fa=138, B=1000, seed=20261128, key='L'):
    """difference of misses (B - A) with both runs thresholded to `fa` answers on no box inside every bootstrap draw
    (after reviews/m2r_matched.py of referee M). returns D, sd, share of draws below 0"""
    T = targets(); rng = np.random.default_rng(seed)
    def curves(res):   # per frame: sorted candidate thresholds are too many; use a common grid of thresholds
        if (id(res), key) in _CURVES: return _CURVES[(id(res), key)]
        grid = np.concatenate([np.linspace(8, 3, 6), np.linspace(2.5, -2.5, 26)]); M = np.zeros((len(FIDS), len(grid), 2))
        for j, t in enumerate(grid):
            E = errors(res, key, t); M[:, j, 0] = E[:, 0] + E[:, 1]; M[:, j, 1] = E[:, 2]
        _CURVES[(id(res), key)] = (grid, M); return grid, M
    g, MA = curves(resA); _, MB = curves(resB); bl = _blocks(); nb = [len(b) for b in bl]
    def at(Msum):    # misses at fa answers on no box, linear interpolation along the grid
        fa_ = Msum[:, 1]; mi = Msum[:, 0]; return float(np.interp(fa, fa_, mi))
    d0 = at(MB.sum(0)) - at(MA.sum(0)); D = np.zeros(B)
    for b in range(B):
        idx = np.concatenate([np.concatenate([bl[s][k] for k in rng.integers(0, nb[s], nb[s])]) for s in range(3)])
        D[b] = at(MB[idx].sum(0)) - at(MA[idx].sum(0))
    return dict(D=d0, sd=float(D.std()), below=float((D < 0).mean()))
def compare(resA, resB, nameA='A', nameB='B', fa=138, key='L'):
    EA = errors(resA, key); EB = errors(resB, key); b = boot(EA, EB); m = boot_matched(resA, resB, fa, key=key)
    s = ['%s: %s (%d) [%s]' % (nameA, triple(EA), EA.sum(), by_session(EA)), '%s: %s (%d) [%s]' % (nameB, triple(EB), EB.sum(), by_session(EB)),
         'difference %s - %s at the threshold: sum %+d +- %.1f ; AP %+d +- %.1f, AT %+d +- %.1f, no box %+d +- %.1f ; by session %s' % (
             nameB, nameA, b['D'][0], b['sd'][0], b['D'][1], b['sd'][1], b['D'][2], b['sd'][2], b['D'][3], b['sd'][3],
             ' / '.join('%+d +- %.1f' % (b['by_session'][i], b['sd_session'][i]) for i in range(3))),
         'difference of misses at %d answers on no box: %+.1f +- %.1f (share of draws below 0: %.2f)' % (fa, m['D'], m['sd'], m['below'])]
    return '\n'.join(s)
def parse_kv(args):
    over = {}
    for a in args:
        k, v = a.split('=', 1); over[k] = json.loads(v)
    return over
if __name__ == '__main__':
    cmd = sys.argv[1]; args = sys.argv[2:]; pos = [a for a in args if '=' not in a]; over = parse_kv([a for a in args if '=' in a])
    if cmd == 'build':
        fn = None; spec = over.pop('stats', None); meta = over.pop('meta', False); mpath = over.pop('model', None)
        if spec: p, f = spec.split(':'); fn = getattr(load_module(os.path.join(ROOT, p), 'r3stats_' + os.path.basename(p)[:-3]), f)
        C = build(pos[0], over, int(pos[1]) if len(pos) > 1 else 4, mpath, fn, meta); print('built', pos[0], 'statistics', C['names'], 'median candidates', int(np.median([len(t) for t in C['T'].values()])))
    elif cmd == 'run':
        mpath = over.pop('model', None); res = run(pos[0], over, int(pos[2]) if len(pos) > 2 else 6, mpath); save(res, pos[1]); E = errors(res); Es = errors(res, 'L_sensor')
        txt = 'sensors only: %s (%d) [%s]\nfinal: %s (%d) [%s]\n' % (triple(Es), Es.sum(), by_session(Es), triple(E), E.sum(), by_session(E)); print(txt)
        open(os.path.join(OUT, 'runs', pos[1], 'report.txt'), 'w').write(txt + json.dumps(over) + '\n')
    elif cmd == 'cmp':
        A = load(pos[0][3:], True) if pos[0].startswith('r2:') else load(pos[0]); B = load(pos[1][3:], True) if pos[1].startswith('r2:') else load(pos[1])
        txt = compare(A, B, pos[0], pos[1]); print(txt); open(os.path.join(OUT, 'tables', 'cmp_%s__%s.txt' % (pos[0].replace(':', '_'), pos[1].replace(':', '_'))), 'w').write(txt + '\n')
# ------------------------------------------------------------------ caches of transformed frame sets (harness)
def _set_job(job):
    setname, f = job; M = model(_G['path']); TS = _G['TS']
    rgb, lw, boxes, classes, info = TS.make(setname, f)
    if rgb is None: return f, None
    T, names = M.candidates(rgb, lw, _G['P'], info.get('meta'))
    return f, dict(T=T, names=names, boxes=np.asarray(boxes, float).reshape(-1, 4), classes=np.array([str(c) for c in classes]), info={k: v for k, v in info.items() if k in ('implants', 'kept', 'k')})
def build_set(cache, setname, over=None, nproc=3, path=None, every=1, module=None, fids=None):
    """candidate tables of a transformed frame set (work/r2/tests/testsets.py or another module with make(set, fid))"""
    TS = load_module(module or os.path.join(ROOT, 'work', 'r2', 'tests', 'testsets.py'), 'r3_testsets_%d' % len(_M))
    _G.update(path=path, P=params(over, path), TS=TS)
    with mp.get_context('fork').Pool(nproc) as p: R = [r for r in p.map(_set_job, [(setname, f) for f in (fids or FIDS[::every])], chunksize=2) if r[1] is not None]
    C = dict(T={f: d['T'] for f, d in R}, names=R[0][1]['names'], boxes={f: (d['boxes'], d['classes']) for f, d in R}, info={f: d['info'] for f, d in R}, set=setname)
    pickle.dump(C, open(os.path.join(OUT, 'cache', cache + '.pkl'), 'wb')); return C
def errors_set(res, C, key='L', thr=0.0):
    """per-frame (frames of the set, in order) AP missed, AT missed, answers on no box against the set's own boxes"""
    fids = sorted(res); E = np.zeros((len(fids), 3), int)
    for i, f in enumerate(fids):
        r = res[f]; B, cl = C['boxes'][f]; c = evalmines.count(np.column_stack([r['y'], r['x'], r[key]]), thr, B, cl); E[i] = [c['ap_miss'], c['at_miss'], c['fa']]
    return fids, E
