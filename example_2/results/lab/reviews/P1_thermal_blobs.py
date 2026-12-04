"""Tasks 2-3: two-sided scale-space thermal blobs per frame, and per-target measurements.
Scalars: s (palette arc-length, P1_thermal_palette, curve of the frame's palette group) and the lab's tau.
Per frame -> /tmp/revP/thermal/blobs/fXXXX.npz  (blobs_s, blobs_tau: columns y,x,r,sign,z,logresp)
All targets -> /tmp/revP/thermal/targets.pkl  (list of dicts)
Usage: python3 P1_thermal_blobs.py [nproc]"""
import numpy as np, json, sys, os, pickle
from scipy import ndimage as ndi
import scipy.fft as sfft
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from P1_thermal_palette import s_frame, tau, session_of
from P1_panel import match
L = '/lab'; O = '/tmp/revP/thermal'
RADII = np.geomspace(3, 40, 13)          # blob radii, ratio ~1.24
ANN = (1.3, 2.0)                         # surround annulus (units of r), same as the lab
PRE_SIGMA = 1.5
ZMIN = 1.0                               # blobs with |z| below this are not stored

class Conv:
    def __init__(self, shape, pad):
        self.H, self.W = shape; self.pad = pad
        self.fs = (sfft.next_fast_len(self.H + 2 * pad), sfft.next_fast_len(self.W + 2 * pad))
    def fft(self, im):
        return sfft.rfft2(np.pad(im, self.pad, mode='reflect'), s=self.fs)
    def kern(self, fn):
        H, W = self.fs; y = np.fft.fftfreq(H) * H; x = np.fft.fftfreq(W) * W
        Y, X = np.meshgrid(y, x, indexing='ij'); k = fn(np.hypot(Y, X)).astype(float); k /= k.sum()
        return sfft.rfft2(k)
    def corr(self, F, K):
        out = sfft.irfft2(F * K, s=self.fs); p = self.pad
        return out[p:p + self.H, p:p + self.W]

def contrast_maps(img, radii, cv=None):
    if cv is None: cv = Conv(img.shape, int(ANN[1] * max(radii)) + 4)
    F = cv.fft(img); out = []
    for r in radii:
        d = cv.corr(F, cv.kern(lambda rr: rr <= r)); a = cv.corr(F, cv.kern(lambda rr: (rr > ANN[0] * r) & (rr <= ANN[1] * r)))
        out.append(d - a)
    return np.array(out)

def robust_z(C, rng, n=6000):
    """z = (C - median)/(1.4826 MAD), median and MAD over random positions of the frame (per radius)"""
    H, W = C.shape[-2:]; yy = rng.integers(0, H, n); xx = rng.integers(0, W, n)
    v = C[..., yy, xx]; med = np.median(v, -1, keepdims=True); mad = 1.4826 * np.median(np.abs(v - med), -1, keepdims=True)
    return (C - med[..., None]) / np.maximum(mad[..., None], 1e-9)

def blobs(img, rng):
    """scale-normalised LoG extrema (both signs) + contrast z at the extremum's own radius; greedy NMS"""
    im = ndi.gaussian_filter(img, PRE_SIGMA)
    Lg = np.array([-(r / np.sqrt(2)) ** 2 * ndi.gaussian_laplace(im, r / np.sqrt(2), mode='reflect') for r in RADII])
    Z = robust_z(contrast_maps(im, RADII), rng)
    mx = (Lg == ndi.maximum_filter(Lg, size=3, mode='nearest')) & (Lg > 0)
    mn = (Lg == ndi.minimum_filter(Lg, size=3, mode='nearest')) & (Lg < 0)
    rows = []
    for sgn, m in ((1, mx), (-1, mn)):
        k, y, x = np.nonzero(m)
        z = Z[k, y, x]
        ok = (np.sign(z) == sgn) & (np.abs(z) >= ZMIN)
        rows.append(np.column_stack([y[ok], x[ok], RADII[k[ok]], np.full(ok.sum(), sgn), z[ok], Lg[k[ok], y[ok], x[ok]]]))
    B = np.vstack(rows)
    # greedy NMS: drop a blob whose centre is inside 0.8*max(r) of a stronger kept blob of the same sign and radius within x2
    B = B[np.argsort(-np.abs(B[:, 4]))]; keep = np.ones(len(B), bool)
    tree = cKDTree(B[:, :2])
    for i in range(len(B)):
        if not keep[i]: continue
        for j in tree.query_ball_point(B[i, :2], 0.8 * 2 * B[i, 2]):
            if j <= i or not keep[j]: continue
            if B[j, 3] == B[i, 3] and 0.5 <= B[j, 2] / B[i, 2] <= 2 and np.hypot(*(B[j, :2] - B[i, :2])) < 0.8 * max(B[i, 2], B[j, 2]):
                keep[j] = False
    return B[keep], Z

def lab_geometry(img, boxes, rng):
    """lab geometry: disc radius = box half-size, annulus 1.3r-2r, at the box centre (max |z| within r/3 as the lab
    allows), z vs the frame's random positions; rank among local extrema of |z| at that radius (both signs / same sign)"""
    im = img  # lab does not pre-smooth tau for the contrast
    cv = Conv(img.shape, int(ANN[1] * 40) + 4); F = cv.fft(im)
    res = []
    for b in boxes:
        y0, x0, y1, x1 = b; cy, cx = (y0 + y1) / 2, (x0 + x1) / 2; r = max(1.5, ((y1 - y0) + (x1 - x0)) / 4)
        res.append((cy, cx, round(r * 2) / 2))
    out = [None] * len(boxes); cache = {}
    for k, (cy, cx, r) in enumerate(res):
        if r not in cache:
            d = cv.corr(F, cv.kern(lambda rr: rr <= r)); a = cv.corr(F, cv.kern(lambda rr: (rr > ANN[0] * r) & (rr <= ANN[1] * r)))
            Z = robust_z((d - a)[None], rng)[0]
            A = np.abs(Z); w = int(2 * r) | 1
            pk = (A == ndi.maximum_filter(A, w)) & (A >= ZMIN)
            cache[r] = (Z, np.sort(Z[pk]))
        Z, pz = cache[r]; h = max(1, int(round(r / 3)))
        yy, xx = int(round(cy)), int(round(cx))
        win = Z[max(0, yy - h):yy + h + 1, max(0, xx - h):xx + h + 1]; j = np.unravel_index(np.argmax(np.abs(win)), win.shape)
        z = win[j]; dy = max(0, yy - h) + j[0] - cy; dx = max(0, xx - h) + j[1] - cx
        rank_all = 1 + np.sum(np.abs(pz) > abs(z)); rank_same = 1 + np.sum((np.sign(pz) == np.sign(z)) & (np.abs(pz) > abs(z)))
        out[k] = dict(z=z, sign=int(np.sign(z)), rank_same=int(rank_same), rank_scale=int(rank_all), dy=dy, dx=dx, rratio=1.0)
    return out

def target_from_blobs(B, cy, cx, half, Rsearch, maxdist=None):
    d = np.hypot(B[:, 0] - cy, B[:, 1] - cx)
    m = d <= (Rsearch if maxdist is None else maxdist)
    if not m.any(): return dict(z=0.0, sign=0, rank_same=9999, rank_scale=9999, dy=np.nan, dx=np.nan, rratio=np.nan, r=np.nan)
    j = np.where(m)[0][np.argmax(np.abs(B[m, 4]))]; y, x, r, sg, z = B[j, :5]
    same = B[:, 3] == sg; az = np.abs(B[:, 4])
    rank_same = 1 + np.sum(same & (az > abs(z)))
    sc = (B[:, 2] >= r / 2) & (B[:, 2] <= 2 * r)
    rank_scale = 1 + np.sum(sc & (az > abs(z)))
    return dict(z=z, sign=int(sg), rank_same=int(rank_same), rank_scale=int(rank_scale), dy=y - cy, dx=x - cx, rratio=r / half, r=r)

def process(i):
    fid = f'f{i:04d}'; rng = np.random.default_rng(i)
    lw = np.load(f'{L}/data/{fid}/lwir.npy'); t = np.load(f'{L}/data/{fid}/frame_target.npz', allow_pickle=True)
    o = np.load(f'{L}/organiser_runs/round_1/outputs/{fid}.npz')
    boxes = t['boxes']; cls = [str(c) for c in t['classes']]
    _, found, _ = match(boxes, o['mines'], float(o['threshold']))
    ses = session_of(i)
    maps = {'s': s_frame(lw, i), 'tau': tau(lw)}
    hs = np.array([b[2] - b[0] for b in boxes], float); ws = np.array([b[3] - b[1] for b in boxes], float)
    side = np.maximum(hs, ws); at = np.array([c.startswith('at') for c in cls])
    med_at = np.median(side[at]) if at.any() else np.nan
    BB = {}; rows = []
    for nm, img in maps.items():
        B, _ = blobs(img.astype(float), rng); BB[nm] = B
    labg = {nm: lab_geometry(maps[nm].astype(float), boxes, rng) for nm in maps}
    # control: the same box moved to a random place of the frame at least 3 box sides (and 40 px) from every target
    H, W = lw.shape[:2]; ctrl = []
    cyx = np.array([((b[0] + b[2]) / 2, (b[1] + b[3]) / 2) for b in boxes], float)
    for k, b in enumerate(boxes):
        h, w = b[2] - b[0], b[3] - b[1]
        for _ in range(500):
            y0 = rng.integers(10, H - h - 10); x0 = rng.integers(10, W - w - 10)
            c = np.array([y0 + h / 2, x0 + w / 2])
            if np.all(np.hypot(*(cyx - c).T) > max(40, 3 * side[k])): break
        ctrl.append([y0, x0, y0 + h, x0 + w])
    ctrl = np.array(ctrl)
    labc = {nm: lab_geometry(maps[nm].astype(float), ctrl, rng) for nm in maps}
    for k, b in enumerate(boxes):
        cy, cx = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2; half = (hs[k] + ws[k]) / 4
        Rs = 0.75 * max(side[k], 0.5 * med_at if np.isfinite(med_at) else 0)
        row = dict(frame=i, session=ses, k=k, cls=cls[k], found=bool(found[k] >= 0), cy=cy, cx=cx, half=half, side=side[k],
                   med_at=med_at, Rsearch=Rs)
        for nm in maps:
            row[f'{nm}_own'] = target_from_blobs(BB[nm], cy, cx, half, Rs)
            row[f'{nm}_cen'] = target_from_blobs(BB[nm], cy, cx, half, Rs, maxdist=max(1.5, half / 3))
            row[f'{nm}_wide'] = target_from_blobs(BB[nm], cy, cx, half, max(Rs, 12.0))
            row[f'{nm}_lab'] = labg[nm][k]
            ccy, ccx = (ctrl[k, 0] + ctrl[k, 2]) / 2, (ctrl[k, 1] + ctrl[k, 3]) / 2
            row[f'ctrl_{nm}_own'] = target_from_blobs(BB[nm], ccy, ccx, half, Rs)
            row[f'ctrl_{nm}_cen'] = target_from_blobs(BB[nm], ccy, ccx, half, Rs, maxdist=max(1.5, half / 3))
            row[f'ctrl_{nm}_wide'] = target_from_blobs(BB[nm], ccy, ccx, half, max(Rs, 12.0))
            row[f'ctrl_{nm}_lab'] = labc[nm][k]
        rows.append(row)
    os.makedirs(f'{O}/blobs', exist_ok=True)
    np.savez_compressed(f'{O}/blobs/{fid}.npz', blobs_s=BB['s'], blobs_tau=BB['tau'], cols=np.array(['y', 'x', 'r', 'sign', 'z', 'logresp']))
    return rows

if __name__ == '__main__':
    from multiprocessing import Pool
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    frames = [int(a) for a in sys.argv[2:]] or list(range(1, 218))
    with Pool(n) as p: R = p.map(process, frames, chunksize=1)
    rows = [r for rr in R for r in rr]
    pickle.dump(rows, open(f'{O}/targets.pkl' if len(frames) > 50 else f'{O}/targets_test.pkl', 'wb'))
    print(len(rows), 'targets')
