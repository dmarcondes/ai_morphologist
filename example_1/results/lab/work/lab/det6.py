"""Detector v4 (grains + bodies): anamorphosis -> thin top-hat W (width < w) -> grains = maxima of W with dynamics >= h0
-> per grain, length-limited contrasts T_L = W - gamma^diam_L(W) at the peak, and its half-contrast body in J
(size, solidity against the finer octave, host = brighter grain whose body holds it). All flat operators."""
import numpy as np
from scipy import ndimage as ndi
from det1 import breast_mask, level_sigma, down2
from attr import diam_open, dynamics, bodies
from det5 import disc, anamorphosis, _fit

LS = (8.0, 15.0, 30.0)
COLS = ['y', 'x', 'oct', 'W', 'dyn', 'T8', 'T15', 'T30', 'dskin', 'gray', 'cg', 'barea', 'bext', 'leak', 'sol',
        'h0', 'h1', 'h2', 'h3']
TB = 4.0      # bodies are computed for grains with W >= TB (the only ones that can score)
RB = 24       # body window half-size (px at the octave)


def grains(a, n_oct=4, w=5, h1=1.5, h0=2.5, margin_mm=2.0, px=0.07):
    a = a.astype(np.float32)
    m = breast_mask(a); ys, xs = np.nonzero(m)
    y0, y1, x0, x1 = ys.min(), ys.max()+1, xs.min(), xs.max()+1
    q = 2**n_oct
    y0, y1 = _fit(y0, y1, a.shape[0], q); x0, x1 = _fit(x0, x1, a.shape[1], q)
    c = a[y0:y1, x0:x1]; mm = m[y0:y1, x0:x1]
    rows = []; bmaps = []; pos = []; off = [0]; Sprev = np.zeros((1, 1), np.float32)
    for k in range(n_oct):
        f = 2**k
        J, S, (cen, sg) = anamorphosis(c, mm, erode=max(4, 30//f))
        Wt = J-ndi.grey_opening(J, footprint=disc(w))
        dsk = ndi.distance_transform_edt(np.pad(mm, 1, mode='edge'))[1:-1, 1:-1]*f*px   # distance to the breast edge (mm)
        Wt[dsk < margin_mm+w*f*px] = 0                                      # skin band, and the SE must fit inside the breast
        yb0, yb1 = (w if y0 == 0 else 0), (w if y1 == a.shape[0] else 0)    # at an image border the object is censored:
        xb0, xb1 = (w if x0 == 0 else 0), (w if x1 == a.shape[1] else 0)    # exclude one SE width
        Wt[:yb0] = 0; Wt[:, :xb0] = 0
        if yb1: Wt[-yb1:] = 0
        if xb1: Wt[:, -xb1:] = 0
        g = dynamics(Wt, h1, h0)
        g = g[np.argsort(-g[:, 2], kind='stable')]
        py = g[:, 0].astype(np.int64); px_ = g[:, 1].astype(np.int64); n = len(g)
        Ts = [g[:, 2]-diam_open(Wt, h1, L)[py, px_] for L in LS] if n else [np.zeros(0)]*3
        gg = np.arange(0, 4097, dtype=np.float64); sgi = np.interp(gg, cen, sg)
        Phi = np.concatenate([[0], np.cumsum(1/sgi)[:-1]])
        nb = int((g[:, 2] >= TB).sum())
        glev = np.interp(J[py[:nb], px_[:nb]]-g[:nb, 2]/2, Phi, gg).astype(np.float32)   # the half-contrast level in gray units
        ar, ex, lk, so, ho, bmap = bodies(J, py[:nb], px_[:nb], g[:nb, 2].astype(np.float32), glev, Sprev, RB)
        pad = lambda v, fill: np.concatenate([v, np.full(n-nb, fill)])
        gray = S[py, px_]
        rows.append(np.column_stack([(py+0.5)*f-0.5+y0, (px_+0.5)*f-0.5+x0, np.full(n, k), g[:, 2], g[:, 3], *Ts,
                                     dsk[py, px_], gray, g[:, 2]*np.interp(gray, cen, sg), pad(ar*f*f, 0), pad(ex*f, 0), pad(lk, 0),
                                     pad(so, -1), pad(np.where(ho >= 0, ho+off[-1], -1), -1), *[np.full(n, -1.0)]*3]))
        bmaps.append(bmap); pos.append((py, px_)); off.append(off[-1]+n)
        Sprev = S
        if k < n_oct-1:
            c = down2(c); mm = down2(mm.astype(np.float32)) > 0.99
    out = np.concatenate(rows)
    hc = COLS.index('h1')
    for j in range(n_oct):                      # hosts at coarser octaves: the body (if any) holding the grain's peak
        py, px_ = pos[j]
        for k in range(j+1, n_oct):
            hid = bmaps[k][py >> (k-j), px_ >> (k-j)]
            out[off[j]:off[j+1], hc+k-j-1] = np.where(hid > 0, hid-1+off[k], -1)
    return out, float(m.sum())*px*px
