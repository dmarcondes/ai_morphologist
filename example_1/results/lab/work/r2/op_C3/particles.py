"""From the grain table of one image to scored, de-duplicated particles (one particle = one calcified object).

Score. Per image and per cell (octave k, length L) the upper tail of T_L over the grains of the cell is exponential:
P(T_L >= v | T_L >= t0) = exp(-(v-t0)/b), b = median excess / ln 2 (estimated on the image itself). With N grains above
t0 in the cell, NFA_cell(v) = N exp(-(v-t0)/b) is the expected number of grains of the cell at least as contrasted as v,
and S = max over the three lengths of -ln NFA_cell.

Particles. (i) grains of different octaves closer than 4 * 2^oct px are one object: the highest S represents it;
(ii) resolution criterion: a maximum whose dynamics is below half its height is not resolved from a higher maximum of
the same octave (the dip between them stays above its half height): it is part of that object;
(iii) a grain whose peak lies in the half-contrast body of a grain of a coarser octave is part of that coarser object
when the coarser grain is itself a detected object (S_host >= ln 12) and scores at least as much (bodies that continue
beyond their window are not objects and absorb nothing).

Evidence. Among grains of equal S the coarse ones (octaves 2-3) are less often calcium than the fine ones: the
odds ratio measured against the paint (work/scripts/octpaint.py) is worth DELTA_COARSE units of S. evidence() applies it."""
import numpy as np
from scipy.spatial import cKDTree
from detect import C, N_OCT, TB
from body import B

TL = ('T8', 'T15', 'T30')
T0 = 4.0
SMIN = -4.0       # grains below SMIN are not considered further
RAD_MERGE = 4.0   # px at the coarser octave
DELTA_COARSE = 3.45   # size-class prior (work/scripts/octpaint.py): a coarse particle (octaves 2-3) of score S is as often calcium as a fine one of score S - 3.45
S_OBJ = np.log(12.0)   # a host is an object when it is itself a detected calcification (S >= ln 12, operator.MC_THRESHOLD)


def tail_fit(v, t0=T0):
    e = v[v >= t0]-t0
    if len(e) < 30: return max(len(e), 1), np.nan
    return len(e), max(np.median(e)/np.log(2), 0.25)


def score(o):
    s = np.full((len(o), len(TL)), -np.inf); fits = {}
    for k in range(N_OCT):
        ok = o[:, C['oct']] == k
        for j, L in enumerate(TL):
            v = o[ok, C[L]]
            N, b = tail_fit(v)
            if np.isnan(b): b = fits[(k-1, L)][1]*1.25 if k > 0 else 0.6     # too few grains: scale from the finer octave
            fits[(k, L)] = (N, b)
            s[ok, j] = (v-T0)/b-np.log(N)
    return s.max(1), fits


def merge_octaves(o, S, rad=RAD_MERGE):
    """among grains of different octaves closer than rad*2^oct px keep the one with the highest S."""
    order = np.argsort(-S)
    y, x, f = o[:, 0], o[:, 1], 2.0**o[:, 2]
    tr = cKDTree(np.c_[y, x]); alive = np.ones(len(o), bool); rmax = rad*f.max() if len(o) else 0
    for i in order:
        if not alive[i]: continue
        for j in tr.query_ball_point([y[i], x[i]], rmax):
            if j != i and alive[j] and o[j, 2] != o[i, 2] and np.hypot(y[i]-y[j], x[i]-x[j]) <= rad*max(f[i], f[j]):
                alive[j] = False
    return alive


def particles(o, same='res', cross='sig'):
    """returns S and alive (the grain is a particle)."""
    S, fits = score(o)
    pre = S >= SMIN
    alive = np.zeros(len(o), bool)
    if pre.any(): alive[pre] = merge_octaves(o[pre], S[pre])
    ab = np.zeros(len(o), bool)
    if same == 'res':
        ab |= o[:, C['dyn']] < o[:, C['W']]/2
    elif same == 'body':
        h = o[:, C['h0']].astype(int); ab |= (h >= 0) & (o[h, C['leak']] == 0)
    if cross in ('S', 'sig'):
        smin = S_OBJ if cross == 'sig' else -np.inf
        for c in ('h1', 'h2', 'h3'):
            h = o[:, C[c]].astype(int)
            ab |= (h >= 0) & (S[h] >= S) & (S[h] >= smin) & (o[h, C['leak']] == 0)
    return S, alive & ~ab, fits


def evidence(o, S, delta=DELTA_COARSE):
    """score of the particle as a calcification: S for fine particles (octaves 0-1), S - delta for coarse ones."""
    return S-delta*(o[:, C['oct']] >= 2)


COARSE = 'body'   # K3. 'body': the coarse objects are the significant bodies (grains of octaves 2-3 are only seeds);
                  # 'delta': round 1, grains of octaves 2-3 not held by a body remain objects with the size-class shift


def objects(o, geo):
    """One row per object (K1, K2, K4). An object is
      - a main body (geo['bodies']: the sharpest level set around a seed, significant against the image's own chains) with
        the bodies and seeds that are not resolved from it inside its extent (body.select), and every grain whose seed
        they hold; score max(S_G of its bodies, S_thin of its grains);
      - or the grains (W >= TB, resolved: dyn >= W/2) that share a seed (the brightest pixel of J within the grain's own
        pixel) held by no body; score max S_thin.
    Returns ob (the grain row of the object's representative, y, x = the seed), S, ib (row of the body in geo['bodies'], -1: none)."""
    T = geo['bodies']; nb = len(T)
    S, fits = score(o)
    oc = o[:, C['oct']]
    if COARSE == 'body': S = np.where(oc <= 1, S, -np.inf)
    else: S = S-DELTA_COARSE*(oc >= 2)
    bid = o[:, C['body']].astype(np.int64); cand = o[:, C['W']] >= TB
    rows = []; So = []; ib = []
    if nb:
        Sm = np.full(nb, -np.inf); m = cand & (bid > 0)
        np.maximum.at(Sm, bid[m]-1, S[m])
        SG = np.full(nb, -np.inf); np.maximum.at(SG, T[:, B['main']].astype(np.int64)-1, T[:, B['S']])   # the sharpest of its bodies
        rep = np.full(nb, -1); idx = np.nonzero(m)[0]; idx = idx[np.argsort(o[idx, C['W']], kind='stable')]
        rep[bid[idx]-1] = idx                                   # the member grain of largest W
        ok = rep >= 0
        r = o[rep[ok]].copy(); r[:, 0] = T[ok, B['sy']]; r[:, 1] = T[ok, B['sx']]; r[:, C['G']] = T[ok, B['G']]
        rows.append(r); So.append(np.maximum(SG[ok], Sm[ok])); ib.append(np.nonzero(ok)[0])
    m = cand & (bid == 0) & (S >= SMIN) & (o[:, C['dyn']] >= o[:, C['W']]/2)
    idx = np.nonzero(m)[0]
    if len(idx):
        key = o[idx, C['sy']].astype(np.int64)*(1 << 20)+o[idx, C['sx']].astype(np.int64)
        order = np.lexsort((-S[idx], key)); idx = idx[order]; key = key[order]
        first = np.r_[True, key[1:] != key[:-1]]
        r = o[idx[first]].copy(); r[:, 0] = r[:, C['sy']]; r[:, 1] = r[:, C['sx']]
        rows.append(r); So.append(S[idx[first]]); ib.append(np.full(int(first.sum()), -1))
    if not rows: return np.zeros((0, o.shape[1])), np.zeros(0), np.zeros(0, np.int64)
    return np.concatenate(rows), np.concatenate(So), np.concatenate(ib).astype(np.int64)
