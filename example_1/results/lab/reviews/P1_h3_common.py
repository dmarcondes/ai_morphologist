"""P1_h3: edge-width measurement of candidate particles (outputs in /tmp/rp/h3/).
measure(img, y, x) implements the fixed definition of the review task:
  S = Gaussian(sigma=0.7) of the image (on a local window); p = argmax S within 3 px of (y, x);
  H_d = S(p) - opening(S, disc d)(p) for d in DS; H = H_55; w = smallest d with H_d >= 0.7 H; h = H_w;
  g = max |grad S| (Gaussian derivative sigma=1 applied to S) over pixels within distance w of p with
      S(p)-h <= S <= S(p); e = h/g.
  n = 1.4826 MAD(img - G_1(img)) in the 96 px window around p; area/major/minor/elongation of the component of
  {S >= S(p)-h/2} containing p in the 96 px window; 'leaves' = that component touches the window border.
Discs: footprint {dy^2+dx^2 <= r^2}, r=(d-1)/2 (diameter d pixels). The opening is evaluated only at p:
  opening(p) = max_{|c-p|<=r} min_{|q-c|<=r} S(q)  (exact, via row-decomposed 1D running minima)."""
import numpy as np
from scipy import ndimage as ndi

DS = (5, 7, 11, 17, 25, 37, 55)
HALF = 72          # crop half size (enough for 2r=54 + 3 px peak search + filter margins)
WIN = 96           # window for noise and half-height component


def disc_offsets(r):
    yy, xx = np.mgrid[-r:r + 1, -r:r + 1]
    return (yy ** 2 + xx ** 2) <= r * r


def opening_at(S, py, px, r):
    """grey opening of S by disc radius r, evaluated at (py, px). Needs S valid within 2r of p."""
    A = S[py - 2 * r:py + 2 * r + 1, px - 2 * r:px + 2 * r + 1]
    assert A.shape == (4 * r + 1, 4 * r + 1)
    # erosion at centres within r of the crop centre (crop centre = 2r)
    ero = np.full((2 * r + 1, 2 * r + 1), np.inf, dtype=np.float64)
    for dy in range(-r, r + 1):
        hw = int(np.floor(np.sqrt(r * r - dy * dy) + 1e-9))
        m = ndi.minimum_filter1d(A, 2 * hw + 1, axis=1, mode='nearest')
        # centres rows r..3r (crop coords), cols r..3r; source row = centre row + dy
        ero = np.minimum(ero, m[r + dy:3 * r + 1 + dy, r:3 * r + 1])
    return float(ero[disc_offsets(r)].max())


def crop(img, y, x, half=HALF):
    """float64 crop centred on (y, x) with reflect padding at image borders."""
    H, W = img.shape
    y0, y1, x0, x1 = y - half, y + half + 1, x - half, x + half + 1
    sy0, sy1, sx0, sx1 = max(y0, 0), min(y1, H), max(x0, 0), min(x1, W)
    c = np.asarray(img[sy0:sy1, sx0:sx1], dtype=np.float64)
    pad = ((sy0 - y0, y1 - sy1), (sx0 - x0, x1 - sx1))
    if any(v for p in pad for v in p):
        c = np.pad(c, pad, mode='reflect')
    return c


def measure(img, y, x, ret_detail=False):
    y, x = int(round(y)), int(round(x))
    C = crop(img, y, x)
    S = ndi.gaussian_filter(C, 0.7)
    c = HALF
    # local peak within 3 px (disc of radius 3)
    sub = S[c - 3:c + 4, c - 3:c + 4].copy()
    sub[~disc_offsets(3)] = -np.inf
    iy, ix = np.unravel_index(np.argmax(sub), sub.shape)
    py, px = c - 3 + iy, c - 3 + ix
    sp = S[py, px]
    Hd = np.array([sp - opening_at(S, py, px, (d - 1) // 2) for d in DS])
    Hc = Hd[-1]
    out = dict(peak_dy=int(py - c), peak_dx=int(px - c), H=float(Hc))
    for d, v in zip(DS, Hd):
        out[f'H{d}'] = float(v)
    if Hc > 0:
        k = int(np.argmax(Hd >= 0.7 * Hc))
        w = DS[k]; h = float(Hd[k])
    else:
        w = DS[0]; h = 0.0
    G = ndi.gaussian_gradient_magnitude(S, 1.0)
    yy, xx = np.mgrid[:S.shape[0], :S.shape[1]]
    dist = np.hypot(yy - py, xx - px)
    flank = (dist <= w) & (S >= sp - h) & (S <= sp)
    g = float(G[flank].max()) if flank.any() and h > 0 else 0.0
    e = h / g if g > 0 else np.nan
    # 96 px window around p
    wy0, wx0 = py - WIN // 2, px - WIN // 2
    Cw = C[wy0:wy0 + WIN, wx0:wx0 + WIN]
    resid = (C - ndi.gaussian_filter(C, 1.0))[wy0:wy0 + WIN, wx0:wx0 + WIN]
    n = 1.4826 * float(np.median(np.abs(resid - np.median(resid))))
    Sw = S[wy0:wy0 + WIN, wx0:wx0 + WIN]
    lab, _ = ndi.label(Sw >= sp - h / 2)
    comp = lab == lab[WIN // 2, WIN // 2]
    cy, cx = np.nonzero(comp)
    area = int(comp.sum())
    cov = np.cov(np.vstack([cy, cx]), bias=True) if area > 1 else np.zeros((2, 2))
    cov = cov + np.eye(2) / 12.0
    lam = np.sort(np.linalg.eigvalsh(cov))[::-1]
    major, minor = 4 * np.sqrt(lam[0]), 4 * np.sqrt(max(lam[1], 0))
    leaves = bool(comp[0, :].any() or comp[-1, :].any() or comp[:, 0].any() or comp[:, -1].any())
    out.update(w=int(w), h=h, g=g, e=float(e), n=n, hn=h / n if n > 0 else np.nan, area=area,
               major=float(major), minor=float(minor), elong=float(major / minor), leaves=leaves)
    if ret_detail:
        out['_S'] = S; out['_C'] = C; out['_p'] = (py, px)
    return out
