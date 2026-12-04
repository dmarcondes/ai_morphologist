"""Shared helpers for the stationarity measurements (Reviewer M, A1-A4).
Grain tables from /tmp/reviewM/cache, operator code from /tmp/reviewM/op (exact copy of the lab operator)."""
import os, sys, pickle, json
import numpy as np
from scipy import ndimage as ndi
from scipy.spatial import cKDTree

OP = '/tmp/reviewM/op'
sys.path.insert(0, OP)
import detect, particles  # noqa: E402
from detect import C  # noqa: E402

LAB = '/lab'
CACHE = '/tmp/reviewM/cache'
OUT = '/tmp/reviewM/null'
IM = ['CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior']
W = [f'w{i:02d}' for i in range(1, 39)]
CLEAN = ['w04', 'w06', 'w13', 'w29']
TL = ('T8', 'T15', 'T30')
T0 = 4.0
LN12 = float(np.log(12.0))
RAD_DENS = 5.0  # mm
os.makedirs(OUT, exist_ok=True)


def load(w, im):
    return pickle.load(open(f'{CACHE}/{w}_{im}.pkl', 'rb'))


def paint(w, im):
    """strokes of mc_mask (8-connected): equivalent diameter (mm), inside region_mask (any pixel), recent flag, and
    the sparse map 'near' (pixels within 4 px of a stroke -> stroke label), exactly as work/scripts/mcstats.py."""
    f = f'{OUT}/paint_{w}_{im}.npz'
    if os.path.exists(f):
        z = np.load(f); return {k: z[k] for k in z}
    tg = np.load(f'{LAB}/data/{w}/{im}_target.npz'); px = json.load(open(f'{LAB}/data/{w}/{im}.json'))['pixel_size_mm']
    m = tg['mc_mask'] > 0; shape = np.array(m.shape)
    sl, n = ndi.label(m, structure=np.ones((3, 3)))
    if n == 0:
        d = dict(n=np.array(0), size=np.zeros(0), inreg=np.zeros(0, bool), ny=np.zeros(0, np.int32),
                 nx=np.zeros(0, np.int32), nl=np.zeros(0, np.int32), shape=shape)
    else:
        ar = ndi.sum(np.ones(sl.shape), sl, range(1, n+1)); size = 2*np.sqrt(ar/np.pi)*px
        inreg = ndi.maximum(tg['region_mask'] > 0, sl, range(1, n+1)) > 0
        ys, xs = np.nonzero(m); y0, y1 = max(ys.min()-6, 0), min(ys.max()+7, m.shape[0]); x0, x1 = max(xs.min()-6, 0), min(xs.max()+7, m.shape[1])
        sub = sl[y0:y1, x0:x1]
        dd, idx = ndi.distance_transform_edt(sub == 0, return_indices=True)
        near = np.where(dd <= 4, sub[idx[0], idx[1]], 0)
        ny, nx = np.nonzero(near)
        d = dict(n=np.array(n), size=size, inreg=np.asarray(inreg, bool), ny=(ny+y0).astype(np.int32), nx=(nx+x0).astype(np.int32),
                 nl=near[ny, nx].astype(np.int32), shape=shape)
    np.savez(f, **d)
    return d


def near_label(P, y, x):
    """stroke label (0 = none) of the pixel nearest to (y, x) (rounded, clipped, as mcstats.py)."""
    if int(P['n']) == 0 or len(y) == 0: return np.zeros(len(y), np.int64)
    H, Wd = P['shape']
    yi = np.clip(np.round(y).astype(np.int64), 0, H-1); xi = np.clip(np.round(x).astype(np.int64), 0, Wd-1)
    key = P['ny'].astype(np.int64)*Wd+P['nx']; order = np.argsort(key); key = key[order]; lab = P['nl'][order]
    q = yi*Wd+xi; pos = np.searchsorted(key, q); pos = np.minimum(pos, len(key)-1)
    return np.where(key[pos] == q, lab[pos], 0)


def density(o, k, L, sel, px, rng=None):
    """for the grains sel (bool) of octave k: number of grains of octave k with T_L >= 4 among sel within 5 mm (self
    excluded), plus U(0,1) jitter if rng is given (random tie-breaking). Returns an array over all grains (nan outside
    octave k & sel)."""
    ok = (o[:, C['oct']] == k) & sel
    src = ok & (o[:, C[L]] >= T0)
    out = np.full(len(o), np.nan)
    if not src.any() or not ok.any(): return out
    P = o[:, :2]*px
    tr = cKDTree(P[src])
    cnt = tr.query_ball_point(P[ok], RAD_DENS, return_length=True).astype(float)
    cnt -= src[ok]  # self
    if rng is not None: cnt = cnt+rng.random(len(cnt))
    out[ok] = cnt
    return out


def classes(v_all, v_ref, nq=4):
    """quartile class (0..nq-1) of v_all with the quartile edges of v_ref."""
    e = np.quantile(v_ref, np.linspace(0, 1, nq+1)[1:-1])
    return np.searchsorted(e, v_all, side='right')
