"""From the grain table of one image to scored objects (one object = one calcified body).

Score. Per image and per cell (octave k in {0, 1}, length L) the excess of T_L over t0, in units of the scale b of the cell,
has the upper tail G_cell, a table estimated once on the tissue grains of the 76 prior images (G_SHAPE; the exponential
exp(-x) is refuted by them beyond about 5 units). The scale of the image is shrunk towards the cell's prior:
ln b = w ln b_image + (1 - w) ln b0, w = tau^2 / (tau^2 + 1.44^2 / N), b_image = median excess / ln 2, (b0, tau) = B_PRIOR.
With N grains above t0 in the cell, NFA_cell(v) = N G((v - t0)/b) and S = max over the three lengths of -ln NFA_cell.

Objects. The body of a grain is the level set of its chain at the sharpest ring (body.py), accepted when its sharpness
passes S_G = (G* - G0)/b_G - ln N >= 0. Grains whose peaks lie in one body are one object; a maximum not resolved at half
height from a higher one is part of it; grains of the coarse octaves (2-3) are seeds of bodies only. Seven families of
tests per image (2 octaves x 3 lengths, and the sharpness of the body): an object is a calcification at S >= ln 7."""
import numpy as np
from detect import C, N_OCT, TB
from body import B

TL = ('T8', 'T15', 'T30')
T0 = 4.0
SMIN = -4.0       # grains below SMIN are not considered further

# the scale b of a cell is shrunk towards the cell's value over the population of images
B_PRIOR = {(0, 0): (0.519, 0.020), (0, 1): (0.639, 0.030), (0, 2): (0.748, 0.050),
           (1, 0): (0.630, 0.071), (1, 1): (0.821, 0.044), (1, 2): (1.063, 0.062),
           (2, 0): (0.756, 0.000), (2, 1): (0.946, 0.000), (2, 2): (1.238, 0.066),
           (3, 0): (1.047, 0.000), (3, 1): (1.039, 0.140), (3, 2): (1.372, 0.106)}   # (octave, length): b0, tau from the 76 priors (k21_front.py x1)

# the tail of a cell has the pooled shape G_SHAPE (octaves 0-1); the exponential elsewhere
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
    if cell not in G_SHAPE: return -x
    g = np.asarray(G_SHAPE[cell]); xm = G_STEP*(len(g)-1); slope = (g[-5]-g[-1])/(4*G_STEP)      # beyond the table: its slope over the last two units
    return np.where(x <= 0, -x, np.where(x <= xm, np.interp(x, G_STEP*np.arange(len(g)), g), g[-1]-slope*(x-xm)))


def tail_fit(v, cell, t0=T0):
    """N grains above t0 and the scale b of their excess: b_image = median excess / ln 2 (relative sampling error 1.44 / sqrt N),
    shrunk: ln b = w ln b_image + (1 - w) ln b0, w = tau^2 / (tau^2 + 1.44^2 / N) (the posterior mean of ln b under ln b ~ N(ln b0, tau^2))."""
    e = v[v >= t0]-t0
    b0, tau = B_PRIOR[cell]
    if len(e) == 0: return 1, b0
    w = tau*tau/(tau*tau+1.44**2/len(e))
    return len(e), float(np.exp(w*np.log(max(np.median(e)/np.log(2), 0.25))+(1-w)*np.log(b0)))


def score(o):
    s = np.full((len(o), len(TL)), -np.inf); fits = {}
    for k in range(N_OCT):
        ok = o[:, C['oct']] == k
        for j, L in enumerate(TL):
            v = o[ok, C[L]]
            N, b = tail_fit(v, (k, j))
            fits[(k, L)] = (N, b)
            s[ok, j] = -ln_tail((v-T0)/b, (k, j))-np.log(N)
    return s.max(1), fits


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
    S = np.where(oc <= 1, S, -np.inf)                # grains of octaves 2-3 are seeds of bodies only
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
