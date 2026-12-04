# k13_look.py [grtag=b3] : K13, measurement. For every target region of the recent images: the objects (S >= -3) inside it (n, n >= ln 7, largest
# body mm2, top score) and the most significant disc of the single-image group test whose centre lies inside it (log10 NFA; > 0 = not
# significant), its k, r, s; nipple distance of the region's centroid in the two views. -> stdout
import sys, math, numpy as np
sys.path.insert(0, 'work/scripts')
from objlib import *
import groups, views
from scipy import ndimage as ndi
tag = sys.argv[1] if len(sys.argv) > 1 else 'b3'
for w in WOMEN:
    L = None
    for im in IM[:2]:
        rm = np.load(f'data/{w}/{im}_target.npz')['region_mask']
        if not (rm > 0).any(): continue
        if L is None: L = load(tag, w, target=True)
        d = L[im]; o, S, geo, px = d['o'], d['S'], d['geo'], d['px']
        zone = o[:, C['dskin']] >= 6.0; g = (S >= -3.0) & zone; gi = np.nonzero(g)[0]
        Z = geo['d'] >= 6.0; q = geo['q']; off = np.array(geo['off'], float); P = (o[g][:, :2]-off+0.5)*px
        areas = groups.disc_areas(Z, q, tuple(groups.RADII)+(groups.RLOC,))
        res = groups.best_discs(P, S[g], Z, q, areas, local=True)
        lab, nl = ndi.label(rm > 0); gv = views.geometry(geo, px, 6.0)
        yy = np.clip(np.round(o[:, 0]).astype(int), 0, rm.shape[0]-1); xx = np.clip(np.round(o[:, 1]).astype(int), 0, rm.shape[1]-1)
        for l in range(1, nl+1):
            cy, cx = ndi.center_of_mass(lab == l); ins = lab[yy, xx] == l; a = ins & (S >= -3)
            ing = ins[gi]; best = res[ing]
            if len(best) and np.isfinite(best[:, 0]).any() and (best[:, 0] < 9).any():
                j = int(np.argmin(best[:, 0])); b = 'best disc log10 NFA %5.2f k %d r %.1f s %.1f' % (best[j, 0], best[j, 3], best[j, 1], best[j, 2])
            else: b = 'no disc with 3 objects'
            print('%s %-10s region (%4d,%4d) area %5.0f mm2 nipple distance %5.1f | objects %2d (in zone %2d), answers %2d, largest body %5.2f mm2, top S %5.1f | %s' % (w, im, cy, cx, (lab == l).sum()*px*px, views.nipple_distance(gv, cy, cx), a.sum(), (a & zone).sum(), (ins & (S >= math.log(7))).sum(), d['A'][ins].max() if ins.any() else 0, S[ins].max() if ins.any() else np.nan, b), flush=True)
