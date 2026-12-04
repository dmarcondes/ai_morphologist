"""How common are long lines / paired runs at random places?  For each recent image, 300 random
discs (radius 4 mm + 2 mm dilation = 6 mm, the size of a typical operator region) centred in the
breast (>= 6 mm inside); Lmax and Lpair in each, from the saved sparse maps.
Also, for every unit, the fraction of its own image's random discs with Lmax (Lpair) >= the unit's.
Usage: python reviews/P2_vessel_null.py [OUTDIR]"""
import sys, os, json, glob
import numpy as np
from scipy import ndimage as ndi
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/p2/vessel'
D = 'data'
rng = np.random.default_rng(0)
res = {}
for f in sorted(glob.glob(f'{OUT}/maps/*_recent.npz')):
    w, im = os.path.basename(f)[:-4].split('_', 1)
    m = np.load(f); H, W = m['shape']; idx = m['idx']
    px = json.load(open(f'{D}/{w}/{im}.json'))['pixel_size_mm']
    I = np.load(f'{D}/{w}/{im}.npy'); br = I > 0; del I
    inner = ndi.binary_erosion(br[::8, ::8], iterations=int(np.ceil(6 / px / 8)))
    cy, cx = np.nonzero(inner); k = rng.choice(len(cy), size=min(300, len(cy)), replace=False)
    cy = cy[k] * 8 + 4; cx = cx[k] * 8 + 4
    yy, xx = np.divmod(idx, W); L = m['L'].astype(float); Lp = m['Lp'].astype(float)
    r = 6.0 / px
    lm = []; lpm = []
    for y, x in zip(cy, cx):
        s = (yy - y) ** 2 + (xx - x) ** 2 <= r * r
        lm.append(L[s].max() if s.any() else 0.0); lpm.append(Lp[s].max() if s.any() else 0.0)
    res[f'{w}_{im}'] = dict(Lmax=lm, Lpair=lpm)
    print(w, im, np.median(lm), np.mean(np.array(lm) >= 12), flush=True)
json.dump(res, open(f'{OUT}/null_discs.json', 'w'))
