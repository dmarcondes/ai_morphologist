# P2_mass_th.py : Q4-style white top-hat sums at FIXED radii (no dependence on the lab's extents), at the centres already found by
# P2_mass_run.py.  usage: P2_mass_th.py pairs  -> /tmp/p2/mass/th_pairs.npz ; P2_mass_th.py named -> /tmp/p2/mass/th_named.json
import sys, json, math, numpy as np
from scipy import ndimage as ndi
sys.path.insert(0, '/lab/reviews')
import P2_mass_run as PR
from P2_mass_run import img, crop, working, NAMED, OUT, LAB

def _morph_disc(a, rpx, f1d, padval):
    # exact flat-disc erosion/dilation (same footprint as PR.disc_fp) as min/max over rows of 1-D running min/max
    k = int(math.floor(rpx)); H, W = a.shape
    P = np.pad(a, k, mode='constant', constant_values=padval); out = None
    for dy in range(-k, k+1):
        hw = int(math.floor(math.sqrt(max(rpx*rpx - dy*dy, 0)) + 1e-9))
        m = f1d(P, size=2*hw+1, axis=1, mode='constant', cval=padval)[k+dy:k+dy+H, k:k+W]
        out = m if out is None else (np.minimum(out, m) if f1d is ndi.minimum_filter1d else np.maximum(out, m))
    return out

def grey_opening_disc(a, rpx):
    # scipy's grey_opening uses mode='reflect'; emulate by padding reflectively then cropping
    k = int(math.floor(rpx)); P = np.pad(a, 2*k, mode='symmetric')
    e = _morph_disc(P, rpx, ndi.minimum_filter1d, np.inf)
    d = _morph_disc(e, rpx, ndi.maximum_filter1d, -np.inf)
    return d[2*k:-2*k, 2*k:-2*k]

def tophat_sum(Gk, cy, cx, Rst, px):
    rfp = (Rst+0.3)/px; h = int(math.ceil(Rst/px + 2*rfp + 3))
    iy, ix = int(round(cy)), int(round(cx))
    sub = Gk[iy-h:iy+h+1, ix-h:ix+h+1]
    th = sub - grey_opening_disc(sub, rfp)
    y, x = np.mgrid[iy-h:iy+h+1, ix-h:ix+h+1]
    return float(th[np.hypot(y-cy, x-cx) <= Rst/px].sum()*px*px)

if sys.argv[1] == 'test':
    rng = np.random.default_rng(0); a = ndi.gaussian_filter(rng.random((120, 140)), 1)
    for r in (3.7, 8.2, 14.5):
        print(r, np.abs(grey_opening_disc(a, r) - ndi.grey_opening(a, footprint=PR.disc_fp(r))).max())
    X = np.load(LAB+'work/r2/k9_size_b2.npy'); Z = np.load(OUT+'pairs.npz')
    for i in (0, 44):
        row = X[i]; cy, cx = Z['raw|ctr|recent'][i]; R = float(Z['Rstar'][i]); a_, px = img(int(row[0]), 'MLO' if row[1] else 'CC', 'recent')
        h = int(math.ceil((R + 2*(R+0.3) + 1.0)/px)) + 4; raw, r0, c0 = crop(a_, cy, cx, h)
        G = ndi.gaussian_filter(working(raw, 'raw'), 1.0)
        print(i, tophat_sum(G, cy-r0, cx-c0, R, px), Z['raw|tophat|star|recent'][i])
    sys.exit()

def th_at(w, v, e, cy, cx, var, R):
    a, px = img(w, v, e)
    h = int(math.ceil((R + 2*(R+0.3) + 1.0)/px)) + 4
    raw, r0, c0 = crop(a, cy, cx, h)
    G = ndi.gaussian_filter(working(raw, var), 1.0)
    return tophat_sum(G, cy-r0, cx-c0, R, px)

if sys.argv[1] == 'pairs':
    X = np.load(LAB+'work/r2/k9_size_b2.npy'); Z = np.load(OUT+'pairs.npz'); out = {}
    jobs = [(var, R) for var in ('raw', 'L') for R in (0.5, 1.0, 1.5, 2.0, 3.0, 4.0)]
    for var, R in jobs:
        for e in ('recent', 'prior'):
            C = Z[f'{var}|ctr|{e}']; v = np.zeros(len(X))
            for i, row in enumerate(X):
                v[i] = th_at(int(row[0]), 'MLO' if row[1] else 'CC', e, C[i, 0], C[i, 1], var, R)
            out[f'{var}|tophat|{R}|{e}'] = v
        print(var, R, flush=True)
        np.savez(OUT+'th_pairs.npz', **out)
else:
    N = json.load(open(OUT+'named.json'))
    for d in N:
        for var in ('raw', 'L'):
            for e in ('recent', 'prior'):
                cy, cx = d[f'{var}_{e}']['ctr']
                d[f'{var}_{e}']['tophat'] = {str(R): th_at(d['w'], d['v'], e, cy, cx, var, R) for R in (2.0, 3.0, 4.0)}
        print(d['note'], flush=True)
        json.dump(N, open(OUT+'th_named.json', 'w'), indent=1)
