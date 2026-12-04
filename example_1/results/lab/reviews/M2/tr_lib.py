# Reviewer M, round 2. Common helpers of tr_A.py / tr_B.py (reads /tmp/M2/run/<w>.pkl written by tr_run.py).
import sys, json, pickle, math
import numpy as np
from scipy import ndimage as ndi
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import maximum_bipartite_matching
LAB = '/lab'; OP = '/tmp/M2/opf'; RUN = '/tmp/M2/run'
sys.path.insert(0, OP)
import temporal
from detect import C
IM = ['CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior']; WOMEN = [f'w{i:02d}' for i in range(1, 39)]
_cache = {}


def run(w):
    if w not in _cache: _cache[w] = pickle.load(open(f'{RUN}/{w}.pkl', 'rb'))
    return _cache[w]


def side(w, im):
    """the place dict of one image as the operator gives it to temporal.Pair (P, rad, A, lc, S, geo) + c (px) + object rows."""
    d = run(w)['img'][im]; pl = dict(d['pl']); pl['geo'] = d['geo']; pl['o'] = d['o']; pl['ib'] = d['ib']
    return pl


def reg_of(w, v):
    """the registration of view v as operator.answer computed it (LOG of the recent image), dict for temporal.Pair, or None."""
    L = run(w)['log'].get(v+'_recent')
    if L is None or L['reg'] is None: return None
    nfa, m, al, t = L['reg']; return dict(nfa=nfa, m=m, alpha=al, t=np.array(t, float))


def pair(w, v):
    r = reg_of(w, v)
    if r is None: return None
    return temporal.Pair(side(w, v+'_recent'), side(w, v+'_prior'), r)


def target_masks(w, im, dil=29):
    tg = np.load(f'{LAB}/data/{w}/{im}_target.npz'); rm = tg['region_mask'] > 0; mm = tg['mc_mask'] > 0
    near = ndi.binary_dilation(rm, iterations=dil) if rm.any() else rm
    paint = ndi.binary_dilation(mm, iterations=4) if mm.any() else None
    return rm, near, paint


def at(mask, yx):
    yy = np.clip(np.round(yx[:, 0]).astype(int), 0, mask.shape[0]-1); xx = np.clip(np.round(yx[:, 1]).astype(int), 0, mask.shape[1]-1)
    return mask[yy, xx]


def matched_partner(Pa, ra, Pb, rb):
    """temporal.matched, returning the partner: per object of a the index in b of its own object (-1: none) and the kind
    ('ext': lies inside the extent of a body of b, partner = the nearest such body; 'pair': maximum matching, the same
    scipy call as temporal.matched)."""
    na = len(Pa); part = np.full(na, -1); kind = np.array(['']*na, dtype=object)
    if na == 0 or len(Pb) == 0: return part, kind
    D = np.hypot(Pa[:, None, 0]-Pb[None, :, 0], Pa[:, None, 1]-Pb[None, :, 1])
    ext = (D <= rb[None, :]) & (rb[None, :] > 0); out = ext.any(1)
    for i in np.nonzero(out)[0]:
        j = np.nonzero(ext[i])[0]; part[i] = j[np.argmin(D[i, j])]; kind[i] = 'ext'
    E = (D-np.maximum(ra[:, None], rb[None, :]) <= temporal.RES) & ~out[:, None]
    if E.any():
        m = maximum_bipartite_matching(csr_matrix(E), perm_type='column')
        for i in np.nonzero(m >= 0)[0]: part[i] = m[i]; kind[i] = 'pair'
    assert np.array_equal(part >= 0, temporal.matched(Pa, ra, Pb, rb))
    return part, kind


def pb_tail(p, n):
    return temporal._pb_tail(np.asarray(p, float), n)


def quant(x):
    x = np.asarray(x, float)
    if len(x) == 0: return dict(n=0)
    q = np.percentile(x, [1, 5, 25, 50, 75, 95, 99])
    return dict(n=len(x), p1=q[0], p5=q[1], q1=q[2], med=q[3], q3=q[4], p95=q[5], p99=q[6])
