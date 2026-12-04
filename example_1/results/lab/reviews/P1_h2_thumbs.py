"""P1_h2 step 2: low-resolution thumbnails with the lab's nipple estimate (red cross), the chest-side field border (cyan
line) and the target region (yellow contour). 4 thumbnails /tmp/rp/h2/thumb_<w>_<im>.png and a contact sheet of all the
images with geometry /tmp/rp/h2/thumbs_all.png. Usage: python reviews/P1_h2_thumbs.py (from the lab root)."""
import os, glob
import numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt

D = 'data'; G = '/tmp/rp/h2/geo'; OUT = '/tmp/rp/h2'; S = 8


def panel(ax, w, im):
    g = np.load(f'{G}/{w}_{im}.npz')
    a = np.load(f'{D}/{w}/{im}.npy', mmap_mode='r')[::S, ::S].astype(float)
    rm = np.load(f'{D}/{w}/{im}_target.npz')['region_mask'][::S, ::S]
    ax.imshow(a, cmap='gray', vmin=np.percentile(a, 1), vmax=np.percentile(a, 99.5))
    if rm.any(): ax.contour(rm, [0.5], colors='y', linewidths=0.8)
    r0, r1, c0, c1 = g['field']; side = int(g['side'])
    xc = c0 if side == 1 else c1-1
    ax.axvline(xc/S, color='c', lw=0.8)
    ny, nx = g['nip_px']
    ax.plot(nx/S, ny/S, 'r+', ms=14, mew=2)
    ax.set_title(f'{w} {im}  side={"chest left" if side == 1 else "chest right"}', fontsize=8)
    ax.set_xticks([]); ax.set_yticks([])


if __name__ == '__main__':
    for w, im in [('w11', 'CC_recent'), ('w11', 'MLO_recent'), ('w18', 'CC_recent'), ('w18', 'MLO_recent')]:
        f, ax = plt.subplots(figsize=(4, 5)); panel(ax, w, im); f.tight_layout()
        f.savefig(f'{OUT}/thumb_{w}_{im}.png', dpi=110); plt.close(f)
    fs = sorted(glob.glob(f'{G}/*.npz')); n = len(fs); nc = 8; nr = -(-n//nc)
    f, axs = plt.subplots(nr, nc, figsize=(2.2*nc, 2.7*nr))
    for ax in axs.ravel(): ax.axis('off')
    for ax, fn in zip(axs.ravel(), fs):
        b = os.path.basename(fn)[:-4]; w, im = b.split('_', 1); panel(ax, w, im); ax.axis('on')
    f.tight_layout(); f.savefig(f'{OUT}/thumbs_all.png', dpi=70); plt.close(f)
