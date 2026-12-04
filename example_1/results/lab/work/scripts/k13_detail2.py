# k13_detail2.py w.. : K13, the discs of fine detail of every image (entry in work/STATE.md, 2026-11-22 01:16). U1 = mean over D(c, 1.5 mm) of
# psi = W' - gamma_15(W') where W' >= H1. Independent discs = local maxima of U1 at distance >= 2 rho, centre in the zone.
# -> work/r2/k13d/<w>.pkl : image -> dict(discs = rows (y, x, U, nipple distance mm, paint within rho, in a target region), off, nip, px)
import sys, os, json, pickle, numpy as np
from scipy import ndimage as ndi
from scipy.signal import fftconvolve
sys.path.insert(0, 'operators/final')
import detect, morpho, temporal
RHO, LL = 1.5, 15; os.makedirs('work/r2/k13d', exist_ok=True)
for w in sys.argv[1:]:
    G = pickle.load(open(f'work/r2/gr_x1/{w}.pkl', 'rb')); res = {}
    for im in ('CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior'):
        tg = np.load(f'data/{w}/{im}_target.npz'); a = np.load(f'data/{w}/{im}.npy'); px = json.load(open(f'data/{w}/{im}.json'))['pixel_size_mm']; geo = G[im][1]
        r0, r1, c0, c1 = detect.field(a); c = a[r0:r1, c0:c1].astype(np.float32); m = detect.breast_mask(c, px)
        rm = (tg['region_mask'] > 0)[r0:r1, c0:c1]; pm = (tg['mc_mask'] > 0)[r0:r1, c0:c1]
        J = detect.anamorphosis(c, m, erode=30)[0]; Wt = J-ndi.grey_opening(J, footprint=detect.disc(detect.W_SE))
        dsk = ndi.distance_transform_edt(np.pad(m, 1, mode='edge'))[1:-1, 1:-1]*px
        band = dsk < detect.MARGIN_MM+detect.W_SE*px; band[:5] = True; band[-5:] = True; band[:, :5] = True; band[:, -5:] = True
        Wt[band] = 0; Wt = np.ascontiguousarray(Wt, dtype=np.float32)
        gam = morpho.diam_open(Wt, detect.H1, LL); psi = np.where(Wt >= detect.H1, Wt-gam, 0).astype(np.float32)
        r = int(round(RHO/px)); yy, xx = np.ogrid[-r:r+1, -r:r+1]; K = ((yy*yy+xx*xx) <= r*r).astype(np.float32); K /= K.sum()
        Z = dsk >= 6.0; nip = temporal.nipple(geo['d'] > 0, geo['q'])[0]; off = np.array(geo['off'], float)
        U = fftconvolve(psi, K, mode='same'); U[~Z] = 0
        py, px_ = np.nonzero((U == ndi.maximum_filter(U, size=4*r+1)) & Z & (U > 0))
        dn = np.hypot((py+r0-off[0]+0.5)*px-nip[0], (px_+c0-off[1]+0.5)*px-nip[1])
        pmd = ndi.binary_dilation(pm, structure=K > 0) if pm.any() else pm; rmd = ndi.binary_dilation(rm, iterations=3) if rm.any() else rm
        res[im] = dict(discs=np.c_[py+r0, px_+c0, U[py, px_], dn, pmd[py, px_], rmd[py, px_]], off=off, nip=np.array(nip, float), px=px)
    pickle.dump(res, open(f'work/r2/k13d/{w}.pkl', 'wb')); print(w, {im: len(v['discs']) for im, v in res.items()}, flush=True)
