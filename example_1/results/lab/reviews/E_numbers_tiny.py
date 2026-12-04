# E_numbers_tiny.py (referee E, read-only): count paint strokes < 0.2 mm equivalent diameter inside recent target regions,
# with the same stroke definition as work/scripts/facts.py (8-connected components of mc_mask; inside = touches region_mask).
import sys, json, numpy as np
from scipy import ndimage as ndi
root = sys.argv[1]
tin = tall = rin = 0; npx = []
for i in range(1, 39):
    w = f'w{i:02d}'
    for im in ['CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior']:
        px = json.load(open(f'{root}/data/{w}/{im}.json'))['pixel_size_mm']
        t = np.load(f'{root}/data/{w}/{im}_target.npz')
        lab, n = ndi.label(t['mc_mask'] > 0, structure=np.ones((3, 3)))
        if not n: continue
        ar = ndi.sum(np.ones(lab.shape), lab, range(1, n+1)); d = 2*np.sqrt(ar/np.pi)*px
        tiny = d < 0.2; tall += int(tiny.sum()); npx += list(ar[tiny])
        if 'recent' in im:
            inr = ndi.maximum(t['region_mask'] > 0, lab, range(1, n+1)) > 0
            tin += int((tiny & inr).sum()); rin += int(inr.sum())
print('tiny strokes (<0.2 mm):', tall, '| inside recent target regions:', tin, 'of', rin, '| pixel counts of tiny strokes: min', min(npx), 'max', max(npx))
