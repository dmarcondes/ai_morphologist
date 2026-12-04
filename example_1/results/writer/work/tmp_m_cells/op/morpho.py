"""Connected (flat) operators by union-find, 8-connectivity, on the pixels above a floor h1.
diam_open : diameter (Feret-extent) attribute opening
            gamma_L(W')(p) = sup{ v : the connected component of {W' >= v} containing p has Feret extent >= L },
            W' = W * 1[W >= h1]; extent = max over the 4 directions (y, x, (x+y)/sqrt2, (x-y)/sqrt2).
dynamics  : regional maxima with their dynamics (Grimaud)."""
import os
import numpy as np
from numba import njit

CACHE = os.access(os.path.dirname(os.path.abspath(__file__)), os.W_OK)   # the sandbox mounts this directory read-only

@njit(cache=CACHE)
def _find(par, i):
    r = i
    while par[r] != r: r = par[r]
    while par[i] != r:
        j = par[i]; par[i] = r; i = j
    return r

@njit(cache=CACHE)
def _ext(b, r):
    e = max(b[r, 1]-b[r, 0], b[r, 3]-b[r, 2])+1.0
    d = max(b[r, 5]-b[r, 4], b[r, 7]-b[r, 6])*0.70710678+1.0
    return max(e, d)

@njit(cache=CACHE)
def diam_open(W, h1, L):
    H, Wd = W.shape
    n = 0
    for y in range(H):
        for x in range(Wd):
            if W[y, x] >= h1: n += 1
    ys = np.empty(n, np.int32); xs = np.empty(n, np.int32); vs = np.empty(n, np.float32)
    k = 0
    for y in range(H):
        for x in range(Wd):
            if W[y, x] >= h1:
                ys[k] = y; xs[k] = x; vs[k] = W[y, x]; k += 1
    order = np.argsort(-vs, kind='mergesort')
    rank = np.full((H, Wd), -1, np.int32)
    par = np.arange(n).astype(np.int32)
    b = np.empty((n, 8), np.int32)
    nxt = np.full(n, -1, np.int32); tail = np.arange(n).astype(np.int32)
    passed = np.zeros(n, np.bool_); out = np.zeros(n, np.float32)
    for k in range(n):
        i = order[k]; y = ys[i]; x = xs[i]; v = vs[i]
        rank[y, x] = k
        b[k, 0] = y; b[k, 1] = y; b[k, 2] = x; b[k, 3] = x; b[k, 4] = x+y; b[k, 5] = x+y; b[k, 6] = x-y; b[k, 7] = x-y
        if L <= 1.0:
            passed[k] = True; out[k] = v
        for dy in range(-1, 2):
            for dx in range(-1, 2):
                if dy == 0 and dx == 0: continue
                yy = y+dy; xx = x+dx
                if yy < 0 or yy >= H or xx < 0 or xx >= Wd: continue
                r = rank[yy, xx]
                if r < 0: continue
                ra = _find(par, r); rb = _find(par, k)
                if ra == rb: continue
                # merge rb into ra
                for j in range(0, 8, 2):
                    if b[rb, j] < b[ra, j]: b[ra, j] = b[rb, j]
                    if b[rb, j+1] > b[ra, j+1]: b[ra, j+1] = b[rb, j+1]
                par[rb] = ra
                pa = passed[ra]; pb = passed[rb]
                if pa and pb:
                    pass
                elif pa and not pb:
                    q = rb
                    while q >= 0:
                        out[q] = v; q = nxt[q]
                elif pb and not pa:
                    q = ra
                    while q >= 0:
                        out[q] = v; q = nxt[q]
                    passed[ra] = True
                else:
                    nxt[tail[ra]] = rb; tail[ra] = tail[rb]
                    if _ext(b, ra) >= L:
                        q = ra
                        while q >= 0:
                            out[q] = v; q = nxt[q]
                        passed[ra] = True
    G = np.zeros((H, Wd), np.float32)
    for k in range(n):
        i = order[k]
        G[ys[i], xs[i]] = out[k]
    return G


@njit(cache=CACHE)
def dynamics(W, h1, hmin):
    """Regional maxima of W' = W 1[W >= h1] with their dynamics (Grimaud): peak value minus the highest level at which
    the maximum's component merges with a component holding a higher maximum (0 floor for the last survivor).
    Returns rows (y, x, peak, dyn) for maxima with dyn >= hmin."""
    H, Wd = W.shape
    n = 0
    for y in range(H):
        for x in range(Wd):
            if W[y, x] >= h1: n += 1
    ys = np.empty(n, np.int32); xs = np.empty(n, np.int32); vs = np.empty(n, np.float32)
    k = 0
    for y in range(H):
        for x in range(Wd):
            if W[y, x] >= h1:
                ys[k] = y; xs[k] = x; vs[k] = W[y, x]; k += 1
    order = np.argsort(-vs, kind='mergesort')
    rank = np.full((H, Wd), -1, np.int32)
    par = np.arange(n).astype(np.int32)
    peak = np.arange(n).astype(np.int32)       # rank index of the component's peak (smaller rank = higher value)
    dyn = np.full(n, -1.0, np.float32)
    for k in range(n):
        i = order[k]; y = ys[i]; x = xs[i]; v = vs[i]
        rank[y, x] = k
        for dy in range(-1, 2):
            for dx in range(-1, 2):
                if dy == 0 and dx == 0: continue
                yy = y+dy; xx = x+dx
                if yy < 0 or yy >= H or xx < 0 or xx >= Wd: continue
                r = rank[yy, xx]
                if r < 0: continue
                ra = _find(par, r); rb = _find(par, k)
                if ra == rb: continue
                pa = peak[ra]; pb = peak[rb]
                if pa <= pb:
                    lo = pb; hi = pa
                else:
                    lo = pa; hi = pb
                dyn[lo] = vs[order[lo]]-v
                par[rb] = ra; peak[ra] = hi
    m = 0
    for k in range(n):
        if par[k] == k: dyn[peak[k]] = vs[order[peak[k]]]
    for k in range(n):
        if dyn[k] >= hmin: m += 1
    out = np.empty((m, 4), np.float32); j = 0
    for k in range(n):
        if dyn[k] >= hmin:
            i = order[k]
            out[j, 0] = ys[i]; out[j, 1] = xs[i]; out[j, 2] = vs[i]; out[j, 3] = dyn[k]; j += 1
    return out
