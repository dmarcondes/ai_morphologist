# k22_sup.py : K22, what the targets say of SUP (the distance under which two groups are one region). For every target region of the
# recent images: its largest diameter (Feret, mm), the radius of the smallest centred disc that holds it, the largest distance between two
# painted strokes inside it; for images with several targets: distances between their centroids and the smallest gap between them.
import sys, json, numpy as np
from scipy import ndimage as ndi
from scipy.spatial import ConvexHull
from scipy.spatial.distance import pdist, cdist
sys.path.insert(0, 'work/lab'); from evalreg import targets
D = []; G = []; S = []
for i in range(1, 39):
    w = f'w{i:02d}'
    for im in ['CC_recent', 'MLO_recent']:
        n, dts = targets(w, im)
        if not n: continue
        px = json.load(open(f'data/{w}/{im}.json'))['pixel_size_mm']; mm = np.load(f'data/{w}/{im}_target.npz')['mc_mask'] > 0
        sl, ns = ndi.label(mm, structure=np.ones((3, 3))); sc = np.array(ndi.center_of_mass(mm, sl, range(1, ns+1))).reshape(-1, 2)
        P = [d.yx for d in dts]; cen = [p.mean(0) for p in P]
        for j, p in enumerate(P):
            h = p[ConvexHull(p).vertices] if len(p) > 3 else p; fer = pdist(h).max()*px if len(h) > 1 else 0.0
            rc = np.hypot(*(p-cen[j]).T).max()*px
            tm = np.zeros(mm.shape, bool); tm[p[:, 0].astype(int), p[:, 1].astype(int)] = True
            ins = sc[tm[sc[:, 0].round().astype(int), sc[:, 1].round().astype(int)]] if ns else np.zeros((0, 2))
            sp = pdist(ins).max()*px if len(ins) > 1 else 0.0
            D.append((w, im, fer, rc, len(ins), sp))
            for k in range(j+1, n):
                hk = P[k][ConvexHull(P[k]).vertices]; G.append((w, im, np.hypot(*(cen[j]-cen[k]))*px, cdist(h, hk).min()*px))
fer = np.array([d[2] for d in D]); sp = np.array([d[5] for d in D])
print('target regions on recent images:', len(D))
print('largest diameter of the drawn region, mm: quantiles 0 .25 .5 .75 .9 1:', np.round(np.quantile(fer, [0, .25, .5, .75, .9, 1]), 1))
print('largest distance between two painted strokes inside a region, mm:      ', np.round(np.quantile(sp, [0, .25, .5, .75, .9, 1]), 1))
print('regions whose strokes spread over more than 8, 10, 15, 16, 20 mm:', [(int((sp > t).sum())) for t in (8, 10, 15, 16, 20)])
for d in sorted(D, key=lambda t: -t[5])[:8]: print('   %s %s diameter %.1f mm, strokes %d spread %.1f mm' % (d[0], d[1], d[2], d[4], d[5]))
print('pairs of distinct targets in one image:', len(G))
for g in sorted(G, key=lambda t: t[2]): print('   %s %s centroids %.1f mm apart, smallest gap between the drawn regions %.1f mm' % g)
