"""Reviewer M, round 2: the final operator's steps 3-8 re-run from the lab's cached candidate tables
(work/r2/cache/o3.pkl), so that a variant of the mixture / spacing law costs seconds.
run_all(hook) -> triple counted as PROBLEM.md counts (work/lib/evalmines.py)."""
import os, sys, pickle, importlib.util, numpy as np
ROOT = '/lab'
for k in ['OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS']: os.environ[k] = '1'
def load(path, name):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sys.modules[name] = m; sp.loader.exec_module(m); return m
M = load(ROOT + '/operators/final/model.py', 'm2_final_model')
ev = load(ROOT + '/work/lib/evalmines.py', 'm2_evalmines')
_C = None
def cache():
    global _C
    if _C is None: _C = pickle.load(open(ROOT + '/work/r2/cache/o3.pkl', 'rb'))['objs']
    return _C
def session(f): n = int(f[1:]); return 'morning' if n <= 75 else ('noon' if n <= 158 else 'afternoon')
def targets(f):
    z = np.load(ROOT + '/data/%s/frame_target.npz' % f, allow_pickle=True); return z['boxes'], [str(c) for c in z['classes']]
def detect_from_T(T, P=None, model=None, shape=(512, 640), full=False):
    m = model or M; P = P or m.PARAMS; names = ['V', 'Th']; K = 2
    T = T[np.lexsort((-T[:, 2], -m._own_strength(T, K, P)))]
    U = m.evidences(T, K, m.GROUPS, names, P); band = T[:, 4].astype(int)
    Lc, par = m.mixture(U, band, P)
    ob, founder = m.objects(T[:, :3], Lc, P['link'], T[:, 3])
    L, d0 = m.spacing(ob[:, 0], ob[:, 1], ob[:, 2], shape, P['layout'])
    out = np.column_stack([ob[:, 0], ob[:, 1], L])
    if full: return out, dict(T=T, U=U, Lc=Lc, par=par, ob=ob, founder=founder, L_sensor=ob[:, 2], d0=d0)
    return out
def score(preds, thr=0.0):
    tot = np.zeros(3, int); by = {s: np.zeros(3, int) for s in ['morning', 'noon', 'afternoon']}
    for f, p in preds.items():
        B, cl = targets(f); c = ev.count(p, thr, B, cl); v = np.array([c['ap_miss'], c['at_miss'], c['fa']]); tot += v; by[session(f)] += v
    return tot, by
def fmt(tot, by): return '%d / %d / %d (%d)   ' % (*tot, tot.sum()) + '  '.join('%s %d/%d/%d' % (s[:4], *by[s]) for s in by)
def run_all(P=None, model=None, frames=None, full=False):
    C = cache(); preds = {}; infos = {}
    for f in (frames or sorted(C)):
        r = detect_from_T(C[f]['pk'].copy(), P, model, full=full)
        if full: preds[f], infos[f] = r
        else: preds[f] = r
    return (preds, infos) if full else preds
if __name__ == '__main__':
    preds, infos = run_all(full=True); print('from cache:', fmt(*score(preds)))
    pickle.dump((preds, infos), open('/tmp/revM2/base_full.pkl', 'wb'))
    # against the organiser's outputs
    d = 0; n = 0
    for f in preds:
        o = np.load(ROOT + '/organiser_runs/round_2/outputs/%s.npz' % f)['mines']; a = preds[f][preds[f][:, 2] >= 0]; b = o[o[:, 2] >= 0]; n += len(b)
        if len(a) != len(b): d += 1; continue
        a = a[np.lexsort((a[:, 1], a[:, 0]))]; b = b[np.lexsort((b[:, 1], b[:, 0]))]
        if np.abs(a - b).max() > 1e-3: d += 1
    print('frames whose answers differ from the organiser run:', d, 'of', len(preds), '; organiser answers', n)
