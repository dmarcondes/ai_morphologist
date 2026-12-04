"""Recompute parallel pairs (lumen rule) from the saved sparse maps, without the image's other steps,
and update Lpair / npaired_px in /tmp/p2/vessel/rows and pr / Lp in /tmp/p2/vessel/maps.
Usage: python reviews/P2_vessel_repair.py SHARD NSHARD"""
import sys, os, json, glob, warnings
warnings.filterwarnings('ignore')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy import ndimage as ndi
import P2_vessel_lib as V
OUT = '/tmp/p2/vessel'
shard, nshard = int(sys.argv[1]), int(sys.argv[2])
for n, f in enumerate(sorted(glob.glob(f'{OUT}/rows/*.json'))):
    if n % nshard != shard: continue
    d = json.load(open(f))
    if d['image'].get('pair_rule') == 'lumen': continue
    w, im = d['image']['w'], d['image']['im']
    m = dict(np.load(f'{OUT}/maps/{w}_{im}.npz'))
    H, W = m['shape']; idx = m['idx']
    px = json.load(open(f'{V.D}/{w}/{im}.json'))['pixel_size_mm']
    B = np.zeros(H * W, bool); B[idx] = True; B = B.reshape(H, W)
    L = np.zeros(H * W, np.float32); L[idx] = m['L']; L = L.reshape(H, W)
    th = np.zeros(H * W, np.float32); th[idx] = m['th']; th = th.reshape(H, W)
    pr, sep, Lp = V.pairs(L, th, px, B=B)
    o = np.load(f'{V.O}/{w}/{im}.npz'); t = np.load(f'{V.D}/{w}/{im}_target.npz')
    rl = o['region_labels']; tlab, _ = ndi.label(t['region_mask'])
    for r in d['rows']:
        M = (rl == r['label']) if r['unit'] == 'op' else (tlab == r['label'])
        ys, xs = np.nonzero(M); mg = int(round(5.0 / px))
        y0, y1 = max(0, ys.min() - mg), min(H, ys.max() + mg + 1); x0, x1 = max(0, xs.min() - mg), min(W, xs.max() + mg + 1)
        Md = ndi.distance_transform_edt(~M[y0:y1, x0:x1]) * px <= 2.0
        r['Lpair_old'] = r['Lpair']
        r['Lpair'] = round(float(Lp[y0:y1, x0:x1][Md].max()), 2)
        r['npaired_px'] = int(pr[y0:y1, x0:x1][Md].sum())
    I = np.load(f'{V.D}/{w}/{im}.npy'); br = ndi.binary_erosion(I > 0, iterations=int(round(1.0 / px))); del I
    d['image']['pair_frac_old'] = d['image']['pair_frac']
    d['image']['pair_frac'] = float(pr[br].mean()); d['image']['Lp5'] = float((Lp[br] >= 5).mean()); d['image']['pair_rule'] = 'lumen'
    m['pr'] = pr.ravel()[idx]; m['Lp'] = Lp.ravel()[idx].astype(np.float16)
    np.savez_compressed(f'{OUT}/maps/{w}_{im}.npz', **m)
    json.dump(d, open(f, 'w'), default=float)
    print(w, im, flush=True)
