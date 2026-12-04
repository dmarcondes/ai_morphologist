# facts.py : descriptive facts of the 38 women quoted in the report -> stdout (work/facts.txt).
# (1) images: shapes, pixel sizes, dead rows/columns of the image field (detect.field);
# (2) targets: women with regions, regions per view, equivalent diameter (mm) of the regions;
# (3) paint: strokes (8-connected components of mc_mask) on recent and prior images, inside and outside regions, stroke sizes;
# (4) noise: for every image, ratio of the largest to the smallest level-conditional sigma (24 level classes) at octave 0 and 3.
import sys, json, numpy as np
from collections import Counter
from scipy import ndimage as ndi
sys.path.insert(0, 'operators/final')
from detect import field, breast_mask, level_sigma, down2
W = [f'w{i:02d}' for i in range(1, 39)]; IM = ['CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior']
shapes = Counter(); pxs = Counter(); dead = Counter(); diam = []; nreg = Counter(); pos = set()
st = dict(recent_in=0, recent_out=0, prior=0); sizes = []; ratio = {0: [], 3: []}; imgs_paint = Counter()
for w in W:
    for im in IM:
        a = np.load(f'data/{w}/{im}.npy'); m = json.load(open(f'data/{w}/{im}.json')); px = m['pixel_size_mm']
        shapes[a.shape] += 1; pxs[px] += 1
        r0, r1, c0, c1 = field(a); dead[(r0, a.shape[0]-r1, c0, a.shape[1]-c1)] += 1
        t = np.load(f'data/{w}/{im}_target.npz'); lab, n = ndi.label(t['mc_mask'] > 0, structure=np.ones((3, 3)))
        if n:
            imgs_paint[im.split('_')[1]] += 1
            ar = ndi.sum(np.ones(lab.shape), lab, range(1, n+1)); sizes += list(2*np.sqrt(ar/np.pi)*px)
            if 'recent' in im:
                inr = ndi.maximum(t['region_mask'] > 0, lab, range(1, n+1)) > 0
                st['recent_in'] += int(inr.sum()); st['recent_out'] += int((~inr).sum())
            else: st['prior'] += n
        if 'recent' in im:
            rl, nr = ndi.label(t['region_mask'] > 0); nreg[(im[:3], nr)] += 1
            if nr: pos.add(w); diam += list(2*np.sqrt(ndi.sum(np.ones(rl.shape), rl, range(1, nr+1))/np.pi)*px)
        c = a[r0:r1, c0:c1].astype(np.float32); mm = breast_mask(c)
        for k in range(4):
            if k in ratio:
                S = ndi.gaussian_filter(c, 1.0); lev = ndi.gaussian_filter(c, 8.0); Hb = S-ndi.gaussian_filter(c, 2.0)
                me = ndi.binary_erosion(mm, iterations=max(4, 30//2**k))
                cen, sg = level_sigma(Hb, lev, me if me.sum() > 10000 else mm); ratio[k].append(sg.max()/sg.min())
            if k < 3: c = down2(c); mm = down2(mm.astype(np.float32)) > 0.99
print('(1) images:', len(W)*4, '| shapes', dict(shapes), '| pixel sizes', dict(pxs))
print('    dead (top rows, bottom rows, left columns, right columns) of the field:', dict(dead))
diam = np.array(diam); sizes = np.array(sizes)
print('(2) women with regions:', len(pos), sorted(pos))
print('    regions per recent image (view, number of regions): images', dict(nreg), '| total', len(diam))
print('    equivalent diameter of the regions (mm): min %.1f median %.1f max %.1f' % (diam.min(), np.median(diam), diam.max()))
print('(3) paint strokes: recent inside regions %d, recent outside regions %d, prior %d | images with paint: recent %d of 76, prior %d of 76'
      % (st['recent_in'], st['recent_out'], st['prior'], imgs_paint['recent'], imgs_paint['prior']))
print('    equivalent diameter of the strokes (mm): quartiles %.2f %.2f %.2f, 95 %% %.2f, max %.2f'
      % (*np.percentile(sizes, [25, 50, 75, 95]), sizes.max()))
for k in ratio:
    r = np.array(ratio[k]); print('(4) octave %d: sigma_max / sigma_min over the level classes: median %.1f, quartiles %.1f %.1f' % (k, np.median(r), *np.percentile(r, [25, 75])))
