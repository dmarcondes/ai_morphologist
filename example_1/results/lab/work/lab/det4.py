"""Detector v2: anamorphosis -> thin top-hat (width < w) -> diameter-opening top-hats (length < L) -> objects.
All flat operators; see report for the model."""
import numpy as np
from scipy import ndimage as ndi
from det1 import breast_mask, level_sigma, down2
from attr import diam_open, area_open

LS = (8.0, 15.0, 30.0)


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


AS = (16, 32)
COLS = ['y', 'x', 'oct', 'T8', 'T15', 'T30', 'F8', 'F15', 'F30', 'W', 'area', 'vol', 'len', 'wid', 'ang', 'dskin', 'gray', 'Jlev',
        'T8a16', 'T15a16', 'T30a16', 'T8a32', 'T15a32', 'T30a32']


def objects(a, n_oct=3, w=5, h1=1.5, h0=2.5, erode_mm=2.0, px=0.07, return_maps=False):
    a = a.astype(np.float32)
    m = breast_mask(a); ys, xs = np.nonzero(m)
    y0, y1, x0, x1 = ys.min(), ys.max()+1, xs.min(), xs.max()+1
    y1 = y0+((y1-y0)//8)*8; x1 = x0+((x1-x0)//8)*8
    c = a[y0:y1, x0:x1]; mm = m[y0:y1, x0:x1]
    rows = []; keep = {}
    for k in range(n_oct):
        f = 2**k
        J, S, sig = anamorphosis(c, mm, erode=max(4, 30//f))
        Wt = J-ndi.grey_opening(J, footprint=disc(w))
        dsk = ndi.distance_transform_edt(np.pad(mm, 1))[1:-1, 1:-1]*f*px   # image border counts as boundary
        Wt[dsk < erode_mm] = 0
        Gs = [diam_open(Wt, h1, L) for L in LS]
        Wp = np.where(Wt >= h1, Wt, 0)
        Ts = [Wp-G for G in Gs]
        T = Ts[-1]
        lab, n = ndi.label(T >= h0, structure=np.ones((3, 3)))
        if n:
            idx = np.arange(1, n+1)
            pos = np.array(ndi.maximum_position(T, lab, idx)); py, px_ = pos[:, 0], pos[:, 1]
            pk = [ndi.maximum(t, lab, idx) for t in Ts]; Fm = [ndi.maximum(G, lab, idx) for G in Gs]
            pa = [ndi.maximum(area_open(t, h0, A), lab, idx) for A in AS for t in Ts]
            one = np.ones_like(T); yy, xx = np.indices(T.shape, dtype=np.float32)
            ar = ndi.sum(one, lab, idx); vol = ndi.sum(T, lab, idx)
            my = ndi.sum(yy, lab, idx)/ar; mx = ndi.sum(xx, lab, idx)/ar
            syy = ndi.sum(yy*yy, lab, idx)/ar-my**2+1/12; sxx = ndi.sum(xx*xx, lab, idx)/ar-mx**2+1/12
            sxy = ndi.sum(xx*yy, lab, idx)/ar-mx*my
            tr = syy+sxx; dt = np.sqrt(np.maximum((syy-sxx)**2/4+sxy**2, 0))
            ln = 4*np.sqrt(tr/2+dt)*f; wd = 4*np.sqrt(np.maximum(tr/2-dt, 1/12))*f
            ang = 0.5*np.arctan2(2*sxy, sxx-syy)
            rows.append(np.column_stack([(py+0.5)*f-0.5+y0, (px_+0.5)*f-0.5+x0, np.full(n, k), *pk, *Fm, Wt[py, px_], ar, vol,
                                         ln, wd, ang, dsk[py, px_], S[py, px_], J[py, px_], *pa]))
        if return_maps: keep[k] = dict(Ts=Ts, Gs=Gs, W=Wt, lab=lab, off=(y0, x0), sig=sig, J=J)
        if k < n_oct-1:
            c = down2(c); mm = down2(mm.astype(np.float32)) > 0.99
    out = np.concatenate(rows) if rows else np.zeros((0, len(COLS)))
    return (out, keep) if return_maps else out
