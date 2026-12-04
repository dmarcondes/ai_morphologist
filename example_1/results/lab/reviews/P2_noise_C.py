"""P2 noise review, part C: stationarity of the fine noise of the lab's octave-0 J (detect.anamorphosis, model M2).
python3 -B reviews/P2_noise_C.py  -> /tmp/p2/noise/C_blocks.csv, C_regions.csv, smap_<w>_<image>.png"""
import sys, os, csv
sys.path.insert(0, 'reviews')
import numpy as np
from scipy import ndimage as ndi
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from P2_noise_common import *

B = 64
IMGS = [(w, im) for w, im, _, _ in FALSE] + [('w13', 'CC_prior'), ('w13', 'MLO_recent'), ('w17', 'MLO_prior'), ('w02', 'MLO_prior')]
IMGS += [(f'w{n:02d}', 'CC_recent' if n % 2 else 'MLO_recent') for n in (5, 10, 20, 24, 29, 33, 36, 38)]
FC = {(w, im): (cy, cx) for w, im, cy, cx in FALSE}

brow = []; rrow = []
for w, im in IMGS:
    a, px = load(w, im); H, W = a.shape
    J, mm, (oy, ox), fld, an = lab_J0(a, px)
    r = J-ndi.median_filter(J, 3); hJ = J.shape; del J
    # second measure: the lab's own calibration band, Hb = G1*c - G2*c, divided by sigma(G8*c) (= what M2 says is unit noise)
    gg, sgi, _ = an; c = a[oy:oy+hJ[0], ox:ox+hJ[1]].astype(np.float32)
    e = (ndi.gaussian_filter(c, 1.0)-ndi.gaussian_filter(c, 2.0))/np.interp(ndi.gaussian_filter(c, 8.0), gg, sgi).astype(np.float32)
    lev = ndi.uniform_filter(c, B); del c
    dsk = ndi.distance_transform_edt(np.pad(mm, 1, mode='edge'))[1:-1, 1:-1]*px
    side = 'L' if mm[:, 0].sum() >= mm[:, -1].sum() else 'R'
    nby, nbx = r.shape[0]//B, r.shape[1]//B
    rb = np.where(mm, r, np.nan)[:nby*B, :nbx*B].reshape(nby, B, nbx, B).transpose(0, 2, 1, 3).reshape(nby, nbx, B*B)
    cov = np.isfinite(rb).mean(2)
    s = np.full((nby, nbx), np.nan); s2 = np.full((nby, nbx), np.nan); fz = np.full((nby, nbx), np.nan)
    ok = cov >= 0.5
    med = np.nanmedian(rb[ok], 1); s[ok] = 1.4826*np.nanmedian(np.abs(rb[ok]-med[:, None]), 1)
    fz[ok] = (rb[ok] == 0).sum(1)/np.isfinite(rb[ok]).sum(1)
    del rb, r
    eb = np.where(mm, e, np.nan)[:nby*B, :nbx*B].reshape(nby, B, nbx, B).transpose(0, 2, 1, 3).reshape(nby, nbx, B*B)
    med = np.nanmedian(eb[ok], 1); s2[ok] = 1.4826*np.nanmedian(np.abs(eb[ok]-med[:, None]), 1)
    del eb, e
    gl = lev[B//2::B, B//2::B][:nby, :nbx]; del lev
    full = cov == 1.0
    s0 = np.median(s[full]); sn = s/s0; s20 = np.median(s2[full]); s2n = s2/s20
    yc = oy+np.arange(nby)*B+B/2-0.5; xc = ox+np.arange(nbx)*B+B/2-0.5
    r0, r1, c0, c1 = fld
    dcw = ((xc-c0) if side == 'L' else (c1-1-xc))*px
    dtb = np.minimum(yc, H-1-yc)*px
    dsb = dsk[np.arange(nby)*B+B//2, :][:, np.arange(nbx)*B+B//2]
    for i in range(nby):
        for j in range(nbx):
            if ok[i, j]:
                brow.append(dict(img=f'{w}_{im}', yc=yc[i], xc=xc[j], cov=cov[i, j], full=int(full[i, j]), s=s[i, j], sn=sn[i, j], s2=s2[i, j], s2n=s2n[i, j], fz=fz[i, j], grey=gl[i, j],
                                 dcw=dcw[j], dskin=dsb[i, j], dtb=dtb[i], px=px))
    # blocks of the false region
    reg = None
    if (w, im) in FC:
        cy, cx = FC[(w, im)]
        l, R, inn, thr, o = false_region(w, im, cy, cx)
        Rc = R[oy:oy+nby*B, ox:ox+nbx*B].reshape(nby, B, nbx, B).any((1, 3))
        reg = np.argwhere(Rc)
        for i, j in reg:
            rrow.append(dict(img=f'{w}_{im}', yc=yc[i], xc=xc[j], cov=cov[i, j], full=int(full[i, j]),
                             sn=sn[i, j] if ok[i, j] else np.nan, s2n=s2n[i, j] if ok[i, j] else np.nan,
                             fz=fz[i, j], grey=gl[i, j], dcw=dcw[j], dskin=dsb[i, j]))
        del R
    # map figure
    fig, ax = plt.subplots(1, 3, figsize=(19, 8))
    ext = (ox-.5, ox+nbx*B-.5, oy+nby*B-.5, oy-.5)
    im0 = ax[0].imshow(sn, cmap='magma', vmin=0.6, vmax=1.6, extent=ext, interpolation='nearest')
    ax[0].contour(xc, yc, np.where(full, 1.0, 0.0), [0.5], colors='c', linewidths=0.5)
    plt.colorbar(im0, ax=ax[0], fraction=0.04)
    ax[0].set_title(f'{w} {im}: 64px-block 1.4826MAD(J-med3 J)/image median\n(cyan: blocks fully in breast; side {side})', fontsize=9)
    im2 = ax[2].imshow(s2n, cmap='magma', vmin=0.6, vmax=1.6, extent=ext, interpolation='nearest'); plt.colorbar(im2, ax=ax[2], fraction=0.04)
    ax[2].set_title('64px-block 1.4826MAD of lab band (G1-G2)c / sigma(G8 c), / image median', fontsize=9)
    sm = a[::8, ::8].astype(float); lo, hi = np.percentile(sm[sm > np.percentile(sm, 30)], [1, 99.5])
    ax[1].imshow(sm, cmap='gray', vmin=lo, vmax=hi, extent=(-.5, W-.5, H-.5, -.5))
    ax[1].set_title(f'{w} {im} raw (1/8)', fontsize=9)
    if (w, im) in FC:
        for u in ax: u.scatter([cx], [cy], s=400, facecolors='none', edgecolors='lime', linewidths=1.5)
    for u in ax: u.set_xlim(0, W); u.set_ylim(H, 0)
    plt.tight_layout(); plt.savefig(f'{OUT}/smap_{w}_{im}.png', dpi=70); plt.close()
    print(w, im, 'side', side, 'blocks full', int(full.sum()), 's0', round(float(s0), 4), 's2_0', round(float(s20), 3), flush=True)
    del a, mm, dsk
for name, rows in (('C_blocks', brow), ('C_regions', rrow)):
    with open(f'{OUT}/{name}.csv', 'w', newline='') as f:
        wr = csv.DictWriter(f, fieldnames=list(rows[0].keys())); wr.writeheader(); wr.writerows(rows)
