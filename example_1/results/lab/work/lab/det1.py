"""Detector v1: per octave k, band-pass DoG normalised by level-conditional robust scale (z_k),
then flank top-hat t_k = z_k - sup_theta min(mean flank-, mean flank+)."""
import numpy as np
from scipy import ndimage as ndi
from numba import njit, prange

def breast_mask(a):
    sub = a[::8, ::8]
    hist = np.bincount(sub.ravel().astype(np.int64), minlength=4096)
    bgv = int(np.argmax(hist[:1000]))
    sm = ndi.uniform_filter(a.astype(np.float32), 31)
    m = sm > bgv + 40
    lab, n = ndi.label(m[::4, ::4])
    if n == 0: return m
    sizes = ndi.sum(np.ones_like(lab), lab, range(1, n+1))
    big = ndi.binary_fill_holes(lab == 1+np.argmax(sizes))
    return np.kron(big, np.ones((4, 4), bool))[:a.shape[0], :a.shape[1]] & m

def level_sigma(H, lev, mm, nb=24):
    v = lev[mm]
    qs = np.quantile(v[::17], np.linspace(0, 1, nb+1))
    cen = []; sg = []
    for lo, hi in zip(qs[:-1], qs[1:]):
        s = mm & (lev >= lo) & (lev <= hi); h = H[s][::3]
        if h.size < 200: continue
        cen.append((lo+hi)/2); sg.append(1.4826*np.median(np.abs(h-np.median(h))))
    cen = np.array(cen); sg = np.maximum(np.array(sg), 1e-3)
    return np.interp(lev, cen, sg).astype(np.float32), cen, sg

def flank_offsets(K=16, r1=4, r2=9):
    offs = np.zeros((K, r2-r1+1, 2), np.int64)
    for k in range(K):
        th = np.pi*k/K
        for j, r in enumerate(range(r1, r2+1)):
            offs[k, j, 0] = int(np.rint(r*np.sin(th))); offs[k, j, 1] = int(np.rint(r*np.cos(th)))
    return offs

@njit(parallel=True, cache=True)
def flank_bg(z, offs):
    H, W = z.shape; K, n, _ = offs.shape
    pad = 0
    for k in range(K):
        for j in range(n):
            pad = max(pad, abs(offs[k, j, 0]), abs(offs[k, j, 1]))
    out = np.zeros_like(z)
    for y in prange(pad, H-pad):
        for x in range(pad, W-pad):
            best = -1e30
            for k in range(K):
                a = 0.0; b = 0.0
                for j in range(n):
                    dy = offs[k, j, 0]; dx = offs[k, j, 1]
                    a += z[y+dy, x+dx]; b += z[y-dy, x-dx]
                m = a if a < b else b
                if m > best: best = m
            out[y, x] = best/n
    return out

@njit(parallel=True, cache=True)
def flank_bg_min(z, offs):
    """sup over orientations of the minimum of z over both flanks (continuity of a ridge)."""
    H, W = z.shape; K, n, _ = offs.shape
    pad = 0
    for k in range(K):
        for j in range(n):
            pad = max(pad, abs(offs[k, j, 0]), abs(offs[k, j, 1]))
    out = np.zeros_like(z)
    for y in prange(pad, H-pad):
        for x in range(pad, W-pad):
            best = -1e30
            for k in range(K):
                m = 1e30
                for j in range(n):
                    dy = offs[k, j, 0]; dx = offs[k, j, 1]
                    v = z[y+dy, x+dx]
                    if v < m: m = v
                    v = z[y-dy, x-dx]
                    if v < m: m = v
                    if m <= best: break
                if m > best: best = m
            out[y, x] = best
    return out

def down2(a):
    H, W = a.shape; H2, W2 = H//2*2, W//2*2
    return a[:H2, :W2].reshape(H2//2, 2, W2//2, 2).mean((1, 3))

def octave_maps(a, mask, n_oct=4, erode_px=30, K=16, r1=4, r2=9, mode='mean'):
    """returns list of dicts per octave: z, t (both float32, at octave resolution), scale factor"""
    out = []
    cur = a.astype(np.float32); m = mask.copy()
    offs = flank_offsets(K, r1, r2)
    for k in range(n_oct):
        f = 2**k
        mm = ndi.binary_erosion(m, iterations=max(2, erode_px//f))
        lev = ndi.gaussian_filter(cur, 8)
        Hb = ndi.gaussian_filter(cur, 1.0) - ndi.gaussian_filter(cur, 2.0)
        sm, cen, sg = level_sigma(Hb, lev, mm)
        z = Hb/sm
        z[~mm] = 0
        t = z - (flank_bg(z, offs) if mode == 'mean' else flank_bg_min(z, offs))
        t[~mm] = 0
        out.append(dict(z=z, t=t, f=f, cen=cen, sg=sg, mm=mm))
        cur = down2(cur); m = down2(m.astype(np.float32)) > 0.99
    return out
