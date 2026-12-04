"""Reviewer M round 3, spacing law: an instrumented copy of model.spacing / model.infer (calls the model's functions)."""
import os, sys
for k in ['OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS']: os.environ[k] = '1'
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import m3_lib
M = m3_lib.M
OUTD = '/tmp/revM3/spacing'; os.makedirs(OUTD, exist_ok=True)

def spacing_x(y, x, L, r, shape, lp):
    """same as M.spacing; returns Ln and a dict of details"""
    D = dict(n_anch=int((L >= 0).sum()), mg=None, P1=None, d0=None)
    A0 = np.nonzero(L >= 0)[0]
    if len(A0) < lp['min_anchors']: return L.copy(), D
    pts = np.column_stack([y[A0], x[A0]]); mg = M._main_group(pts, lp)
    if mg is None: return L.copy(), D
    A = A0[mg]; nn = M._nn(pts[mg]); d0 = float(np.median(nn)); cv = float(nn.std() / max(nn.mean(), 1e-9))
    h = 2.0 * float(np.median(r[A]))
    P1 = M.pattern_probability(int(mg.sum()), cv, h, shape, lp['pattern'])
    sensor = L >= 0; Ln = L.copy(); passes = 0; stopped = False; A_init = A.copy()
    for it in range(lp['max_iter']):
        passes = it + 1; A_used = A
        ev = M._spacing_evidence(y, x, A, d0, shape, lp, sensor); Ln = L + np.log(P1 * np.exp(np.clip(ev, -50, 50)) + 1 - P1); A2 = np.nonzero(Ln >= 0)[0]
        if len(A2) >= 2:
            lab = M._groups(np.column_stack([y[A2], x[A2]]), lp['link'] * d0); A2 = A2[lab == int(np.argmax(np.bincount(lab)))]
        if len(A2) < 2 or set(A2) == set(A): stopped = True; break
        A = A2
    D.update(mg=int(mg.sum()), cv=cv, P1=P1, d0=d0, h=h, A_init=A_init, A_used=A_used, A_final=A, passes=passes, stopped=stopped, sensor=sensor)
    return Ln, D

def infer_x(T, names, shape, P):
    T = M.order_table(T, names, P); U, _ = M.evidences(T, names, P); Lc, par = M.mixture(U, T[:, 4].astype(int), P)
    ob, decider, owner = M.objects(T[:, :3], Lc, P['link'], T[:, 3]); Lo, opar = M.object_posterior(ob[:, 2], P)
    y = T[decider, 0]; x = T[decider, 1]; r = T[decider, 2]
    Ln, D = spacing_x(y, x, Lo, r, shape, P['spacing'])
    D.update(y=y, x=x, r=r, L=Lo, Ln=Ln)
    return D

def run(P=None, frames=None):
    P = P or M.PARAMS; C = m3_lib.cache(); return {f: infer_x(C[f].copy(), ['V', 'Th'], (512, 640), P) for f in (frames or m3_lib.FIDS)}

_LB = None
def labels(f, y, x):
    global _LB
    if _LB is None: sys.path.insert(0, m3_lib.ROOT + '/work/r3'); import labels as lb; _LB = lb
    B, _ = m3_lib.targets(f); return _LB.point_labels(f, y, x, B, 'r3')[0]

def preds_of(R):
    out = {}
    for f, D in R.items():
        o = np.argsort(-D['Ln']); out[f] = np.column_stack([D['y'][o], D['x'][o], D['Ln'][o]])
    return out
