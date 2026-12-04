# k13_detail.py w.. : K13, the statistic of fine bright detail in a disc without separated objects (entry in work/STATE.md, 2026-11-22 01:05).
# psi = W' - gamma_L(W') where W' >= H1 (L = 15 px), U1 = mean of psi over D(c, 1.5 mm); U2 = mean of W'+ over the disc. Independent discs = local
# maxima of U at distance >= 2 rho with centre in the zone. For each target region of a recent image: rank of its best disc among the independent
# discs outside target regions, in the image and in the band |nipple distance - that of the region| <= 20 mm. -> one line per region (stdout)
import sys, json, pickle, math, numpy as np
from scipy import ndimage as ndi
from scipy.signal import fftconvolve
sys.path.insert(0, 'operators/final')
import detect, morpho, temporal
RHO, LL, TOL = 1.5, 15, 20.0
for w in sys.argv[1:]:
    G = pickle.load(open(f'work/r2/gr_x1/{w}.pkl', 'rb')); out = pickle.load(open(f'work/r2/out_X1d/{w}.pkl', 'rb'))
    for im in ('CC_recent', 'MLO_recent'):
        tg = np.load(f'data/{w}/{im}_target.npz'); rm = tg['region_mask'] > 0
        if not rm.any(): continue
        a = np.load(f'data/{w}/{im}.npy'); px = json.load(open(f'data/{w}/{im}.json'))['pixel_size_mm']; geo = G[im][1]
        r0, r1, c0, c1 = detect.field(a); c = a[r0:r1, c0:c1].astype(np.float32); m = detect.breast_mask(c, px); rm = rm[r0:r1, c0:c1]; pm = (tg['mc_mask'] > 0)[r0:r1, c0:c1]
        J = detect.anamorphosis(c, m, erode=30)[0]; Wt = J-ndi.grey_opening(J, footprint=detect.disc(detect.W_SE))
        dsk = ndi.distance_transform_edt(np.pad(m, 1, mode='edge'))[1:-1, 1:-1]*px
        band = dsk < detect.MARGIN_MM+detect.W_SE*px; band[:5] = True; band[-5:] = True; band[:, :5] = True; band[:, -5:] = True
        Wt[band] = 0; Wt = np.ascontiguousarray(Wt, dtype=np.float32)
        gam = morpho.diam_open(Wt, detect.H1, LL); psi = np.where(Wt >= detect.H1, Wt-gam, 0).astype(np.float32)
        r = int(round(RHO/px)); yy, xx = np.ogrid[-r:r+1, -r:r+1]; K = ((yy*yy+xx*xx) <= r*r).astype(np.float32); K /= K.sum()
        Z = dsk >= 6.0; lab, nl = ndi.label(rm); nip = temporal.nipple(geo['d'] > 0, geo['q'])[0]; off = np.array(geo['off'], float)
        Y, X = np.indices(Z.shape, sparse=True); dn = np.hypot((Y+r0-off[0]+0.5)*px-nip[0], (X+c0-off[1]+0.5)*px-nip[1])
        ans = [(q[0]-r0, q[1]-c0) for q in out[im]['regs']]
        for nm, V in (('U1', psi), ('U2', np.maximum(Wt, 0))):
            U = fftconvolve(V, K, mode='same'); U[~Z] = 0
            pk = (U == ndi.maximum_filter(U, size=4*r+1)) & Z & (U > 0) & ~rm; py, px_ = np.nonzero(pk); pu = U[py, px_]; pd = dn[py, px_]
            onp = ndi.binary_dilation(pm, iterations=8)
            for l in range(1, nl+1):
                R = lab == l; cy, cx = ndi.center_of_mass(R); us = np.where(R & Z, U, 0); iy, ix = np.unravel_index(us.argmax(), us.shape); u = us[iy, ix]
                found = any(0 <= int(round(y)) < R.shape[0] and 0 <= int(round(x)) < R.shape[1] and R[int(round(y)), int(round(x))] for y, x in ans)
                inb = np.abs(pd-dn[iy, ix]) <= TOL; ab = pu > u
                npaint = int(sum(onp[max(0, y-r):y+r+1, max(0, x-r):x+r+1].any() for y, x in zip(py[ab], px_[ab])))
                print('%s %-10s region (%4d,%4d) %s | %s best disc %.3f (median of discs %.3f) | rank in image %3d of %3d (discs above holding paint %d) | rank in band %3d of %3d' % (
                    w, im, cy+r0, cx+c0, 'found ' if found else 'MISSED', nm, u, np.median(pu), 1+ab.sum(), len(pu)+1, npaint, 1+(ab & inb).sum(), inb.sum()+1), flush=True)
