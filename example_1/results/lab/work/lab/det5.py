"""Detector v3 (grains): anamorphosis -> thin top-hat W (width < w) -> grains = maxima of W with dynamics >= h0
-> per grain, length-limited contrasts T_L = W - gamma^diam_L(W) at the peak, L in LS. All flat operators."""
import numpy as np
from scipy import ndimage as ndi
from det1 import breast_mask, level_sigma, down2
from attr import diam_open, dynamics

LS = (8.0, 15.0, 30.0, 60.0)
COLS = ['y', 'x', 'oct', 'W', 'dyn', 'T8', 'T15', 'T30', 'T60', 'area', 'len', 'wid', 'ngr', 'dskin', 'gray', 'Jlev']


def disc(d):
    r = (d-1)/2; y, x = np.mgrid[:d, :d]-r
    return (x*x+y*y) <= (r+0.25)**2


def anamorphosis(c, mm, erode=30):
    """J = Phi(G1*c), Phi(g) = int dg / sigma(g); sigma = level-conditional robust scale of the DoG(1,2) band."""
    S = ndi.gaussian_filter(c, 1.0); lev = ndi.gaussian_filter(c, 8.0)
    Hb = S-ndi.gaussian_filter(c, 2.0)
    me = ndi.binary_erosion(mm, iterations=erode)
    if me.sum() < 10000: me = mm
    _, cen, sg = level_sigma(Hb, lev, me)
    g = np.arange(0, 4097, dtype=np.float64); sgi = np.interp(g, cen, sg)
    Phi = np.concatenate([[0], np.cumsum(1/sgi)[:-1]])
    J = np.interp(S, g, Phi).astype(np.float32)
    return J, S, (cen, sg)


def _fit(lo, hi, n, q):
    """extend [lo,hi) to a multiple of q inside [0,n) (into the air side when possible), else trim."""
    size = -(-(hi-lo)//q)*q
    if size <= n:
        if lo+size <= n: return lo, lo+size
        return n-size, n
    size = ((hi-lo)//q)*q
    return lo, lo+size


def grains(a, n_oct=4, w=5, h1=1.5, h0=2.5, margin_mm=2.0, px=0.07, return_maps=False):
    a = a.astype(np.float32)
    m = breast_mask(a); ys, xs = np.nonzero(m)
    y0, y1, x0, x1 = ys.min(), ys.max()+1, xs.min(), xs.max()+1
    q = 2**n_oct
    y0, y1 = _fit(y0, y1, a.shape[0], q); x0, x1 = _fit(x0, x1, a.shape[1], q)
    c = a[y0:y1, x0:x1]; mm = m[y0:y1, x0:x1]
    rows = []; keep = {}
    for k in range(n_oct):
        f = 2**k
        J, S, sig = anamorphosis(c, mm, erode=max(4, 30//f))
        Wt = J-ndi.grey_opening(J, footprint=disc(w))
        dsk = ndi.distance_transform_edt(np.pad(mm, 1, mode='edge'))[1:-1, 1:-1]*f*px   # distance to the breast edge (mm)
        Wt[dsk < margin_mm+w*f*px] = 0                                      # skin band, and the SE must fit inside the breast
        yb0, yb1 = (w if y0 == 0 else 0), (w if y1 == a.shape[0] else 0)    # at an image border the object is censored:
        xb0, xb1 = (w if x0 == 0 else 0), (w if x1 == a.shape[1] else 0)    # exclude one SE width
        Wt[:yb0] = 0; Wt[:, :xb0] = 0
        if yb1: Wt[-yb1:] = 0
        if xb1: Wt[:, -xb1:] = 0
        g = dynamics(Wt, h1, h0)
        if len(g):
            py = g[:, 0].astype(int); px_ = g[:, 1].astype(int)
            Gs = [diam_open(Wt, h1, L) for L in LS]
            Ts = [g[:, 2]-G[py, px_] for G in Gs]
            T30 = np.where(Wt >= h1, Wt, 0)-Gs[2]
            lab, n = ndi.label(T30 >= h0, structure=np.ones((3, 3)))
            li = lab[py, px_]
            if n:
                idx = np.arange(1, n+1)
                one = np.ones_like(Wt); yy, xx = np.indices(Wt.shape, dtype=np.float32)
                ar = ndi.sum(one, lab, idx)
                my = ndi.sum(yy, lab, idx)/ar; mx = ndi.sum(xx, lab, idx)/ar
                syy = ndi.sum(yy*yy, lab, idx)/ar-my**2+1/12; sxx = ndi.sum(xx*xx, lab, idx)/ar-mx**2+1/12
                sxy = ndi.sum(xx*yy, lab, idx)/ar-mx*my
                tr = syy+sxx; dt = np.sqrt(np.maximum((syy-sxx)**2/4+sxy**2, 0))
                ln = 4*np.sqrt(tr/2+dt)*f; wd = 4*np.sqrt(np.maximum(tr/2-dt, 1/12))*f
                ngr = np.bincount(li, minlength=n+1)[1:]
                pad = lambda v: np.concatenate([[0], v])[li]
                A_, L_, W_, N_ = pad(ar*f*f), pad(ln), pad(wd), pad(ngr)
            else:
                A_ = L_ = W_ = N_ = np.zeros(len(g))
            rows.append(np.column_stack([(py+0.5)*f-0.5+y0, (px_+0.5)*f-0.5+x0, np.full(len(g), k), g[:, 2], g[:, 3], *Ts,
                                         A_, L_, W_, N_, dsk[py, px_], S[py, px_], J[py, px_]]))
            if return_maps: keep[k] = dict(Gs=Gs, W=Wt, lab=lab, off=(y0, x0), sig=sig, J=J)
        if k < n_oct-1:
            c = down2(c); mm = down2(mm.astype(np.float32)) > 0.99
    out = np.concatenate(rows) if rows else np.zeros((0, len(COLS)))
    area_mm2 = float(m.sum())*px*px
    return (out, area_mm2, keep) if return_maps else (out, area_mm2)
