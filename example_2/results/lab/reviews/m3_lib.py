"""Reviewer M, round 3: the delivered operator (operators/final/model.py) split at its candidate table.
  python3 reviews/m3_lib.py build   -> /tmp/revM3/cand.pkl  {fid: T}  (statistics + registration + peaks; 6 processes)
  python3 reviews/m3_lib.py check   -> infer() from the cache against the organiser's outputs of round 3
run_all(P) re-runs steps 3-6 (list laws, candidate mixture, objects, object mixture, spacing law) in seconds;
score() counts as PROBLEM.md counts (work/lib/evalmines.py)."""
import os, sys, pickle, importlib.util
for k in ['OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS']: os.environ[k] = '1'
import numpy as np
ROOT = '/lab'; OUT = '/tmp/revM3'; os.makedirs(OUT, exist_ok=True)
def load(path, name):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sys.modules[name] = m; sp.loader.exec_module(m); return m
M = load(ROOT + '/operators/final/model.py', 'm3_final_model')
ev = load(ROOT + '/work/lib/evalmines.py', 'm3_evalmines')
FIDS = ['f%04d' % i for i in range(1, 218)]; SE = ['morning', 'noon', 'afternoon']
def session(f): n = int(f[1:]); return 'morning' if n <= 75 else ('noon' if n <= 158 else 'afternoon')
def targets(f):
    z = np.load(ROOT + '/data/%s/frame_target.npz' % f, allow_pickle=True); return z['boxes'].astype(float), [str(c) for c in z['classes']]
def _job(f):
    d = ROOT + '/data/' + f; T, names = M.candidates(np.load(d + '/rgb.npy'), np.load(d + '/lwir.npy')); return f, T
_C = None
def cache():
    global _C
    if _C is None: _C = pickle.load(open(OUT + '/cand.pkl', 'rb'))
    return _C
def params(**over):
    P = dict(M.PARAMS)
    for k, v in over.items():
        if isinstance(v, dict) and isinstance(P.get(k), dict): d = dict(P[k]); d.update(v); P[k] = d
        else: P[k] = v
    return P
def run_all(P=None, frames=None, full=False, model=None):
    m = model or M; C = cache(); preds = {}; infos = {}
    for f in (frames or FIDS):
        r = m.infer(C[f].copy(), ['V', 'Th'], (512, 640), P or m.PARAMS, full)
        if full: preds[f], infos[f] = r
        else: preds[f] = r
    return (preds, infos) if full else preds
def score(preds, thr=0.0):
    tot = np.zeros(3, int); by = {s: np.zeros(3, int) for s in SE}
    for f, p in preds.items():
        B, cl = targets(f); c = ev.count(p, thr, B, cl); v = np.array([c['ap_miss'], c['at_miss'], c['fa']]); tot += v; by[session(f)] += v
    return tot, by
def per_frame(preds, thr=0.0):
    out = {}
    for f, p in preds.items():
        B, cl = targets(f); c = ev.count(p, thr, B, cl); out[f] = np.array([c['ap_miss'], c['at_miss'], c['fa']])
    return out
def fmt(tot, by): return '%d / %d / %d (%d)   ' % (*tot, tot.sum()) + '  '.join('%s %d/%d/%d' % (s[:4], *by[s]) for s in by)
def boot(pa, pb, thr=0.0, draws=2000, seed=0):
    """paired block bootstrap of the equal-cost count of pb - pa; blocks of ten consecutive frames within a session"""
    A = per_frame(pa, thr); B = per_frame(pb, thr); d = np.array([(B[f] - A[f]).sum() for f in FIDS]); blocks = []
    for s in SE:
        idx = [i for i, f in enumerate(FIDS) if session(f) == s]; blocks += [idx[i:i + 10] for i in range(0, len(idx), 10)]
    bs = np.array([d[b].sum() for b in blocks]); rng = np.random.default_rng(seed)
    return int(d.sum()), float(np.std([bs[rng.integers(0, len(bs), len(bs))].sum() for _ in range(draws)]))
if __name__ == '__main__':
    if sys.argv[1] == 'build':
        import multiprocessing as mp
        with mp.get_context('fork').Pool(6) as p: R = dict(p.map(_job, FIDS, chunksize=2))
        pickle.dump(R, open(OUT + '/cand.pkl', 'wb')); print('built', len(R))
    if sys.argv[1] == 'check':
        preds = run_all(); print('from cache:', fmt(*score(preds))); d = 0; n = 0; mx = 0.0
        for f in preds:
            o = np.load(ROOT + '/organiser_runs/round_3/outputs/%s.npz' % f)['mines']; a = preds[f][preds[f][:, 2] >= 0]; b = o[o[:, 2] >= 0]; n += len(b)
            if len(a) != len(b): d += 1; continue
            a = a[np.lexsort((a[:, 1], a[:, 0]))]; b = b[np.lexsort((b[:, 1], b[:, 0]))]
            if len(a): mx = max(mx, float(np.abs(a - b).max()))
            if len(a) and np.abs(a - b).max() > 1e-3: d += 1
        print('frames whose answers differ from the organiser run:', d, 'of', len(preds), '; organiser answers', n, '; max abs diff', mx)
