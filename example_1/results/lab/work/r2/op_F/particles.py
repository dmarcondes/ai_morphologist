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


SHRINK = True     # K6: the scale b of a cell is shrunk towards the cell's value over the population of images (B_PRIOR)
B_PRIOR = {(0, 0): (0.519, 0.020), (0, 1): (0.639, 0.030), (0, 2): (0.748, 0.050),
           (1, 0): (0.630, 0.071), (1, 1): (0.821, 0.044), (1, 2): (1.063, 0.062),
           (2, 0): (0.756, 0.000), (2, 1): (0.946, 0.000), (2, 2): (1.238, 0.066),
           (3, 0): (1.047, 0.000), (3, 1): (1.039, 0.140), (3, 2): (1.372, 0.106)}   # (octave, length): b0, tau from the 76 priors (k21_front.py x1)

SHAPE = True      # K21: the tail of a cell has the pooled shape G_SHAPE instead of the exponential
G_STEP = 0.5      # ln G(x) per cell at x = 0, 0.5, 1, ...: share of the tissue grains above T0 with normalised excess (T - T0) / b >= x, pooled over
                  # the 76 prior images (grains away from paint and not held by a body; work/scripts/k21_shape.py). Exponential: ln G = -x.
G_SHAPE = {(0, 0): (0.000, -0.498, -1.009, -1.548, -2.087, -2.630, -3.172, -3.701, -4.249, -4.709, -5.146, -5.594, -5.899, -6.226, -6.578, -6.852,
                   -7.127, -7.375, -7.602, -7.821, -7.979, -8.202, -8.399),
           (0, 1): (0.000, -0.495, -1.023, -1.571, -2.129, -2.696, -3.262, -3.816, -4.337, -4.865, -5.333, -5.788, -6.190, -6.562, -6.876, -7.170,
                   -7.490, -7.762, -8.113, -8.518, -8.794, -9.073, -9.511),
           (0, 2): (0.000, -0.494, -1.024, -1.564, -2.111, -2.659, -3.202, -3.718, -4.233, -4.716, -5.200, -5.627, -6.034, -6.399, -6.845, -7.289,
                   -7.660, -8.031, -8.364, -8.758, -9.235, -9.640),
           (1, 0): (0.000, -0.512, -1.048, -1.577, -2.089, -2.562, -3.039, -3.491, -3.945, -4.360, -4.735, -5.176, -5.620, -6.060, -6.479),
           (1, 1): (0.000, -0.500, -1.026, -1.549, -2.067, -2.565, -3.068, -3.543, -3.964, -4.370, -4.858, -5.274, -5.627, -6.007, -6.499, -6.862,
                   -7.144, -7.409, -7.861),
           (1, 2): (0.000, -0.500, -1.021, -1.555, -2.089, -2.592, -3.080, -3.553, -4.035, -4.482, -4.965, -5.383, -5.812, -6.261, -6.643, -6.971,
                   -7.522, -7.948)}   # k21_shape.py x1


def ln_tail(x, cell):
    """ln of the share of the cell's grains above T0 whose normalised excess is at least x."""
    if not SHAPE or cell not in G_SHAPE: return -x
    g = np.asarray(G_SHAPE[cell]); xm = G_STEP*(len(g)-1); slope = (g[-5]-g[-1])/(4*G_STEP)      # beyond the table: its slope over the last two units
    return np.where(x <= 0, -x, np.where(x <= xm, np.interp(x, G_STEP*np.arange(len(g)), g), g[-1]-slope*(x-xm)))


def tail_fit(v, t0=T0, cell=None):
    """N grains above t0 and the scale b of their exponential excess: b = median excess / ln 2 (relative sampling error 1.44 / sqrt N).
    SHRINK: ln b = w ln b_image + (1 - w) ln b0, w = tau^2 / (tau^2 + 1.44^2 / N) (the posterior mean of ln b under ln b ~ N(ln b0, tau^2))."""
    e = v[v >= t0]-t0
    if SHRINK and cell is not None:
        b0, tau = B_PRIOR[cell]
        if len(e) == 0: return 1, b0
        w = tau*tau/(tau*tau+1.44**2/len(e))
        return len(e), float(np.exp(w*np.log(max(np.median(e)/np.log(2), 0.25))+(1-w)*np.log(b0)))
    if len(e) < 30: return max(len(e), 1), np.nan
    return len(e), max(np.median(e)/np.log(2), 0.25)


def score(o):
    s = np.full((len(o), len(TL)), -np.inf); fits = {}
    for k in range(N_OCT):
        ok = o[:, C['oct']] == k
        for j, L in enumerate(TL):
            v = o[ok, C[L]]
            N, b = tail_fit(v, cell=(k, j))
            if np.isnan(b): b = fits[(k-1, L)][1]*1.25 if k > 0 else 0.6     # too few grains: scale from the finer octave
            fits[(k, L)] = (N, b)
            s[ok, j] = -ln_tail((v-T0)/b, (k, j))-np.log(N)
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
