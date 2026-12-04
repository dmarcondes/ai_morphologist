"""dot3: commitment R10, a size-selected lightness extremum ('Dot') as a THIRD SENSOR in the two smallest bands.

Reused (read, adapted, not imported): referee S, reviews/S2_F_tophat_run.py (size-selected white and black top-hats
on CIELAB L, opening at a small scale minus opening at a large scale, both polarities) and reviews/S2_F_tophat_rank.py
(rank of a box among the frame's own top-hat maxima on no box, maxima in a 5x5 window, box + 2 px); referee P,
reviews/P2_tophat.py (white top-hat of the luminance with a disc of about the mine's size).

Definition, at radius r_k of the grid P['radii'] (2 * 1.25^k):
  L      = CIELAB L* of the rgb frame (skimage.color.rgb2lab; D65), no presmoothing.
           Why L*: the cue is the body's albedo as an interpreter reads it (perceptual lightness, referee S's choice);
           the mean of the channels would weight blue as much as green and red; no presmoothing because the small
           opening below already removes everything narrower than a blade (and single-pixel noise).
  B_L(k) = disc {y^2 + x^2 <= (1.5 r_k)^2} (real radius): a body of radius r_k, plus about one pixel of blur
           (0.5 r_k >= 1 px for every k), cannot contain it, so the opening (closing) by it removes the body.
  B_S(k) = disc {y^2 + x^2 <= (r_k / 2)^2}, radius floored at 1 px (k = 0: r_k/2 = 1 exactly): r_k/2 = 1, 1.25, 1.56,
           1.95, 2.44, 3.05 px for k = 0..5, i.e. elements 3 to 7 px across. Grass blades are 1-2 px wide at these
           heights (the frame's visible resolution is ~1 px, P['sigma_v']); a structure that cannot contain B_S is
           removed by the opening with it, so a blade does not respond, while a body of radius r_k (diameter
           2 r_k = 4 B_S radii) contains B_S whole and survives. "Thicker than a blade, narrower than the body's scale."
           The ratio 1/2 is that of referee S (rs = round(s/2)); the large factor 1.5 instead of S's 2s+1 is the
           commitment's ("a body of radius r_k is removed by it"); neither was set on error counts.
  white  = open(L, B_S) - open(L, B_L)   ( = WTH_L - WTH_S, >= 0 since B_S is inside B_L )
  black  = close(L, B_L) - close(L, B_S) ( = BTH_L - BTH_S )
  Dot_k  = M.tail_logp(max(white, black), *P['q_tail'])   for k = 0..5 (bands 0 and 1)
  Dot_k  = 0                                                for k = 6..12 (bands 2 and 3: the sensor is not applicable;
           peak_table makes no candidates of a statistic that is 0 in a band, use_active then treats it as absent).
aux (per frame): 'dot_max' = (n, 3) float32 [y, x, value] of the local maxima (5x5 window, as S2_F) of max_k Dot_k with
value > 0, strongest first; 'dot_seconds' = time of the Dot field in this process."""
import os, sys, time
import numpy as np
from scipy import ndimage as ndi
from skimage import color
_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(_HERE)); import lab
M = lab.model()
K_DOT = 6           # radii indices 0..5 = bands 0 and 1 (P['bands'][1][1])
F_LARGE = 1.5       # large element radius / r_k
F_SMALL = 0.5       # small element radius / r_k (floored at 1 px)

def disc(R):
    n = int(np.floor(R + 1e-9)); y, x = np.mgrid[-n:n + 1, -n:n + 1]; return (y * y + x * x) <= R * R + 1e-9

def lightness(rgb):
    return color.rgb2lab(rgb)[..., 0].astype(np.float32)

def dot_raw(rgb, P):
    """(K_DOT, H, W) raw size-selected top-hat (larger polarity), lightness units"""
    L = lightness(rgb); radii = P['radii']; kd = P['bands'][1][1]
    co, cc = {}, {}
    def op(R):
        if R not in co: co[R] = ndi.grey_opening(L, footprint=disc(R), mode='reflect')
        return co[R]
    def cl(R):
        if R not in cc: cc[R] = ndi.grey_closing(L, footprint=disc(R), mode='reflect')
        return cc[R]
    out = []
    for k in range(kd):
        rl = F_LARGE * radii[k]; rs = max(1.0, F_SMALL * radii[k])
        out.append(np.maximum(op(rs) - op(rl), cl(rl) - cl(rs)))
    return np.stack(out)

def dot_field(rgb, P):
    raw = dot_raw(rgb, P); H, W = rgb.shape[:2]; q0, q1 = P['q_tail']
    D = np.zeros((len(P['radii']), H, W), np.float32)
    for k in range(len(raw)): D[k] = M.tail_logp(raw[k], q0, q1)
    return D

def maxima(F2, win=5):
    pk = np.argwhere((F2 == ndi.maximum_filter(F2, win, mode='nearest')) & (F2 > 0)); v = F2[pk[:, 0], pk[:, 1]]
    o = np.argsort(-v, kind='stable'); return np.column_stack([pk[o], v[o]]).astype(np.float32)

def cand(rgb, lwir, P):
    f = M.statistics(rgb, lwir, P)
    t = time.time(); D = dot_field(rgb, P); sec = time.time() - t
    f['Dot'] = D
    T = M.peak_table(f, P)
    Dm = D[:P['bands'][1][1]].max(0)
    return T, list(f), dict(dot_max=maxima(Dm), dot_seconds=sec)
