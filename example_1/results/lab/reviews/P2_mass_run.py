# P2_mass_run.py : fixed-window amount-of-calcium measures on the lab's 70 matched body pairs and on 10 named places.
# Reads data/wNN/*.npy (+json) and work/r2/k9_size_b2.npy only. Writes /tmp/p2/mass/pairs.npz, named.json.
import json, math, sys, numpy as np
from scipy import ndimage as ndi
OUT = '/tmp/p2/mass/'
LAB = '/lab/'
RS = [0.5, 1.0, 1.5, 2.0, 3.0, 4.0]
RN = [2.0, 3.0, 4.0]
_cache = {}

def img(w, v, e):
    k = (w, v, e)
    if k not in _cache:
        if len(_cache) > 4: _cache.clear()
        a = np.load(f'{LAB}data/w{w:02d}/{v}_{e}.npy', mmap_mode='r')
        px = json.load(open(f'{LAB}data/w{w:02d}/{v}_{e}.json'))['pixel_size_mm']
        _cache[k] = (a, px)
    return _cache[k]

def crop(a, r, c, h):
    r, c = int(round(r)), int(round(c)); H, W = a.shape
    r0, r1, c0, c1 = r-h, r+h+1, c-h, c+h+1
    sub = np.asarray(a[max(r0, 0):min(r1, H), max(c0, 0):min(c1, W)], dtype=np.float64)
    sub = np.pad(sub, ((max(0, -r0), max(0, r1-H)), (max(0, -c0), max(0, c1-W))), mode='edge')
    return sub, r0, c0

def disc_fp(rpx):
    k = int(math.floor(rpx)); y, x = np.mgrid[-k:k+1, -k:k+1]
    return (y*y + x*x) <= rpx*rpx

def working(raw, var):
    return np.log(raw + 1.0) if var == 'L' else raw.copy()

def stats_at(Wk, Gk, D, R, px):
    """D: distance (px) map to centre. Returns dict of measures at radius R (mm)."""
    disc = D <= R/px; ann = (D >= (R+0.5)/px) & (D <= (R+1.5)/px)
    a = Wk[ann]; b = np.median(a); p2 = px*px
    o = {'med': float((Wk[disc]-b).sum()*p2)}
    lo, hi = np.percentile(a, [10, 90]); s = ann & (Wk >= lo) & (Wk <= hi)
    yy, xx = np.nonzero(s); A = np.c_[np.ones(len(yy)), yy, xx]
    coef = np.linalg.lstsq(A, Wk[s], rcond=None)[0]
    yd, xd = np.nonzero(disc)
    o['plane'] = float((Wk[disc] - (coef[0] + coef[1]*yd + coef[2]*xd)).sum()*p2)
    sig = 1.4826*np.median(np.abs(a-b)); e = Wk[disc]-b
    o['thr'] = float(e[e > 2.5*sig].sum()*p2)
    ag = Gk[ann]; bg = np.median(ag); sg = 1.4826*np.median(np.abs(ag-bg)); eg = Gk[disc]-bg
    o['thrG'] = float(eg[eg > 2.5*sg].sum()*p2)
    m = disc & (Gk-bg > 2.5*sg); lab, n = ndi.label(m)
    if n:
        ar = np.bincount(lab.ravel())[1:]*p2; o['ncomp'] = int((ar >= 0.02).sum())
    else: o['ncomp'] = 0
    return o

def tophat_sum(Gk, cy, cx, Rst, px):
    rfp = (Rst+0.3)/px; h = int(math.ceil(Rst/px + 2*rfp + 3))
    iy, ix = int(round(cy)), int(round(cx))
    sub = Gk[iy-h:iy+h+1, ix-h:ix+h+1]
    th = sub - ndi.grey_opening(sub, footprint=disc_fp(rfp))
    y, x = np.mgrid[iy-h:iy+h+1, ix-h:ix+h+1]
    d = np.hypot(y-cy, x-cx)
    return float(th[d <= Rst/px].sum()*px*px)

def measure_pair_exam(w, v, e, r, c, Rst, var):
    a, px = img(w, v, e)
    h = int(math.ceil(13.0/px))
    raw, r0, c0 = crop(a, r, c, h)
    Wk = working(raw, var); Gk = ndi.gaussian_filter(Wk, 1.0)
    ry, rx = r-r0, c-c0
    # re-centre: centroid of positive part of (G - local median) within 1 mm
    hh = int(math.ceil(2.5/px)); iy, ix = int(round(ry)), int(round(rx))
    sub = Gk[iy-hh:iy+hh+1, ix-hh:ix+hh+1]
    size = int(round(1.5/px)) | 1
    med = ndi.median_filter(sub, size=size)
    y, x = np.mgrid[iy-hh:iy+hh+1, ix-hh:ix+hh+1]
    P = np.maximum(sub-med, 0)*(np.hypot(y-ry, x-rx) <= 1.0/px)
    if P.sum() > 0: cy, cx = (P*y).sum()/P.sum(), (P*x).sum()/P.sum()
    else: cy, cx = ry, rx
    yy, xx = np.mgrid[0:Wk.shape[0], 0:Wk.shape[1]]
    D = np.hypot(yy-cy, xx-cx)
    res = {}
    for R in RS + ['star']:
        RR = Rst if R == 'star' else R
        res[R] = stats_at(Wk, Gk, D, RR, px)
    res['tophat'] = tophat_sum(Gk, cy, cx, Rst, px)
    return res, (cy+r0, cx+c0)

def run_pairs():
    X = np.load(LAB+'work/r2/k9_size_b2.npy')
    out = {}
    keys = []
    for var in ('L', 'raw'):
        for i, row in enumerate(X):
            w, v = int(row[0]), ('MLO' if row[1] else 'CC')
            Rst = math.sqrt(max(row[4], row[5])/math.pi) + 0.4
            for e, (r, c) in (('recent', row[10:12]), ('prior', row[12:14])):
                res, ctr = measure_pair_exam(w, v, e, r, c, Rst, var)
                for R, d in res.items():
                    if R == 'tophat':
                        out.setdefault((var, 'tophat', 'star', e), np.zeros(len(X)))[i] = d; continue
                    for q, val in d.items():
                        out.setdefault((var, q, str(R), e), np.zeros(len(X)))[i] = val
                out.setdefault((var, 'ctr', e), np.zeros((len(X), 2)))[i] = ctr
            print(var, i, flush=True)
    np.savez(OUT+'pairs.npz', **{'|'.join(k): v for k, v in out.items()}, Rstar=np.array([math.sqrt(max(r[4], r[5])/math.pi)+0.4 for r in X]))

NAMED = [(9, 'CC', (888, 233), (1101, 345), 'w09 CC missed target; lab rule: unchanged'),
         (8, 'CC', (2801, 1233), (2644, 1156), 'w08 CC missed target; lab rule: old'),
         (34, 'CC', (1767, 1648), (1674, 1689), 'w34 CC lesion CC view; lab rule: old'),
         (34, 'MLO', (2178, 1455), (1804, 1418), 'w34 MLO same lesion, found'),
         (34, 'CC', (2069, 1566), (1712, 1472), 'w34 CC benign rim, control'),
         (34, 'MLO', (2918, 1594), (2595, 1508), 'w34 MLO same rim, control'),
         (17, 'CC', (1878, 1729), (2041, 1723), 'w17 CC lab body 11.8 vs 2.0'),
         (17, 'MLO', (2451, 1573), (2119, 1428), 'w17 MLO lab body 10.6 vs 1.6'),
         (38, 'CC', (1676, 2669), (1810, 2516), 'w38 CC reported benign growth 2.30 vs 1.19'),
         (28, 'CC', (2148, 596), (2064, 548), 'w28 CC lab body 0.63 vs 0.14, inside target')]

def measure_named_exam(w, v, e, r, c, var):
    a, px = img(w, v, e)
    h = int(math.ceil(10.5/px))
    raw, r0, c0 = crop(a, r, c, h)
    Wk = working(raw, var); Gk = ndi.gaussian_filter(Wk, 1.0)
    ry, rx = r-r0, c-c0
    yy, xx = np.mgrid[0:Wk.shape[0], 0:Wk.shape[1]]
    D0 = np.hypot(yy-ry, xx-rx)
    ann = (D0 >= 3.5/px) & (D0 <= 4.5/px); bg = np.median(Gk[ann]); sg = 1.4826*np.median(np.abs(Gk[ann]-bg))
    m = (D0 <= 3.0/px) & (Gk-bg > 2.5*sg); E = (Gk-bg)*m
    if E.sum() > 0: cy, cx = (E*yy).sum()/E.sum(), (E*xx).sum()/E.sum()
    else: cy, cx = ry, rx
    D = np.hypot(yy-cy, xx-cx)
    res = {R: stats_at(Wk, Gk, D, R, px) for R in RN}
    return res, (float(cy+r0), float(cx+c0)), int(m.sum()), float(E.sum()*px*px)

def run_named():
    out = []
    for w, v, pr, pp, note in NAMED:
        d = {'w': w, 'v': v, 'note': note, 'given_recent': pr, 'given_prior': pp}
        for var in ('L', 'raw'):
            for e, (r, c) in (('recent', pr), ('prior', pp)):
                res, ctr, nthr, esum = measure_named_exam(w, v, e, r, c, var)
                d[f'{var}_{e}'] = {'res': {str(k): vv for k, vv in res.items()}, 'ctr': ctr, 'nthr3mm': nthr, 'excess3mm': esum}
        out.append(d); print(note, flush=True)
    json.dump(out, open(OUT+'named.json', 'w'), indent=1)

if __name__ == '__main__':
    which = sys.argv[1] if len(sys.argv) > 1 else 'all'
    if which in ('all', 'pairs'): run_pairs()
    if which in ('all', 'named'): run_named()
