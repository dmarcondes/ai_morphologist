# Reviewer M, round 1. oct5_crop.py: for every image, the detector crop (y0, y1, x0, x1 in the image) with the cropping
# multiple q = 2**N_OCT of the 4-octave operator (16) and of the 5-octave copy (32); lists the images whose crop differs.
import sys, numpy as np
sys.path.insert(0, '/tmp/reviewM/op')
from detect import field, breast_mask, _fit
LAB = '/lab'; IM = ['CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior']
n = 0
for w in [f'w{i:02d}' for i in range(1, 39)]:
    for im in IM:
        a = np.load(f'{LAB}/data/{w}/{im}.npy'); r0, r1, c0, c1 = field(a); a = a[r0:r1, c0:c1].astype(np.float32)
        ys, xs = np.nonzero(breast_mask(a)); cr = {}
        for q in (16, 32):
            y0, y1 = _fit(ys.min(), ys.max()+1, a.shape[0], q); x0, x1 = _fit(xs.min(), xs.max()+1, a.shape[1], q)
            cr[q] = (y0+r0, y1+r0, x0+c0, x1+c0)
        if cr[16] != cr[32]:
            n += 1
            print(w, im, 'q16', cr[16], 'q32', cr[32], 'field', (r0, r1, c0, c1), 'breast', (ys.min()+r0, ys.max()+1+r0, xs.min()+c0, xs.max()+1+c0), flush=True)
print('images with a different crop:', n, 'of', 38*len(IM))
