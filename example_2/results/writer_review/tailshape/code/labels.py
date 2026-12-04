"""Labels of points (candidates, objects) against the targets and the session layouts (analysis instrument).
codes: 2 in a box (+-2 px); 1 on a site of the layout that has no box in this frame (within 0.5 AT size);
       0 on no mine; -1 unknown (frame not registered and not in a box).
`which`: 'r2' (layout of round 2) or 'r3' (repaired layout, work/r3/layout)."""
import os, sys, numpy as np
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
import importlib.util
_LT = {}
def layout(which='r3'):
    if which not in _LT:
        p = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'layout_tools_%s.py' % which)   # REPRO: local copy, reads lab pickle
        sp = importlib.util.spec_from_file_location('layout_tools_' + which, p); m = importlib.util.module_from_spec(sp); sys.modules[sp.name] = m; sp.loader.exec_module(m); _LT[which] = m
    return _LT[which]
def box_index(y, x, B, tol=2.0):
    """index of the first box containing each point (-1: none)"""
    out = -np.ones(len(y), int)
    for i, b in enumerate(B):
        m = (y >= b[0] - tol) & (y <= b[2] + tol) & (x >= b[1] - tol) & (x <= b[3] + tol) & (out < 0); out[m] = i
    return out
def point_labels(fid, y, x, B, which='r3'):
    """returns labels (codes above), box index, site id (-1 none)"""
    lt = layout(which); bi = box_index(y, x, B); lab = np.where(bi >= 0, 2, 0); site = -np.ones(len(y), int); out = bi < 0
    if not lt.registered(fid): lab[out] = -1; return lab, bi, site
    if out.any():
        cl = lt.classify_points(fid, np.column_stack([y[out], x[out]])); idx = np.nonzero(out)[0]
        on = cl['site'] >= 0; site[idx[on]] = cl['site'][on]; lab[idx[on & ~cl['boxed']]] = 1
        lab[idx[on & cl['boxed']]] = 3          # near a site that is boxed in this frame, outside the box: 3
    bs = lt.box_sites(fid); inb = bi >= 0; site[inb] = np.asarray(bs)[bi[inb]]
    return lab, bi, site
