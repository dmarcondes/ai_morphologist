"""Reviewer S1, part B: per-target / per-frame measurements of the visible image (illumination phase, cast shadow,
body colour). Writes /tmp/S1/B_raw.pkl ; tables are made by S1_B_report.py.
Angle convention: image coordinates, x = column (right), y = row (down); angle = atan2(dy, dx) in degrees,
0 = right, 90 = down, 180 = left, 270 = up (i.e. clockwise on screen)."""
import sys, pickle, numpy as np
from scipy import ndimage as ndi
from skimage.filters import threshold_otsu
from skimage.color import rgb2lab
D = '/lab'
sys.path.insert(0, f'{D}/reviews'); sys.path.insert(0, f'{D}/operators/final')
import S1_view as V
from model import thermal_scalar

H, W = 512, 640
YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
EXG_LEVELS = (0.06, 0.08, 0.10, 0.12)

def session(i): return 'morning' if i <= 75 else ('noon' if i <= 158 else 'afternoon')

def otsu_eta(a):
    v = a[::2, ::2].ravel(); t = threshold_otsu(v, nbins=256)
    lo = v[v <= t]; hi = v[v > t]; w0 = lo.size / v.size; w1 = 1 - w0
    eta = w0 * w1 * (lo.mean() - hi.mean()) ** 2 / v.var() if lo.size and hi.size else 0.0
    return float(t), float(eta)

def window(cy, cx, R):
    y0, y1 = int(np.floor(cy - R)), int(np.ceil(cy + R)) + 1; x0, x1 = int(np.floor(cx - R)), int(np.ceil(cx + R)) + 1
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float64); dy, dx = yy - cy, xx - cx
    inside = (yy >= 0) & (yy < H) & (xx >= 0) & (xx < W)
    return yy.astype(int), xx.astype(int), dy, dx, inside

def shadow_vector(L, cy, cx, r, rmin=1.0, rmax=1.8, ns=16):
    """first circular harmonic of (median_sector - L_sector)+ ; returns (angle_deg, amplitude, inside_frac) or None"""
    yy, xx, dy, dx, ins = window(cy, cx, rmax * r + 1)
    rho = np.hypot(dy, dx) / r; ann = (rho >= rmin) & (rho <= rmax)
    frac = (ann & ins).sum() / max(ann.sum(), 1)
    if frac < 0.7: return None
    m = ann & ins; phi = np.arctan2(dy[m], dx[m]); vals = L[yy[m], xx[m]]
    k = ((phi + np.pi) / (2 * np.pi) * ns).astype(int) % ns
    cnt = np.bincount(k, minlength=ns); s = np.bincount(k, vals, minlength=ns)
    ok = cnt > 0
    Ls = np.where(ok, s / np.maximum(cnt, 1), np.nan); med = np.nanmedian(Ls)
    d = np.where(ok, np.clip(med - Ls, 0, None), 0.0)
    th = -np.pi + (np.arange(ns) + 0.5) * 2 * np.pi / ns
    Z = (d * np.exp(1j * th)).sum() * 2 / ns
    return float(np.degrees(np.angle(Z)) % 360), float(abs(Z)), float(frac)

def hot_vector(T, cy, cx, r):
    yy, xx, dy, dx, ins = window(cy, cx, 1.5 * r + 1)
    rho = np.hypot(dy, dx) / r; m = (rho <= 1.5) & ins & (rho > 0)
    if m.sum() < 0.7 * ((rho <= 1.5) & (rho > 0)).sum(): return None
    v = T[yy[m], xx[m]]; v = v - v.mean()
    Z = (v * np.exp(1j * np.arctan2(dy[m], dx[m]))).sum() / m.sum()
    return float(np.degrees(np.angle(Z)) % 360), float(abs(Z))

def pct(sorted_arr, v): return float(np.searchsorted(sorted_arr, v) / sorted_arr.size * 100)

def lab(c): return rgb2lab(np.asarray(c, np.float64).reshape(1, 1, 3) / 255.0).ravel()

frames, targets, fas = [], [], []
for i in (range(1, 218) if __name__ == '__main__' else []):
    fid = 'f%04d' % i; ses = session(i)
    rgb, lw, boxes, cls, mines, thr = V.load(fid)
    found, ans, used = V.match(boxes, mines, thr)
    f = rgb.astype(np.float32); R, G, B = f[..., 0], f[..., 1], f[..., 2]
    L = (R + G + B) / 3; bch = B / (R + G + B + 1)
    Ls = ndi.gaussian_filter(L, 2); bs = ndi.gaussian_filter(bch, 2)
    tb, eb = otsu_eta(bs); tL, eL = otsu_eta(Ls)
    shadow = (bs > tb) & (Ls < tL)
    gm = np.hypot(ndi.gaussian_filter(L, 1, order=(1, 0)), ndi.gaussian_filter(L, 1, order=(0, 1)))
    lL = np.log(L + 8); gml = np.hypot(ndi.gaussian_filter(lL, 1, order=(1, 0)), ndi.gaussian_filter(lL, 1, order=(0, 1)))
    gs_all = np.sort(gm.ravel()); gs_sh = np.sort(gm[shadow]); gs_su = np.sort(gm[~shadow]); gsl = np.sort(gml.ravel())
    med = np.median(L); rstd = 1.4826 * np.median(np.abs(L - med))
    T = thermal_scalar(lw)
    # green vegetation, excluding target neighbourhoods (boxes dilated by their own half-size)
    exg = (2 * G - R - B) / (R + G + B + 1)
    vegbase = (G >= R + 6) & (G >= B + 6) & (R + G + B >= 120)  # green the largest channel, not near-black
    excl = np.zeros((H, W), bool)
    for (y0, x0, y1, x1) in boxes:
        h = max(y1 - y0, x1 - x0) // 2 + 2
        excl[max(0, y0 - h):y1 + h + 1, max(0, x0 - h):x1 + h + 1] = True
    green = {}
    for lev in EXG_LEVELS:
        m = (exg > lev) & vegbase & ~excl; n = int(m.sum())
        green[lev] = (n, lab(np.median(rgb[m], 0)) if n >= 50 else None)
    fr = dict(fid=fid, i=i, ses=ses, eta_b=eb, eta_L=eL, t_b=tb, t_L=tL, shadow_share=float(shadow.mean()),
              rstdL=float(rstd), medL=float(med), exg_q=np.percentile(exg[~excl], [50, 90, 99, 99.9]), green=green,
              ground_lab=lab(np.median(rgb.reshape(-1, 3), 0)))
    frames.append(fr)
    for k, ((y0, x0, y1, x1), c) in enumerate(zip(boxes, cls)):
        cy, cx = (y0 + y1) / 2, (x0 + x1) / 2; r = 0.5 * np.sqrt((y1 - y0 + 1) * (x1 - x0 + 1))
        t = dict(fid=fid, i=i, ses=ses, k=k, cls=c, cy=cy, cx=cx, r=float(r), found=bool(found[k]))
        yy, xx, dy, dx, ins = window(cy, cx, 3 * r + 1); rho = np.hypot(dy, dx) / r
        a = (rho >= 1) & (rho <= 2) & ins
        t['shadow_ann'] = float(shadow[yy[a], xx[a]].mean())
        ring = (rho >= 0.8) & (rho <= 1.2) & ins
        g = float(gm[yy[ring], xx[ring]].mean()); t['rim_g'] = g
        t['rim_pct_all'] = pct(gs_all, g)
        t['rim_pct_sh'] = pct(gs_sh, g) if gs_sh.size > 100 else np.nan
        t['rim_pct_su'] = pct(gs_su, g) if gs_su.size > 100 else np.nan
        t['rim_pct_log'] = pct(gsl, float(gml[yy[ring], xx[ring]].mean()))
        sv = shadow_vector(L, cy, cx, r)
        t['sh_ang'], t['sh_amp'] = (sv[0], sv[1] / rstd) if sv else (np.nan, np.nan)
        hv = hot_vector(T, cy, cx, r)
        t['hot_ang'], t['hot_amp'] = hv if hv else (np.nan, np.nan)
        body = (rho <= 0.6) & ins; grd = (rho >= 1.5) & (rho <= 3) & ins
        cb = np.median(rgb[yy[body], xx[body]], 0); cg = np.median(rgb[yy[grd], xx[grd]], 0)
        t['rgb_body'] = cb; t['rgb_grd'] = cg; t['lab_body'] = lab(cb); t['lab_grd'] = lab(cg)
        targets.append(t)
    for (y, x, s) in ans[~used]:
        best = None
        for r in (4, 7, 11):
            sv = shadow_vector(L, y, x, r)
            if sv and (best is None or sv[1] > best[1]): best = (sv[0], sv[1], r)
        fas.append(dict(fid=fid, i=i, ses=ses, y=float(y), x=float(x), score=float(s),
                        sh_ang=best[0] if best else np.nan, sh_amp=best[1] / rstd if best else np.nan,
                        r=best[2] if best else 0))
    print(fid, ses, 'eta_b %.2f eta_L %.2f' % (eb, eL), 'shadow %.2f' % shadow.mean(), file=sys.stderr)
if __name__ == '__main__':
    pickle.dump(dict(frames=frames, targets=targets, fas=fas), open('/tmp/S1/B_raw.pkl', 'wb'))
