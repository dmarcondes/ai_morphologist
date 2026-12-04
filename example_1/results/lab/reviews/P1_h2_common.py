"""P1_h2 shared helpers: geometry (from P1_h2_geo.py), targets, operator outputs, coordinates relative to the nipple."""
import json
from functools import lru_cache
import numpy as np
from scipy import ndimage as ndi

D = 'data'; O = 'organiser_runs/round_1/outputs'; G = '/tmp/rp/h2/geo'
VIEWS = ['CC_recent', 'MLO_recent']


@lru_cache(maxsize=4)
def geo(w, im):
    g = dict(np.load(f'{G}/{w}_{im}.npz'))
    g['side'] = int(g['side']); g['px'] = float(g['px'])
    r0, r1, c0, c1 = g['field']; g['x_chest'] = float(c0) if g['side'] == 1 else float(c1-1)
    return g


@lru_cache(maxsize=8)
def target(w, im):
    t = dict(np.load(f'{D}/{w}/{im}_target.npz')); lab, n = ndi.label(t['region_mask'])
    return t, lab, n


@lru_cache(maxsize=8)
def operator(w, im):
    return dict(np.load(f'{O}/{w}/{im}.npz'))


def coords(g, y, x):
    """pixel (y, x) -> dict(e, d, c, u, v) in mm. u: signed column distance to the nipple, + towards the chest wall;
    v: row relative to the nipple; d = |u|; c = column distance to the chest-side border of the image field."""
    y = np.asarray(y, float); x = np.asarray(x, float); px = g['px']; ny, nx = g['nip_px']
    u = (nx-x)*px if g['side'] == 1 else (x-nx)*px
    v = (y-ny)*px
    return dict(e=np.hypot(u, v), d=np.abs(u), c=np.abs(x-g['x_chest'])*px, u=u, v=v)


def dskin(g, y, x):
    """distance (mm) to the breast edge at pixel (y, x) (0 outside the breast crop)."""
    y = np.round(np.asarray(y, float)-g['dsk_off'][0]).astype(int); x = np.round(np.asarray(x, float)-g['dsk_off'][1]).astype(int)
    H, W = g['dsk'].shape; ok = (y >= 0) & (y < H) & (x >= 0) & (x < W)
    out = np.zeros(y.shape, float); out[ok] = g['dsk'][y[ok], x[ok]].astype(float)
    return out


def paint_in(t, lab, k, px, dmin=0.2):
    """paint strokes (y, x, area) of region k with equivalent diameter >= dmin mm."""
    mc = np.asarray(t['mc'], float).reshape(-1, 3)
    if not len(mc): return mc
    yy = np.clip(np.round(mc[:, 0]).astype(int), 0, lab.shape[0]-1); xx = np.clip(np.round(mc[:, 1]).astype(int), 0, lab.shape[1]-1)
    keep = (lab[yy, xx] == k) & (2*np.sqrt(mc[:, 2]/np.pi)*px >= dmin)
    return mc[keep]


def op_in(o, lab, k, all_scores=False):
    """operator mc (y, x, score) inside region k, with score >= mc_threshold unless all_scores."""
    mc = np.asarray(o['mc'], float).reshape(-1, 3)
    if not len(mc): return mc
    yy = np.clip(np.round(mc[:, 0]).astype(int), 0, lab.shape[0]-1); xx = np.clip(np.round(mc[:, 1]).astype(int), 0, lab.shape[1]-1)
    keep = lab[yy, xx] == k
    if not all_scores: keep &= mc[:, 2] >= float(o['mc_threshold'])
    return mc[keep]


def region_positions(w, im):
    """per target region k: (region centroid (y, x), paint centroid (y, x), number of paint strokes used)."""
    g = geo(w, im); t, lab, n = target(w, im); out = []
    for k in range(1, n+1):
        ys, xs = np.nonzero(lab == k); rc = (ys.mean(), xs.mean())
        p = paint_in(t, lab, k, g['px'])
        pc = (np.average(p[:, 0], weights=p[:, 2]), np.average(p[:, 1], weights=p[:, 2])) if len(p) else rc
        out.append((rc, pc, len(p)))
    return out
