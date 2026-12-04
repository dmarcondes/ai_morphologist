# k23_tiny.py : K23 correction 2. Strokes (8-connected components of mc_mask) by place and by equivalent diameter (2 sqrt(area/pi), mm);
# "inside a target region": the stroke meets region_mask.
import json, numpy as np
from scipy import ndimage as ndi
n = {}; 
for w in ['w%02d' % i for i in range(1, 39)]:
    for im in ('CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior'):
        px = json.load(open(f'data/{w}/{im}.json'))['pixel_size_mm']; t = np.load(f'data/{w}/{im}_target.npz'); m = t['mc_mask'] > 0; reg = t['region_mask'] > 0
        lab, k = ndi.label(m, structure=np.ones((3, 3)))
        if k == 0: continue
        area = ndi.sum(m, lab, np.arange(1, k+1)); inr = ndi.maximum(reg, lab, np.arange(1, k+1)) > 0; d = 2*np.sqrt(area*px*px/np.pi)
        for a, b in zip(d, inr):
            key = ('prior' if 'prior' in im else ('recent, inside target regions' if b else 'recent, outside')); c = n.setdefault(key, [0, 0]); c[0] += 1; c[1] += a < 0.2
for k, (a, b) in n.items(): print(f'{k}: {a} strokes, {b} under 0.2 mm ({b/a:.2f})')
print('all:', sum(a for a, b in n.values()), 'strokes,', sum(b for a, b in n.values()), 'under 0.2 mm')
