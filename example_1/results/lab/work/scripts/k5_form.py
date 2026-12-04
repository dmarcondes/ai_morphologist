# k5_form.py grtag w im y,x [y,x ...] : the form of the bodies at the given places: crop of J with the extent (level set at its base, red), the
# level set at half height (yellow) and the hollow at half depth (cyan); prints area, rho, phi, hollow area, solidity (area / convex hull area)
# of the extent and of the half-height set, number of components and of holes of the half-height set. -> work/r2/fig/k5_form_<w>_<im>.png
import sys, numpy as np
from scipy import ndimage as ndi
sys.path.insert(0, 'work/scripts')
from objlib import *
from k1_lib import prep
from skimage.morphology import reconstruction, convex_hull_image
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
tag, w, im = sys.argv[1:4]; places = [tuple(int(t) for t in a.split(',')) for a in sys.argv[4:]]
d = load(tag, w)[im]; pp = prep(w, im); J, off = pp['J'], pp['off']; T = d['T']
fig, ax = plt.subplots(1, len(places), figsize=(5*len(places), 5), squeeze=False)
for a, (y, x) in zip(ax[0], places):
    i = np.argmin(np.hypot(d['c'][:, 0]-y, d['c'][:, 1]-x)+1e6*(d['A'] == 0)); r = T[d['ib'][i]]
    y0, y1, x0, x1 = int(r[B['ey0']])-off[0]-6, int(r[B['ey1']])-off[0]+7, int(r[B['ex0']])-off[1]-6, int(r[B['ex1']])-off[1]+7
    j = J[y0:y1, x0:x1].astype(float); b = r[B['tbase']]; lab, _ = ndi.label(j >= b, structure=np.ones((3, 3)))
    l = lab[int(r[B['sy']])-off[0]-y0, int(r[B['sx']])-off[1]-x0]; E0 = lab == l; E = ndi.binary_fill_holes(E0); top = j[E].max()
    R = reconstruction(np.where(E, j.max(), j), j, method='erosion', footprint=np.ones((3, 3))); dd = np.where(E, R-j, 0); c = np.unravel_index(np.argmax(dd), dd.shape)
    hl, _ = ndi.label(dd >= dd[c]/2, structure=np.ones((3, 3))); Hh = hl == hl[c]
    half = E & (j >= 0.5*(b+top)); nc = ndi.label(half, structure=np.ones((3, 3)))[1]; nh = ndi.label(ndi.binary_fill_holes(half) & ~half)[1]
    sol = E.sum()/convex_hull_image(E).sum(); solh = half.sum()/max(convex_hull_image(half).sum(), 1)
    print('%s %s (%d,%d): A %.2f mm2 S %.1f | base %.1f top %.1f pass %.1f pit %.1f | rho %.2f phi %.2f hollow %d px (depth %.1f) | solidity extent %.2f, half-height %.2f; half-height set: %d components, %d holes (hole px %d)' % (
        w, im, y, x, d['A'][i], d['S'][i], b, top, R[c], j[c], d['rho'][i], d['phi'][i], Hh.sum(), dd[c], sol, solh, nc, nh, (ndi.binary_fill_holes(half) & ~half).sum()))
    a.imshow(j, cmap='gray'); a.contour(E, [0.5], colors='r', linewidths=0.6); a.contour(half, [0.5], colors='y', linewidths=0.6)
    if Hh.any() and dd[c] > 0: a.contour(Hh, [0.5], colors='c', linewidths=0.6)
    a.set_title('%s %s (%d,%d) A %.2f rho %.2f phi %.2f' % (w, im, y, x, d['A'][i], d['rho'][i], d['phi'][i]), fontsize=8)
plt.tight_layout(); fn = f'work/r2/fig/k5_form_{w}_{im}.png'; plt.savefig(fn, dpi=80); print(fn)
