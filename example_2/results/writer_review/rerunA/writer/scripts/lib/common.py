"""Shared helpers for the writer's scripts: loading frames, the error count of PROBLEM.md, loading an operator's model by path."""
import numpy as np, json, os, importlib.util, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
DATA = os.path.join(ROOT, 'data')
FRAMES = sorted(os.listdir(DATA))

def load(f):
    d = os.path.join(DATA, f); t = np.load(os.path.join(d, 'frame_target.npz'), allow_pickle=True)
    return dict(id=f, rgb=np.load(os.path.join(d, 'rgb.npy')), lwir=np.load(os.path.join(d, 'lwir.npy')),
                meta=json.load(open(os.path.join(d, 'frame.json'))), boxes=t['boxes'].reshape(-1, 4).astype(float),
                classes=np.array([str(c) for c in t['classes']]))

def targets(f):
    t = np.load(os.path.join(DATA, f, 'frame_target.npz'), allow_pickle=True)
    return t['boxes'].reshape(-1, 4).astype(float), np.array([str(c) for c in t['classes']])

def box_dist(boxes, y, x):
    """distance (px) from the point (y, x) to each box [y0, x0, y1, x1] (0 inside)"""
    dy = np.maximum(np.maximum(boxes[:, 0] - y, y - boxes[:, 2]), 0); dx = np.maximum(np.maximum(boxes[:, 1] - x, x - boxes[:, 3]), 0)
    return np.hypot(dy, dx)

def match(boxes, pts, tol=2.0):
    """PROBLEM.md: a target is found if an answer point lies inside its box or within tol px; one point per target, one
    target per point; the point with the highest score is served first. Maximum matching is computed greedily in score
    order with augmentation (a point takes a free target; if none is free it may displace nothing).
    Returns found (bool per box), used (bool per point), tgt (index of the box each point found, -1 if none)."""
    nb = len(boxes); npt = len(pts); found = np.zeros(nb, bool); used = np.zeros(npt, bool); tgt = -np.ones(npt, int)
    if nb == 0 or npt == 0: return found, used, tgt
    o = np.argsort(-pts[:, 2], kind='stable')
    for i in o:
        d = box_dist(boxes, pts[i, 0], pts[i, 1]); ok = np.nonzero((d <= tol) & ~found)[0]
        if len(ok):
            j = ok[np.argmin(d[ok] + 1e-6 * np.hypot((boxes[ok, 0] + boxes[ok, 2]) / 2 - pts[i, 0], (boxes[ok, 1] + boxes[ok, 3]) / 2 - pts[i, 1]))]
            found[j] = True; used[i] = True; tgt[i] = j
    return found, used, tgt

def errors(boxes, classes, mines, thr):
    """the three kinds of error of one frame: AP not found, AT not found, answer points that found no mine"""
    pts = mines[mines[:, 2] >= thr] if len(mines) else np.zeros((0, 3))
    found, used, _ = match(boxes, pts); ap = np.array([c.startswith('ap') for c in classes], bool) if len(classes) else np.zeros(0, bool)
    return int((~found & ap).sum()), int((~found & ~ap).sum()), int((~used).sum())

_MODELS = {}
def load_model(opdir, name='model'):
    """the operator's model module, loaded by path once per process"""
    path = os.path.abspath(os.path.join(opdir, name + '.py'))
    if path not in _MODELS:
        mod = 'op_' + str(abs(hash(path))); spec = importlib.util.spec_from_file_location(mod, path); m = importlib.util.module_from_spec(spec)
        sys.modules[mod] = m; spec.loader.exec_module(m); _MODELS[path] = m
    return _MODELS[path]
