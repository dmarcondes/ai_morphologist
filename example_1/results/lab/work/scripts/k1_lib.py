# k1_lib.py : helpers of the body study (K1). prep(w, im) -> octave-0 anamorphosed image J on the crop of detect.grains, with its origin;
# strokes(w, im) -> table of painted strokes (label image, diameters mm, inside a target region or not); chain_at(J, y, x) -> chain and rings.
import sys, json, numpy as np
from scipy import ndimage as ndi
sys.path.insert(0, 'operators/r2')
import detect, body
IM = ['CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior']; WOMEN = ['w%02d' % i for i in range(1, 39)]
def prep(w, im, octave=0):
    a = np.load(f'data/{w}/{im}.npy'); px = json.load(open(f'data/{w}/{im}.json'))['pixel_size_mm']
    r0, r1, c0, c1 = detect.field(a); a = a[r0:r1, c0:c1].astype(np.float32)
    m = detect.breast_mask(a, px); ys, xs = np.nonzero(m); q = 2**detect.N_OCT
    y0, y1 = detect._fit(ys.min(), ys.max()+1, a.shape[0], q); x0, x1 = detect._fit(xs.min(), xs.max()+1, a.shape[1], q)
    c = a[y0:y1, x0:x1]; mm = m[y0:y1, x0:x1]
    for k in range(octave):
        c = detect.down2(c); mm = detect.down2(mm.astype(np.float32)) > 0.99
    J, S, an = detect.anamorphosis(c, mm, erode=max(4, 30//2**octave))
    return dict(J=J, S=S, an=an, mask=mm, off=(r0+y0, c0+x0), px=px, f=2**octave)
def strokes(w, im):
    tg = np.load(f'data/{w}/{im}_target.npz'); px = json.load(open(f'data/{w}/{im}.json'))['pixel_size_mm']
    sl, n = ndi.label(tg['mc_mask'] > 0, structure=np.ones((3, 3)))
    if n == 0: return sl, np.zeros(0), np.zeros(0, bool), np.zeros((0, 2))
    ar = np.bincount(sl.ravel())[1:]; dia = 2*np.sqrt(ar/np.pi)*px
    inreg = ndi.maximum(tg['region_mask'] > 0, sl, range(1, n+1)).astype(bool)
    cen = np.array(ndi.center_of_mass(sl > 0, sl, range(1, n+1)))
    return sl, dia, inreg, cen
class Chain:
    def __init__(self, shape, amax=6000):
        self.amax = amax; self.stamp = np.zeros(shape, np.int32); self.sid = 0
        self.oy = np.empty(amax, np.int32); self.ox = np.empty(amax, np.int32); self.ov = np.empty(amax, np.float32); self.ol = np.empty(amax, np.int32)
        self.hv = np.empty(8*amax+64, np.float32); self.hi = np.empty(8*amax+64, np.int64)
        self.ra = np.empty(400, np.int64); self.rt = np.empty(400, np.float32); self.rl = np.empty(400, np.int64); self.rg = np.empty(400, np.float32)
    def run(self, J, y, x):
        self.sid += 1
        n = body.chain(J, y, x, self.amax, self.stamp, self.sid, self.oy, self.ox, self.ov, self.ol, self.hv, self.hi)
        m = body.rings(self.ov, self.ol, n, self.ra, self.rt, self.rl, self.rg)
        return n, m
