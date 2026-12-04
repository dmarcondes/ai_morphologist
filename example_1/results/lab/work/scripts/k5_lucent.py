# k5_lucent.py grtag w : K5, second form: the lucent-centred body (closed rim). For every object of woman w with a body of 0.5 mm2 or more:
#   E = extent with holes filled (level set of J at its base b, component of the seed), hollow H = {closing by reconstruction - J >= half its
#   maximum} (component of the deepest point), rho = (pit - b)/(pass - b);
#   L1 = the centroid of E lies in H and rho <= 1/2 (the centre is lucent, and the hollow is resolved in depth);
#   also: solidity of E (area / convex hull), deepest concavity (px), hole of the half-height set holding the centroid.
# -> work/r2/k5_lucent_<tag>/<w>.npy rows (image index, y, x, area mm2, S, bodies, paint, inreg, rho, phi, L1, solidity, concavity px, L2)
import sys, os, numpy as np
from scipy import ndimage as ndi
sys.path.insert(0, 'work/scripts')
from objlib import *
from k1_lib import prep
from skimage.morphology import reconstruction, convex_hull_image
tag, w = sys.argv[1:3]; L = load(tag, w); rows = []
for k, im in enumerate(IM):
    d = L[im]; sel = np.nonzero(d['A'] >= 0.5)[0]
    if len(sel) == 0: continue
    pp = prep(w, im); J, off = pp['J'], pp['off']; T = d['T']
    for i in sel:
        r = T[d['ib'][i]]
        y0, y1, x0, x1 = max(int(r[B['ey0']])-off[0]-2, 0), int(r[B['ey1']])-off[0]+3, max(int(r[B['ex0']])-off[1]-2, 0), int(r[B['ex1']])-off[1]+3
        j = J[y0:y1, x0:x1].astype(float); b = r[B['tbase']]; lab, _ = ndi.label(j >= b, structure=np.ones((3, 3)))
        l = lab[int(r[B['sy']])-off[0]-y0, int(r[B['sx']])-off[1]-x0]
        if l == 0: continue
        E = ndi.binary_fill_holes(lab == l); top = j[E].max(); cy, cx = (int(round(t)) for t in ndi.center_of_mass(E))
        R = reconstruction(np.where(E, j.max(), j), j, method='erosion', footprint=np.ones((3, 3))); dd = np.where(E, R-j, 0.0); c = np.unravel_index(np.argmax(dd), dd.shape)
        L1 = 0; rho = 1.0; phi = 0.0
        if dd[c] > 0:
            hl, _ = ndi.label(dd >= dd[c]/2, structure=np.ones((3, 3))); H = hl == hl[c]; rho = (j[c]-b)/max(R[c]-b, 1e-6); phi = H.sum()/E.sum()
            L1 = int(H[cy, cx] and rho <= 0.5)
        hull = convex_hull_image(E); sol = E.sum()/hull.sum(); conc = ndi.distance_transform_edt(np.pad(hull & ~E, 1))[1:-1, 1:-1].max() if (hull & ~E).any() else 0.0
        half = E & (j >= 0.5*(b+top)); hole = ndi.binary_fill_holes(half) & ~half; L2 = int(hole[cy, cx])
        rows.append((k, d['o'][i, 0], d['o'][i, 1], d['A'][i], d['S'][i], d['nb'][i], d['paint'][i], d['inreg'][i], rho, phi, L1, sol, conc, L2))
os.makedirs(f'work/r2/k5_lucent_{tag}', exist_ok=True); np.save(f'work/r2/k5_lucent_{tag}/{w}.npy', np.array(rows, float).reshape(-1, 14)); print(w, len(rows), flush=True)
