"""Prototype detector v0: line-opening top-hat, level-normalised."""
import numpy as np
from scipy import ndimage as ndi

def line_fp(L, theta):
    h = L // 2
    fp = np.zeros((2*h+1, 2*h+1), bool)
    t = np.linspace(-h, h, 4*h+1)
    y = np.rint(t*np.sin(theta)).astype(int)+h; x = np.rint(t*np.cos(theta)).astype(int)+h
    fp[y, x] = True
    return fp

def sup_line_open(S, L, n_or=12):
    out = None
    for k in range(n_or):
        fp = line_fp(L, np.pi*k/n_or)
        o = ndi.grey_opening(S, footprint=fp)
        out = o if out is None else np.maximum(out, o)
    return out

def breast_mask(a):
    sub = a[::8, ::8]
    hist = np.bincount(sub.ravel().astype(np.int64), minlength=4096)
    bgv = int(np.argmax(hist[:1000]))            # air: the most frequent low value
    sm = ndi.uniform_filter(a.astype(np.float32), 31)
    m = sm > bgv + 40
    lab, n = ndi.label(m[::4, ::4])
    if n == 0: return m
    sizes = ndi.sum(np.ones_like(lab), lab, range(1, n+1))
    big = (lab == 1+np.argmax(sizes))
    big = ndi.binary_fill_holes(big)
    return np.kron(big, np.ones((4, 4), bool))[:a.shape[0], :a.shape[1]] & m
