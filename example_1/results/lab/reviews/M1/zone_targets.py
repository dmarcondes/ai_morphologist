"""Reviewer M: distance of each target region and of its paint to the breast edge (the operator ignores particles
closer than D_ZONE = 6 mm). Uses the cached geometry (geo['d'] = distance map in mm on a grid of step geo['q'] mm)."""
import pickle, glob, os, numpy as np
from scipy import ndimage as ndi
L = '/lab/data'
rows = []
for f in sorted(glob.glob(L+'/w*/*_recent_target.npz')):
    w = f.split('/')[-2]; im = os.path.basename(f).replace('_target.npz', '')
    t = np.load(f); R = t['region_mask']; P = t['mc_mask'] > 0
    if not R.any(): continue
    c = pickle.load(open('/tmp/reviewM/cache/%s_%s.pkl' % (w, im), 'rb')); geo = c['geo']; px = c['px']
    d = geo['d']; q = geo['q']; off = np.array(geo['off'], float)
    def dsk(y, x):
        iy = np.clip(((np.asarray(y)-off[0]+0.5)*px/q).astype(int), 0, d.shape[0]-1)
        ix = np.clip(((np.asarray(x)-off[1]+0.5)*px/q).astype(int), 0, d.shape[1]-1)
        return d[iy, ix]
    lab, n = ndi.label(R > 0)
    for k in range(1, n+1):
        m = lab == k; cy, cx = ndi.center_of_mass(m)
        yy, xx = np.nonzero(m & P)
        dp = dsk(yy, xx) if len(yy) else np.array([np.nan])
        ys, xs = np.nonzero(m); dr = dsk(ys[::50], xs[::50])
        rows.append((w, im, float(dsk([cy], [cx])[0]), float(np.nanmin(dp)), float(np.nanmedian(dp)), float(np.mean(dp < 6)), float(np.mean(dr < 6))))
rows.sort(key=lambda r: r[3])
print('woman image | dskin centroid mm | paint min | paint median | frac paint <6 mm | frac region <6 mm')
for r in rows: print('%s %-11s | %6.1f | %6.1f | %6.1f | %.2f | %.2f' % r)
print('targets', len(rows), '| paint min < 6 mm:', sum(r[3] < 6 for r in rows), '| < 8:', sum(r[3] < 8 for r in rows), '| < 10:', sum(r[3] < 10 for r in rows), '| centroid < 10:', sum(r[2] < 10 for r in rows))
