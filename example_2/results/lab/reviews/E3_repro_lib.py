"""Reviewer E3 (reproduction): an evaluator written from PROBLEM.md alone, plus loaders.
A target box [y0,x0,y1,x1] (inclusive pixel indices) is found by an answer point (y,x) if the point lies inside
the box or within 2 px (Euclidean) of it. One-to-one. 'When several could find the same target, the one with the
highest score gets it.'
  greedy : answer points served in decreasing score; each takes the free box it can find (if several free boxes:
           the one with the nearest centre; alternative rule 'nearest box edge' in tie='edge').
  maxmatch: maximum-cardinality bipartite matching (scipy); class split given as a range (AP-preferring and
           AT-preferring maximum matchings).
tol_mode: 'euclid' (PROBLEM.md) or 'square' (+-2 in y and in x separately, the lab's reading)."""
import os, json
import numpy as np
from scipy.optimize import linear_sum_assignment

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
FIDS = ['f%04d' % i for i in range(1, 218)]
SESS = ['morning', 'noon', 'afternoon']


def session_by_id(f):
    n = int(f[1:])
    return 'morning' if n <= 75 else ('noon' if n <= 158 else 'afternoon')


_T = {}


def target(f):
    if f not in _T:
        t = np.load(os.path.join(ROOT, 'data', f, 'frame_target.npz'), allow_pickle=True)
        _T[f] = (np.asarray(t['boxes'], float).reshape(-1, 4), np.array([str(c) for c in t['classes']]))
    return _T[f]


def meta(f):
    return json.load(open(os.path.join(ROOT, 'data', f, 'frame.json')))


def organiser(rnd, f):
    z = np.load(os.path.join(ROOT, 'organiser_runs', rnd, 'outputs', f + '.npz'))
    return np.asarray(z['mines'], float).reshape(-1, 3), float(z['threshold'])


def can_find(pts, boxes, tol=2.0, mode='euclid'):
    """(n_pts, n_boxes) bool"""
    if len(pts) == 0 or len(boxes) == 0:
        return np.zeros((len(pts), len(boxes)), bool)
    y = pts[:, 0][:, None]; x = pts[:, 1][:, None]
    y0, x0, y1, x1 = [boxes[:, k][None, :] for k in range(4)]
    dy = np.maximum(np.maximum(y0 - y, y - y1), 0.0)
    dx = np.maximum(np.maximum(x0 - x, x - x1), 0.0)
    if mode == 'euclid':
        return dy * dy + dx * dx <= tol * tol + 1e-9
    return (dy <= tol) & (dx <= tol)


def greedy(pts, boxes, mode='euclid', tie='centre', tol=2.0):
    """returns assign (n_pts,) index of box or -1, taken (n_boxes,)"""
    A = can_find(pts, boxes, tol=tol, mode=mode)
    assign = -np.ones(len(pts), int); taken = np.zeros(len(boxes), bool)
    order = np.argsort(-pts[:, 2], kind='stable') if len(pts) else []
    for i in order:
        c = np.nonzero(A[i] & ~taken)[0]
        if len(c) == 0:
            continue
        y, x = pts[i, :2]
        if tie == 'centre':
            d = ((boxes[c, 0] + boxes[c, 2]) / 2 - y) ** 2 + ((boxes[c, 1] + boxes[c, 3]) / 2 - x) ** 2
        else:
            dy = np.maximum(np.maximum(boxes[c, 0] - y, y - boxes[c, 2]), 0); dx = np.maximum(np.maximum(boxes[c, 1] - x, x - boxes[c, 3]), 0)
            d = dy * dy + dx * dx
        j = c[np.argmin(d)]
        assign[i] = j; taken[j] = True
    return assign, taken


def maxmatch(pts, boxes, isap, mode='euclid', prefer='ap'):
    """maximum-cardinality matching; among maximum matchings prefer finding AP (prefer='ap') or AT boxes"""
    A = can_find(pts, boxes, mode=mode)
    assign = -np.ones(len(pts), int); taken = np.zeros(len(boxes), bool)
    if A.sum() == 0:
        return assign, taken
    eps = 1e-3
    w = np.where(isap, 1 + eps, 1.0) if prefer == 'ap' else np.where(isap, 1.0, 1 + eps)
    C = np.where(A, -w[None, :], 0.0)
    r, c = linear_sum_assignment(C)
    for i, j in zip(r, c):
        if A[i, j]:
            assign[i] = j; taken[j] = True
    return assign, taken


def count(mines, thr, boxes, classes, method='greedy', mode='euclid', tie='centre', prefer='ap', tol=2.0):
    m = mines[mines[:, 2] >= thr] if len(mines) else mines.reshape(0, 3)
    isap = np.array([c.startswith('ap') for c in classes], bool)
    if method == 'greedy':
        a, tk = greedy(m, boxes, mode, tie, tol)
    else:
        a, tk = maxmatch(m, boxes, isap, mode, prefer)
    return dict(ap_miss=int((~tk & isap).sum()), at_miss=int((~tk & ~isap).sum()), fa=int((a < 0).sum()),
                n_ans=len(m), n_ap=int(isap.sum()), n_at=int((~isap).sum()), taken=tk, assign=a, kept=m)


def per_frame(get, thr=None, **kw):
    """get(f) -> (mines, threshold); returns (217,3) errors and per-frame count dicts"""
    E = np.zeros((217, 3), int); D = {}
    for i, f in enumerate(FIDS):
        mines, t = get(f)
        c = count(mines, t if thr is None else thr, *target(f), **kw)
        E[i] = [c['ap_miss'], c['at_miss'], c['fa']]; D[f] = c
    return E, D
