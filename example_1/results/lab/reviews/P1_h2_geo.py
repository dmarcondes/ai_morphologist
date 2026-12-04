"""P1_h2 step 1: breast geometry and nipple of the recent CC / MLO images, imitating operators/final/detect.grains (the
k = 0 part that builds geo: field -> breast_mask -> _fit to a multiple of 16 -> distance to the breast edge -> 16 px grid)
and temporal.nipple on geo['d'] > 0, as views.geometry / temporal.frame do.
Outputs /tmp/rp/h2/geo/<w>_<im>.npz: off, q, d (grid), nip_mm (grid frame), side, nip_px (y, x image pixels), field
(r0, r1, c0, c1), mask column extent, full-resolution distance to the breast edge (float16, mm) with its crop origin.
Usage: python reviews/P1_h2_geo.py   (from the lab root; 2 processes)"""
import os, sys, json
import numpy as np
from scipy import ndimage as ndi
from multiprocessing import Pool
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'operators', 'final'))
from detect import field, breast_mask, _fit, GRID, N_OCT
from temporal import nipple

D = 'data'; OUT = '/tmp/rp/h2/geo'


def one(job):
    w, im = job
    fn = f'{OUT}/{w}_{im}.npz'
    if os.path.exists(fn): return fn
    px = float(json.load(open(f'{D}/{w}/{im}.json'))['pixel_size_mm'])
    a0 = np.load(f'{D}/{w}/{im}.npy')
    r0, r1, c0, c1 = field(a0)
    a = a0[r0:r1, c0:c1].astype(np.float32); del a0
    m = breast_mask(a); ys, xs = np.nonzero(m)
    q = 2**N_OCT
    y0, y1 = _fit(ys.min(), ys.max()+1, a.shape[0], q); x0, x1 = _fit(xs.min(), xs.max()+1, a.shape[1], q)
    mm = m[y0:y1, x0:x1]
    dsk = ndi.distance_transform_edt(np.pad(mm, 1, mode='edge'))[1:-1, 1:-1]*px
    d = dsk[GRID//2::GRID, GRID//2::GRID].astype(np.float32)
    off = np.array((r0+y0, c0+x0), float); qq = GRID*px
    nip, side = nipple(d > 0, qq)
    nip_px = nip/px-0.5+off                       # inverse of (c - off + 0.5) * px
    np.savez_compressed(fn, off=off, q=qq, d=d, nip_mm=nip, side=side, nip_px=nip_px, px=px,
                        field=np.array((r0, r1, c0, c1)), mask_cols=np.array((xs.min()+c0, xs.max()+c0)),
                        dsk=dsk.astype(np.float16), dsk_off=off, shape=np.array(m.shape))
    return fn


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    jobs = []
    for w in sorted(os.listdir(D)):
        for im in ['CC_recent', 'MLO_recent']:
            if os.path.exists(f'{D}/{w}/{im}_target.npz') and np.load(f'{D}/{w}/{im}_target.npz')['region_mask'].any():
                jobs += [(w, 'CC_recent'), (w, 'MLO_recent')]
                break
    with Pool(2) as p:
        for fn in p.imap_unordered(one, jobs): print(fn, flush=True)
