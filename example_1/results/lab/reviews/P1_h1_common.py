"""Shared helpers for the P1_h1 local recent->prior registration (outputs in /tmp/rp/h1/).
Conventions: all registration happens in the 'prior working frame' = prior resampled to the recent pixel size and
mirrored in x if the chest side differs from the recent one. Rotation: an offset d=(dy,dx) (pixels) from the ROI in
the recent maps to offset rot(a) @ d from the matched point in the prior working frame, rot(a)=[[c,-s],[s,c]]."""
import os, sys, json
import numpy as np
from scipy import ndimage as ndi
LAB = '/lab'
sys.path.insert(0, f'{LAB}/operators/final')
from detect import breast_mask          # noqa: E402
from temporal import nipple             # noqa: E402
D = f'{LAB}/data'; O = f'{LAB}/organiser_runs/round_1/outputs'; OUT = '/tmp/rp/h1'
GRID = 16


def px_of(w, im):
    return float(json.load(open(f'{D}/{w}/{im}.json'))['pixel_size_mm'])


def rot(a):
    t = np.deg2rad(a); c, s = np.cos(t), np.sin(t)
    return np.array([[c, -s], [s, c]])


class Prior:
    """native prior image <-> working frame (resampled to px_r, mirrored if flip)."""
    def __init__(self, w, view, px_r, flip):
        self.w, self.view = w, view
        self.px_p = px_of(w, f'{view}_prior'); self.px_r = px_r; self.flip = flip
        self.native = np.load(f'{D}/{w}/{view}_prior.npy')
        H, W = self.native.shape; f = self.px_p/px_r
        self.shape = (int(round(H*f)), int(round(W*f))); self.Wn = W

    def to_native(self, yx):
        """working-frame (y, x) -> native prior pixel (y, x); yx (..., 2)."""
        yx = np.asarray(yx, float); k = self.px_r/self.px_p
        y = (yx[..., 0]+0.5)*k-0.5; x = (yx[..., 1]+0.5)*k-0.5
        if self.flip: x = self.Wn-1-x
        return np.stack([y, x], -1)

    def to_work(self, yx):
        yx = np.asarray(yx, float); k = self.px_p/self.px_r
        x = yx[..., 1]
        if self.flip: x = self.Wn-1-x
        return np.stack([(yx[..., 0]+0.5)*k-0.5, (x+0.5)*k-0.5], -1)

    def sample(self, arr, Y, X, order=1, cval=np.nan):
        """sample native array arr at working-frame coords (Y, X arrays)."""
        n = self.to_native(np.stack([Y, X], -1))
        return ndi.map_coordinates(arr.astype(np.float32), [n[..., 0], n[..., 1]], order=order, mode='constant', cval=cval)

    def work_image(self):
        if not self.flip and abs(self.px_p-self.px_r) < 1e-9: return self.native.astype(np.float32)
        Y, X = np.mgrid[:self.shape[0], :self.shape[1]].astype(np.float32)
        return self.sample(self.native, Y, X, order=1, cval=float(self.native.min()))


def nipple_frame(img, px, robust=True):
    """breast mask on a GRID-px grid -> nipple (y, x) in mm (pixel-edge origin) and side (+1 chest at x=0)."""
    G = breast_mask(img)[GRID//2::GRID, GRID//2::GRID]
    if robust:
        # thin strips along the image border (shoulder / skin folds) can be the farthest 'breast' from the chest:
        # open with a disc of ~10 mm radius and keep the largest component before locating the nipple
        r = int(round(10.0/(GRID*px)))
        Go = ndi.binary_opening(np.pad(G, r, mode='edge'), structure=disc(r))[r:-r, r:-r]
        lab, n = ndi.label(Go)
        if n:
            G = lab == 1+np.argmax(ndi.sum(Go, lab, range(1, n+1)))
    nip, side = nipple(G, GRID*px)
    return nip, side


def window(img, cy, cx, h, cval, reflect=False):
    """square window [cy-h, cy+h] x [cx-h, cx+h] (integers), padded with cval (or by reflection of the image)."""
    H, W = img.shape
    y0, y1, x0, x1 = cy-h, cy+h+1, cx-h, cx+h+1
    sy0, sy1, sx0, sx1 = max(0, y0), min(H, y1), max(0, x0), min(W, x1)
    if reflect and sy1 > sy0 and sx1 > sx0:
        return np.pad(img[sy0:sy1, sx0:sx1].astype(np.float32), ((sy0-y0, y1-sy1), (sx0-x0, x1-sx1)), mode='symmetric')
    out = np.full((2*h+1, 2*h+1), cval, np.float32)
    if sy1 > sy0 and sx1 > sx0:
        out[sy0-y0:sy1-y0, sx0-x0:sx1-x0] = img[sy0:sy1, sx0:sx1]
    return out


def disc(r):
    y, x = np.mgrid[-r:r+1, -r:r+1]
    return (x*x+y*y) <= r*r+0.25


def tissue_band(win, px):
    """remove small bright specks (grey opening, disc of diameter ~0.6 mm), then DoG(0.3 mm, 2.5 mm)."""
    r = max(1, int(round(0.3/px)))
    o = ndi.grey_opening(win, footprint=disc(r))
    return (ndi.gaussian_filter(o, 0.3/px)-ndi.gaussian_filter(o, 2.5/px)).astype(np.float32)


def contrast(win, crop_half=150):
    """C = (S - opening_11x11(S)) / s, S = G_0.7(win), s = 1.4826 MAD(win - G_1(win)) in the central 300-px crop."""
    S = ndi.gaussian_filter(win, 0.7)
    T = S-ndi.grey_opening(S, size=(11, 11))
    c = win.shape[0]//2; R = (win-ndi.gaussian_filter(win, 1.0))[c-crop_half:c+crop_half, c-crop_half:c+crop_half]
    R = R[np.isfinite(R)]
    s = 1.4826*np.median(np.abs(R-np.median(R)))
    return T/max(s, 1e-6), s
