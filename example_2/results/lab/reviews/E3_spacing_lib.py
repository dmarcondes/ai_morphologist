"""Reviewer E3 (spacing) -- shared helpers. Loaded by path (importlib) from the E3_spacing_*.py scripts.
Never puts operators/final on sys.path; the delivered model.py is loaded by path. Writes nothing itself."""
import os
for _k in ['OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS']: os.environ[_k] = '1'
import sys, pickle, importlib.util
import numpy as np

ROOT = '/lab'
SCR = '/tmp/revE3/spacing'
os.makedirs(SCR, exist_ok=True)
FIDS = ['f%04d' % i for i in range(1, 218)]
SE = ['morning', 'noon', 'afternoon']
def session(f): n = int(f[1:]); return 'morning' if n <= 75 else ('noon' if n <= 158 else 'afternoon')

def load_by_path(path, name):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp)
    sys.modules[name] = m; sp.loader.exec_module(m); return m

_M = None
def model():
    global _M
    if _M is None: _M = load_by_path(os.path.join(ROOT, 'operators', 'final', 'model.py'), 'e3_final_model')
    return _M

def cache(name):
    return pickle.load(open(os.path.join(ROOT, 'work', 'r3', 'cache', name + '.pkl'), 'rb'))

_TG = {}
def targets(f):
    if f not in _TG:
        t = np.load(os.path.join(ROOT, 'data', f, 'frame_target.npz'), allow_pickle=True)
        _TG[f] = (t['boxes'].astype(float).reshape(-1, 4), np.array([str(c) for c in t['classes']]))
    return _TG[f]

# ---------------------------------------------------------------- evaluator written from PROBLEM.md
def count(mines, thr, boxes, classes, tol=2.0):
    """PROBLEM.md: answer = rows with score >= thr. A target is found if an answer point lies inside its box or
    within 2 px of it (Euclidean distance from the point to the box rectangle [y0,y1]x[x0,x1], inclusive pixel
    indices). One-to-one; answer points are served in decreasing score (the highest-scoring point that can find a
    target gets it); a point that could find several free targets takes the nearest (distance to the box, then to
    its centre). Returns (AP missed, AT missed, answer points that found no mine)."""
    mines = np.asarray(mines, float).reshape(-1, 3); boxes = np.asarray(boxes, float).reshape(-1, 4)
    m = mines[mines[:, 2] >= thr]; taken = np.zeros(len(boxes), bool); fa = 0
    for i in np.argsort(-m[:, 2], kind='stable'):
        y, x = m[i, :2]
        if len(boxes):
            dy = np.maximum(np.maximum(boxes[:, 0] - y, y - boxes[:, 2]), 0); dx = np.maximum(np.maximum(boxes[:, 1] - x, x - boxes[:, 3]), 0)
            d = np.hypot(dy, dx); ok = (d <= tol) & ~taken
            if ok.any():
                c = np.nonzero(ok)[0]; cc = np.hypot((boxes[c, 0] + boxes[c, 2]) / 2 - y, (boxes[c, 1] + boxes[c, 3]) / 2 - x)
                j = c[np.lexsort((cc, d[c]))[0]]; taken[j] = True; continue
        fa += 1
    ap = np.array([c.startswith('ap') for c in classes], bool)
    return int((~taken & ap).sum()), int((~taken & ~ap).sum()), int(fa)

def errors(outs, thr=0.0, boxes=None):
    """outs: {fid: (n,3) array}; boxes: optional {fid: (boxes, classes)} (composites); returns {fid: (ap, at, fa)}"""
    return {f: count(o, thr, *(boxes[f] if boxes is not None else targets(f))) for f, o in outs.items()}

def triple(E, fids=None):
    fids = fids or list(E); a = np.array([E[f] for f in fids]).reshape(-1, 3); return a.sum(0)

def by_session(E):
    return {s: triple(E, [f for f in E if session(f) == s]) for s in SE}

# ---------------------------------------------------------------- the spacing-law preamble, replicated from model.spacing
def group_stats(y, x, L, r, shape, lp):
    """number of anchors (L >= 0), main group (bool), n, cv, d0, hard core h = 2 median r of the group, P1"""
    M = model(); A0 = np.nonzero(L >= 0)[0]; out = dict(n_anchors=len(A0), main=False, n=0, cv=np.nan, d0=np.nan, h=np.nan, P1=np.nan)
    if len(A0) < lp['min_anchors']: return out
    pts = np.column_stack([y[A0], x[A0]]); mg = M._main_group(pts, lp)
    if mg is None: return out
    A = A0[mg]; nn = M._nn(pts[mg]); h = 2.0 * float(np.median(r[A]))
    out.update(main=True, n=int(mg.sum()), cv=float(nn.std() / max(nn.mean(), 1e-9)), d0=float(np.median(nn)), h=h,
               P1=M.pattern_probability(int(mg.sum()), float(nn.std() / max(nn.mean(), 1e-9)), h, shape, lp['pattern']), A=A)
    return out

def infer_frame(T, names, P=None, shape=(512, 640)):
    M = model(); P = P or M.PARAMS
    out, info = M.infer(T, names, shape, P, return_all=True)
    return out, info

def sensor_stage(T, names, P=None, shape=(512, 640)):
    """steps 3-5 of model.infer (everything before the spacing law): y, x, L_sensor, r of the objects (unsorted)"""
    M = model(); P = P or M.PARAMS
    T = M.order_table(T, names, P); band = T[:, 4].astype(int)
    U, _ = M.evidences(T, names, P); Lc, par = M.mixture(U, band, P)
    ob, dec, owner = M.objects(T[:, :3], Lc, P['link'], T[:, 3]); Lo, opar = M.object_posterior(ob[:, 2], P)
    return T[dec, 0], T[dec, 1], Lo, T[dec, 2], dict(par=par, obj=opar, ob=ob, dec=dec, T=T, Lc=Lc, U=U, owner=owner)

def pool(n=3):
    import multiprocessing as mp
    return mp.get_context('fork').Pool(n)
