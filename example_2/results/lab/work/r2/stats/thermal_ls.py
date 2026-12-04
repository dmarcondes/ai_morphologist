"""Level-set thermal statistic, exactly invariant under every increasing map of the thermal value.

Model. display value = G_f(temperature), G_f increasing and unknown per frame (palette order fixed, PROBLEM.md);
nothing else is assumed about G_f. Then the only thermal objects that mean the same thing in every rendering are the
upper/lower level sets {tau >= t} / {tau <= t} indexed by their tail probability p = |{tau >= t}| / N. A mine is an
EXTREME, COMPACT level set: a connected component of {tau >= t} (hot side) or {tau <= t} (cold side) whose size is
that of a mine of the band and whose shape fills its bounding box, and which keeps being such a component while the
level is lowered over many nats of tail probability (persistence). A tuft of hot texture merges with its neighbours
after a few steps.

Construction (one side; the cold side is the same on -tau):
  * tau = thermal_scalar(lwir) of operators/round1/model.py, any increasing function would do (exactly: only the
    order of the pixel values is used).
  * levels: p_j = 2^(-j/2), j = 4 .. J, from 0.25 down to the last p_j >= 4/N (N = pixels; J = 32 at 640x512):
    equally spaced by ln2/2 = 0.347 nats. Level j = {tau >= t_j}, t_j = the ceil(p_j N)-th largest value. With ties
    the set is larger than p_j N: every level is indexed by its ACTUAL tail fraction phat_j = |{tau >= t_j}| / N, and
    levels whose set equals the previous one are dropped (saturated or quantised renderings collapse levels: they
    then carry no persistence, instead of a spurious one).
  * components: scipy.ndimage.label, 8-connectivity.
  * compact in band b = (a, b) of P['bands'] (radii r_lo = radii[a], r_hi = radii[b-1]):
      pi (max(r_lo - d(r_lo), 1))^2 <= area <= pi (r_hi + d(r_hi))^2,  d(r) = max(1, 0.15 r)
    (d = P['ring_hw_t'], the thermal blur allowance already used for the thermal rim: native 336x256 shown at
    640x512, 1.9 px per sample), and area >= FILL_MIN * (bounding-box area), FILL_MIN = 1/2 = fill of a square
    rotated by 45 deg (a disc fills pi/4 at any orientation, an axis-parallel square 1). The minimum over
    orientations of a square, the other mine outline the lab has seen (site 112).
  * chains (elder rule of persistence): going from extreme to lenient levels, a compact component of level j
    continues the chain of the compact (same band) component of level j-1 it contains that was born first; if it
    contains none, a chain is born. A chain ends when its component becomes part of a non-compact component (merge
    with texture, or too large, or too thin), or when it merges into a compact one that contains an older chain.
  * persistence (nats) = ln p_end - ln p_start, p_end = phat of the level where the chain ended (for chains alive
    at the last level, phat_J * 2^(1/2), the next level of the grid), p_start = tail fraction at which the birth
    component reached the band's minimum area (the tail fraction of its k-th largest value, k = ceil(A_min)),
    clipped to [phat_{birth-1}, phat_birth] (phat_0 = phat_1 2^(-1/2)). So a chain of n levels has persistence
    between (n-1) and n steps of ln2/2; the refinement at the birth end makes the values continuous (the background
    law of m3 refuses a tied tail) and is itself a function of ranks only.
  * field: the value is put at the centroid of the chain's last compact component, on a disc of radius
    max(1, round(r_mid/3)) (the pipeline's reading window), at the band's middle radius index (a+b)//2; maximum
    where discs overlap; elsewhere (all slices of the band) -1e-3 x distance to the nearest disc, read by m3 exactly as zero evidence
    but without local maxima (see BG below; a band without chains is flat, -1). 13 radius slices like every field.
  * the values are nats already (a persistence of s nats = a range of tail probabilities of ratio e^s): they are
    NOT passed through tail_logp (which would anyway leave them unchanged up to an increasing map of each slice).
"""
import os, sys, importlib.util
import numpy as np
from scipy import ndimage as ndi

_ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
_name = 'r1_model_ls'
if _name in sys.modules: B = sys.modules[_name]
else:
    _sp = importlib.util.spec_from_file_location(_name, os.path.join(_ROOT, 'operators', 'round1', 'model.py'))
    B = importlib.util.module_from_spec(_sp); sys.modules[_name] = B; _sp.loader.exec_module(B)

STEP = 0.5 * np.log(2.0)   # nats between levels (p_j = 2^(-j/2))
P_HI = 0.25                # most lenient level (j = 4)
N_MIN = 4.0                # most extreme level: about 4 pixels
FILL_MIN = 0.5             # area / bounding-box area: square rotated by 45 deg
_S8 = np.ones((3, 3), bool)
# Background of the field away from the chain discs. 'zero' (first version, measured as LS1z): a zero plateau, every
# pixel of which is a local maximum for m3's peak finder, so hundreds of zero-valued peaks enter each band's peak list;
# in bands 2-3 (few chains) the background tail is then mostly zeros, the fitted scale collapses and a single chain
# gets ~780 nats. 'dist' (adopted): -BG_SLOPE x distance to the nearest disc on every slice of the band: no local
# maxima off the chains (the peaks are the chains), and every reading off a chain is below the smallest peak value,
# so apply_law gives it 0 exactly as a zero field would. BG_SLOPE has no effect as long as it is > 0.
BG = os.environ.get('LS_BG', 'dist')
BG_SLOPE = 1e-3


def level_grid(n):
    j = np.arange(4, 200); p = 2.0 ** (-j / 2.0); return p[p >= N_MIN / n][::-1]   # extreme first


def area_range(P, a, b):
    r = P['radii']; hw0, hw1 = P['ring_hw_t']; d = lambda x: max(hw0, hw1 * x)
    return np.pi * max(r[a] - d(r[a]), 1.0) ** 2, np.pi * (r[b - 1] + d(r[b - 1])) ** 2


def chains(tau, P, return_levels=False):
    """persistence chains of the compact components of the upper level sets of tau.
    returns, per band, an array of rows (y, x, persistence, p_start, p_end, last area)"""
    H, W = tau.shape; n = tau.size; flat = tau.ravel()
    srt = np.sort(flat)                                   # ascending
    tailcount = lambda v: n - np.searchsorted(srt, v, side='left')   # |{tau >= v}|
    grid = level_grid(n)
    bands = P['bands']; nb = len(bands); ranges = [area_range(P, a, b) for a, b in bands]
    kmin = [int(np.ceil(lo)) for lo, _ in ranges]
    yy, xx = np.mgrid[0:H, 0:W]
    out = [[] for _ in range(nb)]
    prev_lab = None; prev_cnt = -1; prev_p = None
    st = None        # state of the previous level's components: per band chain arrays
    levels = []
    for pj in grid:
        k = int(np.ceil(pj * n)); t = srt[n - k]; cnt = int(tailcount(t))
        if cnt == prev_cnt: continue                       # same set as the previous level (ties)
        if cnt >= n: break                                 # the whole frame: nothing is compact any more
        ph = cnt / n; levels.append(ph)
        mask = tau >= t
        lab, m = ndi.label(mask, _S8)
        idx = np.arange(1, m + 1)
        lf = lab.ravel(); sel = lf > 0; ls = lf[sel]
        area = np.bincount(ls, minlength=m + 1)[1:].astype(float)
        sy = np.bincount(ls, yy.ravel()[sel], m + 1)[1:]; sx = np.bincount(ls, xx.ravel()[sel], m + 1)[1:]
        cy = sy / area; cx = sx / area
        sl = ndi.find_objects(lab)
        bh = np.array([s[0].stop - s[0].start for s in sl], float); bw = np.array([s[1].stop - s[1].start for s in sl], float)
        fill = area / (bh * bw)
        comp = np.array([(area >= lo) & (area <= hi) & (fill >= FILL_MIN) for lo, hi in ranges])   # nb x m
        # parent (component of this level) of each component of the previous level
        if prev_lab is not None and prev_m > 0:
            par = np.asarray(ndi.maximum(lab, prev_lab, np.arange(1, prev_m + 1)), int) - 1
        else:
            par = np.zeros(0, int)
        p_prev = prev_p if prev_p is not None else ph * 2.0 ** -0.5
        new_st = []
        for bi in range(nb):
            cid_ps = np.full(m, np.nan)                     # p_start of the chain carried by each component
            cy_, cx_ = cy, cx
            if st is not None:
                ps_c = st[bi]['ps']                         # per previous component (nan = no chain)
                has = np.nonzero(np.isfinite(ps_c))[0]
                if len(has):
                    pa = par[has]; okp = comp[bi][pa]
                    # chains whose parent is not compact end here
                    for i in has[~okp]:
                        out[bi].append((st[bi]['y'][i], st[bi]['x'][i], np.log(ph) - np.log(ps_c[i]), ps_c[i], ph, st[bi]['a'][i]))
                    h2 = has[okp]; pa2 = pa[okp]
                    if len(h2):
                        o = np.lexsort((ps_c[h2], pa2)); h2 = h2[o]; pa2 = pa2[o]
                        first = np.concatenate([[True], pa2[1:] != pa2[:-1]])
                        for i in h2[~first]:                # younger siblings merged into a compact component
                            out[bi].append((st[bi]['y'][i], st[bi]['x'][i], np.log(ph) - np.log(ps_c[i]), ps_c[i], ph, st[bi]['a'][i]))
                        cid_ps[pa2[first]] = ps_c[h2[first]]
            # births: compact components without an inherited chain
            born = np.nonzero(comp[bi] & ~np.isfinite(cid_ps))[0]
            if len(born):
                pst = np.empty(len(born))
                for q, c in enumerate(born):
                    s = sl[c]; v = tau[s][lab[s] == c + 1]
                    kk = min(kmin[bi], len(v)); vk = np.partition(v, len(v) - kk)[len(v) - kk]
                    pst[q] = tailcount(vk) / n
                cid_ps[born] = np.clip(pst, p_prev, ph)
            new_st.append(dict(ps=cid_ps, y=cy, x=cx, a=area))
        st = new_st; prev_lab = lab; prev_m = m; prev_cnt = cnt; prev_p = ph
    if st is not None:                                      # chains alive at the last level
        p_end = min(1.0, prev_p * 2.0 ** 0.5)
        for bi in range(nb):
            for i in np.nonzero(np.isfinite(st[bi]['ps']))[0]:
                out[bi].append((st[bi]['y'][i], st[bi]['x'][i], np.log(p_end) - np.log(st[bi]['ps'][i]), st[bi]['ps'][i], p_end, st[bi]['a'][i]))
    res = [np.array(o, float).reshape(-1, 6) for o in out]
    return (res, np.array(levels)) if return_levels else res


def paint(ch, P, shape):
    """field stack (13, H, W): persistence on a disc of radius max(1, round(r_mid/3)) at the chain's centroid,
    at the band's middle radius index; max where discs overlap; zero elsewhere"""
    H, W = shape; F = np.zeros((len(P['radii']), H, W), np.float32)
    for bi, (a, b) in enumerate(P['bands']):
        c = ch[bi]
        if len(c) == 0: continue
        mid = (a + b) // 2; h = max(1, int(round(P['radii'][mid] / 3)))
        y = np.clip(np.round(c[:, 0]).astype(int), 0, H - 1); x = np.clip(np.round(c[:, 1]).astype(int), 0, W - 1)
        S = np.zeros((H, W), np.float32); np.maximum.at(S, (y, x), c[:, 2].astype(np.float32))
        fy, fx = np.mgrid[-h:h + 1, -h:h + 1]
        D = ndi.maximum_filter(S, footprint=(fy * fy + fx * fx) <= h * h, mode='constant', cval=0.0)
        if BG == 'zero': F[mid] = D; continue
        on = D > 0
        bg = (-BG_SLOPE * ndi.distance_transform_edt(~on)).astype(np.float32)
        F[a:b] = bg[None]; F[mid] = np.where(on, D, bg)
    if BG != 'zero':
        for bi, (a, b) in enumerate(P['bands']):
            if len(ch[bi]) == 0: F[a:b] = -1.0                 # no chain: a flat field, which m3 gives no law
    return F


def level_fields(tau, P, sides=('Lh', 'Lc')):
    out = {}
    for s in sides:
        out[s] = paint(chains(tau if s == 'Lh' else -tau, P), P, tau.shape)
    return out


def fields_ls(rgb, lwir, P):
    """LS1: {'V', 'Lh', 'Lc'}; use with groups=[["V"],["Lh","Lc"]]"""
    V, _ = B.statistics(rgb, lwir, P)
    out = {'V': V}; out.update(level_fields(B.thermal_scalar(lwir).astype(np.float64), P)); return out


def fields_ls_th(rgb, lwir, P):
    """LS2: {'V', 'Th', 'Lh', 'Lc'}; use with groups=[["V"],["Th","Lh","Lc"]]"""
    V, Th = B.statistics(rgb, lwir, P)
    out = {'V': V, 'Th': Th}; out.update(level_fields(B.thermal_scalar(lwir).astype(np.float64), P)); return out


def fields_ls_hot(rgb, lwir, P):
    """LS3: {'V', 'Lh'}; use with groups=[["V"],["Lh"]]"""
    V, _ = B.statistics(rgb, lwir, P)
    out = {'V': V}; out.update(level_fields(B.thermal_scalar(lwir).astype(np.float64), P, ('Lh',))); return out
