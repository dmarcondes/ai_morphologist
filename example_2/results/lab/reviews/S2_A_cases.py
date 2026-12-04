"""S2_A_cases.py: case table (registered frame x site in view, centre >= 0.5 AT inside) with image measurements
at the predicted centre, identical for boxed and unboxed cases. Output: /tmp/S2/A/cases.tsv
Measurements use normalized convolution maps (zero outside the frame excluded) sampled at the rounded centre."""
import os, sys, json
import numpy as np
from multiprocessing import Pool
from scipy.signal import fftconvolve
from skimage.color import rgb2lab
from skimage.filters import threshold_otsu

LAB = '/lab'
sys.path.insert(0, f'{LAB}/work/r2/layout')
import layout_tools as lt  # noqa
OUT = '/tmp/S2/A'
os.makedirs(OUT, exist_ok=True)
H, W = 512, 640


def kern(r0, r1):
    R = int(np.ceil(r1)) + 1
    yy, xx = np.mgrid[-R:R + 1, -R:R + 1]
    d = np.hypot(yy, xx)
    return ((d >= r0) & (d <= r1)).astype(float)


def nconv(img, k, ones_c):
    return fftconvolve(img, k, mode='same') / np.maximum(ones_c, 1e-9)


def tau_of(lw):
    lw = lw.astype(float)
    grey = (lw.max(2) - lw.min(2)).max() <= 4
    if grey:
        return lw.mean(2), True
    R, G, B = lw[..., 0], lw[..., 1], lw[..., 2]
    return R + G + B * np.clip((G - 160) / 60, 0, 1), False


def frame_cases(fid):
    if not lt.registered(fid):
        return []
    L = lt.load()
    sess = L['frames'][fid]['sess']
    A = lt.frame_at_size(fid)
    views = lt.sites_in_view(fid, margin=0.5 * A)
    if not views:
        return []
    rgb = np.load(f'{LAB}/data/{fid}/rgb.npy').astype(float)
    lw = np.load(f'{LAB}/data/{fid}/lwir.npy')
    lab = rgb2lab(rgb / 255.0)
    tau, grey = tau_of(lw)
    chrom_b = rgb[..., 2] / np.maximum(rgb.sum(2), 1)
    thr = threshold_otsu(chrom_b)
    shadow = (chrom_b > thr).astype(float)
    ones = np.ones((H, W))
    op = np.load(f'{LAB}/organiser_runs/round_2/outputs/{fid}.npz')['mines']
    rng = np.random.default_rng(int(fid[1:]))
    ry = rng.integers(0, H, 2000); rx = rng.integers(0, W, 2000)
    cache = {}
    rows = []
    for v in views:
        es = v['exp_size']; r = round(es / 2 * 4) / 4  # r rounded to 0.25 px for map reuse
        if r not in cache:
            kd, ka, k2 = kern(0, r), kern(1.5 * r, 2.5 * r), kern(0, 2 * r)
            od, oa, o2 = (fftconvolve(ones, k, mode='same') for k in (kd, ka, k2))
            m = {}
            m['Ld'] = [nconv(lab[..., c], kd, od) for c in range(3)]
            m['La'] = [nconv(lab[..., c], ka, oa) for c in range(3)]
            m['L2a'] = nconv(lab[..., 0] ** 2, ka, oa)
            m['tz'] = nconv(tau, kd, od) - nconv(tau, ka, oa)
            m['sh'] = nconv(shadow, k2, o2)
            nul = m['tz'][ry, rx]
            m['mad'] = 1.4826 * np.median(np.abs(nul - np.median(nul)))
            cache[r] = m
        m = cache[r]
        y, x = v['y'], v['x']
        iy, ix = int(np.clip(round(y), 0, H - 1)), int(np.clip(round(x), 0, W - 1))
        d = [m['Ld'][c][iy, ix] - m['La'][c][iy, ix] for c in range(3)]
        dE = float(np.sqrt(sum(q * q for q in d)))
        sd = float(np.sqrt(max(m['L2a'][iy, ix] - m['La'][0][iy, ix] ** 2, 0)))
        mad = m['mad'] if m['mad'] > 0 else np.nan
        zth = m['tz'][iy, ix] / mad
        best = zth
        for dy in range(-6, 7, 2):
            for dx in range(-6, 7, 2):
                jy, jx = iy + dy, ix + dx
                if 0 <= jy < H and 0 <= jx < W:
                    z = m['tz'][jy, jx] / mad
                    if abs(z) > abs(best):
                        best = z
        rad = max(4.0, 0.6 * es)
        if len(op):
            dd = np.hypot(op[:, 0] - y, op[:, 1] - x)
            sel = op[dd <= rad, 2]
            ops = float(sel.max()) if len(sel) else -99.0
        else:
            ops = -99.0
        bd = min(y + 0.5, x + 0.5, H - 0.5 - y, W - 0.5 - x)
        rows.append(dict(frame=fid, session=sess, site=v['label'], cls=v['cls'], boxed=int(v['boxed']),
                         exp_size=es, at_size=A, y=y, x=x, border=bd, n_boxed=v['n_boxed'], n_view=v['n_view'],
                         op_score=ops, dE=dE, dL=d[0], sd_bg=sd, dE_sd=dE / max(sd, 1e-6), zth=zth, zth_best=best,
                         shadow_share=float(m['sh'][iy, ix]), Lmean=float(m['Ld'][0][iy, ix]), lwir_grey=int(grey),
                         otsu_b=float(thr)))
    return rows


KEYS = ['frame', 'session', 'site', 'cls', 'boxed', 'exp_size', 'at_size', 'y', 'x', 'border', 'n_boxed', 'n_view',
        'op_score', 'dE', 'dL', 'sd_bg', 'dE_sd', 'zth', 'zth_best', 'shadow_share', 'Lmean', 'lwir_grey', 'otsu_b']

if __name__ == '__main__':
    fids = [f'f{i:04d}' for i in range(1, 218)]
    with Pool(4) as p:
        res = p.map(frame_cases, fids)
    rows = [r for rr in res for r in rr]
    with open(f'{OUT}/cases.tsv', 'w') as fh:
        fh.write('\t'.join(KEYS) + '\n')
        for r in rows:
            fh.write('\t'.join(f'{r[k]:.3f}' if isinstance(r[k], float) else str(r[k]) for k in KEYS) + '\n')
    print(len(rows), 'cases;', sum(r['boxed'] for r in rows), 'boxed')
