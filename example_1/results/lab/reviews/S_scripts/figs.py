"""Case figures (3x2 panels), overviews and index.csv for the reviewer. Reads /tmp/revS/cases.json (match.py).
Writes only under /tmp/revS/fig. Lab directory is read-only."""
import sys, os, json, csv
sys.dont_write_bytecode = True
import numpy as np
from scipy import ndimage as ndi
from scipy.signal import fftconvolve
from PIL import Image, ImageDraw, ImageFont
sys.path.append('/lab/operators/final')   # appended: operator.py would shadow stdlib
import detect, temporal

LAB = '/lab'
OUT = '/tmp/revS/fig'
N = 512
FONT = ImageFont.load_default(size=11)
GREEN, RED, CYAN, YEL, ORA, WHITE, MAG = (0, 255, 0), (255, 40, 40), (0, 255, 255), (255, 255, 0), (255, 140, 0), (255, 255, 255), (255, 0, 255)


# ---------------------------------------------------------------- data
def load(w, view, rnd):
    a = np.load(f'{LAB}/data/{w}/{view}_{rnd}.npy')
    px = json.load(open(f'{LAB}/data/{w}/{view}_{rnd}.json'))['pixel_size_mm']
    t = np.load(f'{LAB}/data/{w}/{view}_{rnd}_target.npz')
    o = np.load(f'{LAB}/organiser_runs/round_1/outputs/{w}/{view}_{rnd}.npz')
    d = dict(a=a, px=px, paint=t['mc_mask'], tmask=t['region_mask'], mc=o['mc'], mthr=float(o['mc_threshold']),
             lab=o['region_labels'], rsc=o['region_scores'], rthr=float(o['region_threshold']))
    keep = [k for k in range(1, len(d['rsc'])+1) if d['rsc'][k-1] >= d['rthr']]
    d['amask'] = np.isin(d['lab'], keep) if keep else np.zeros(a.shape, bool)
    d.update(geometry(a, px))
    # smoothed (sigma 1 mm), 4x block-mean downsampled image for registration
    a4 = block(a.astype(np.float32), 4)
    d['a4'] = ndi.gaussian_filter(a4, 1.0/(4*px))
    return d


def block(a, f):
    H, W = a.shape[0]//f*f, a.shape[1]//f*f
    return a[:H, :W].reshape(H//f, f, W//f, f).mean((1, 3))


def geometry(a, px):
    """geo exactly as detect.grains builds it (k = 0), breast mask in full-image coordinates, nipple (pixels), side."""
    r0, r1, c0, c1 = detect.field(a)
    ac = a[r0:r1, c0:c1].astype(np.float32)
    m = detect.breast_mask(ac)
    ys, xs = np.nonzero(m)
    y0, y1 = detect._fit(ys.min(), ys.max()+1, ac.shape[0], 16); x0, x1 = detect._fit(xs.min(), xs.max()+1, ac.shape[1], 16)
    mm = m[y0:y1, x0:x1]
    dsk = ndi.distance_transform_edt(np.pad(mm, 1, mode='edge'))[1:-1, 1:-1]*px
    geo = dict(off=(r0+y0, c0+x0), q=detect.GRID*px, d=dsk[detect.GRID//2::detect.GRID, detect.GRID//2::detect.GRID].astype(np.float32))
    full = np.zeros(a.shape, bool); full[r0:r1, c0:c1] = m
    nip, side = temporal.nipple(geo['d'] > 0, geo['q'])
    nip_pix = nip/px+np.array(geo['off'], float)-0.5
    return dict(geo=geo, breast=full, nip_mm=nip, side=side, nip_pix=nip_pix)


def to_frame(d, cy, cx):
    return ((np.array([cy, cx])-np.array(d['geo']['off'], float)+0.5)*d['px']-d['nip_mm'])*np.array([1.0, d['side']])


def from_frame(d, p):
    return (np.asarray(p)*np.array([1.0, d['side']])+d['nip_mm'])/d['px']+np.array(d['geo']['off'], float)-0.5


# ---------------------------------------------------------------- resampling (in mm)
def grid(cy, cx, S, px, n=N, flip=1):
    """source pixel coordinates of an n x n output covering S x S mm centred on (cy, cx). flip=-1 mirrors x."""
    o = ((np.arange(n)+0.5)*S/n-S/2)/px
    Y = cy+o[:, None]+0*o[None, :]
    X = cx+flip*o[None, :]+0*o[:, None]
    return Y, X


def sample(img, Y, X, order):
    """map_coordinates on a local crop (fast spline prefilter), black outside the image; returns values, valid."""
    m = 4
    ya, yb = int(np.floor(Y.min()))-m, int(np.ceil(Y.max()))+m+1
    xa, xb = int(np.floor(X.min()))-m, int(np.ceil(X.max()))+m+1
    crop = np.zeros((yb-ya, xb-xa), np.float32)
    sy0, sy1, sx0, sx1 = max(ya, 0), min(yb, img.shape[0]), max(xa, 0), min(xb, img.shape[1])
    if sy1 > sy0 and sx1 > sx0:
        crop[sy0-ya:sy1-ya, sx0-xa:sx1-xa] = img[sy0:sy1, sx0:sx1]
    v = ndi.map_coordinates(crop, [Y-ya, X-xa], order=order, mode='constant', cval=0.0, prefilter=order > 1)
    valid = (Y >= -0.5) & (Y <= img.shape[0]-0.5) & (X >= -0.5) & (X <= img.shape[1]-0.5)
    return np.where(valid, v, 0.0), valid


def window(v, lo, hi, minw=0):
    if hi-lo < minw:
        c = (hi+lo)/2; lo, hi = c-minw/2, c+minw/2
    return np.clip((v-lo)/max(hi-lo, 1e-6)*255, 0, 255).astype(np.uint8), lo, hi


def outline(m):
    return m & ~ndi.binary_erosion(m, border_value=1)   # panel border is not an outline


def to_out(yx, cy, cx, S, px, n=N, flip=1):
    """image pixel (y, x) -> output pixel (row, col) of the panel."""
    r = ((yx[:, 0]-cy)*px+S/2)/(S/n)-0.5
    c = (flip*(yx[:, 1]-cx)*px+S/2)/(S/n)-0.5
    return r, c


def panel(d, cy, cx, S, order, pct, minw=0, ref_mask=False, flip=1):
    Y, X = grid(cy, cx, S, d['px'], flip=flip)
    v, valid = sample(d['a'], Y, X, order)
    if ref_mask:
        br, _ = sample(d['breast'].astype(np.float32), Y, X, 0)
        sel = valid & (br > 0.5)
        if sel.sum() < 200: sel = valid
    else:
        sel = valid
    lo, hi = np.percentile(v[sel], pct) if sel.any() else (0, 4095)
    g, lo, hi = window(v, lo, hi, minw)
    g[~valid] = 0
    return np.stack([g]*3, -1), (Y, X)


def overlay(rgb, d, YX, cy, cx, S, flip=1, target=True, answer=True, paint=True, mc_r=0, dots=False):
    Y, X = YX
    for on, key, col in ((target, 'tmask', GREEN), (answer, 'amask', RED), (paint, 'paint', CYAN)):
        if not on: continue
        m, _ = sample(d[key].astype(np.float32), Y, X, 0)
        rgb[outline(m > 0.5)] = col
    im = Image.fromarray(rgb); dr = ImageDraw.Draw(im)
    mc = d['mc']
    if len(mc):
        r, c = to_out(mc[:, :2], cy, cx, S, d['px'], flip=flip)
        ins = (r > -10) & (r < N+10) & (c > -10) & (c < N+10)
        if dots:
            for i in np.nonzero(ins & (mc[:, 2] >= -3) & (mc[:, 2] < d['mthr']))[0]:
                dr.ellipse([c[i]-1.6, r[i]-1.6, c[i]+1.6, r[i]+1.6], fill=ORA)
        if mc_r:
            for i in np.nonzero(ins & (mc[:, 2] >= d['mthr']))[0]:
                dr.ellipse([c[i]-mc_r, r[i]-mc_r, c[i]+mc_r, r[i]+mc_r], outline=YEL, width=1)
    return np.asarray(im).copy()


def label(im, text):
    dr = ImageDraw.Draw(im)
    dr.text((3, 2), text, fill=WHITE, font=FONT, stroke_width=1, stroke_fill=(0, 0, 0))


# ---------------------------------------------------------------- registration
def register(dr, dp, cy, cx, flip):
    """map (cy, cx) of the recent to the prior through the nipple frame, refine by NCC of the smoothed 4x-downsampled
    24 mm patch within +-15 mm. Returns mapped (y, x), refined (y, x) prior pixels, ncc, shift (dy, dx) mm."""
    mapped = from_frame(dp, to_frame(dr, cy, cx))
    q = 4*dr['px']; n = int(round(24/q)); M = int(round(15/q))
    o = (np.arange(n)-(n-1)/2)*q
    # template from the recent (coordinates in the a4 grid: orig = 4k + 1.5)
    Yt = (cy+o[:, None]/dr['px']-1.5)/4+0*o[None, :]; Xt = (cx+o[None, :]/dr['px']-1.5)/4+0*o[:, None]
    T, vT = sample(dr['a4'], Yt, Xt, 1)
    oo = (np.arange(n+2*M)-(n+2*M-1)/2)*q
    Ys = (mapped[0]+oo[:, None]/dp['px']-1.5)/4+0*oo[None, :]
    Xs = (mapped[1]+flip*oo[None, :]/dp['px']-1.5)/4+0*oo[:, None]
    Sg, vS = sample(dp['a4'], Ys, Xs, 1)
    Sg = Sg-Sg.mean()                      # reduces cancellation in the variance (template is zero-mean)
    T0 = T-T.mean(); nT = np.sqrt((T0**2).sum())
    num = fftconvolve(Sg, T0[::-1, ::-1], mode='valid')
    ones = np.ones((n, n))
    s1 = fftconvolve(Sg, ones, mode='valid'); s2 = fftconvolve(Sg**2, ones, mode='valid')
    fv = fftconvolve(vS.astype(float), ones, mode='valid')/(n*n)
    varS = s2-s1**2/(n*n)
    ok = (fv >= min(0.95, vT.mean())-0.02) & (varS > (0.05*nT)**2)   # inside the prior image (as much as the template is), not flat
    ncc = np.where(ok, num/(np.sqrt(np.maximum(varS, 1e-9))*max(nT, 1e-9)), -1.0)
    sh = (np.arange(2*M+1)-M)*q            # candidate centres must lie in the prior breast (not air / skin-line jumps)
    Yc = mapped[0]+sh[:, None]/dp['px']+0*sh[None, :]; Xc = mapped[1]+flip*sh[None, :]/dp['px']+0*sh[:, None]
    inb, _ = sample(dp['breast'].astype(np.float32), Yc, Xc, 0)
    ok &= inb > 0.5
    if not ok.any():                     # no usable position: keep the frame mapping, NCC undefined
        return mapped, mapped, float('nan'), (0.0, 0.0)
    iy, ix = np.unravel_index(np.argmax(ncc), ncc.shape)
    dy, dx = (iy-M)*q, (ix-M)*q        # mm, in the (possibly mirrored) display frame of the recent
    refined = mapped+np.array([dy, flip*dx])/dp['px']
    return mapped, refined, float(ncc[iy, ix]), (float(dy), float(dx))


# ---------------------------------------------------------------- figures
def case_figure(c, dr, dp):
    cy, cx = c['cy'], c['cx']
    flip = 1 if dr['side'] == dp['side'] else -1
    mapped, (py, pxx), ncc, (sdy, sdx) = register(dr, dp, cy, cx, flip)
    canvas = Image.new('RGB', (3*N, 2*N), (0, 0, 0))
    sc = f" s={c['score']:.2f}" if c['score'] is not None else ''
    # (a)
    rgb, YX = panel(dr, cy, cx, 40, 1, (1, 99.8), ref_mask=True)
    rgb = overlay(rgb, dr, YX, cy, cx, 40, mc_r=4)
    im = Image.fromarray(rgb); h = 12/40*N/2
    ImageDraw.Draw(im).rectangle([N/2-h, N/2-h, N/2+h, N/2+h], outline=WHITE)
    label(im, f"a {c['kind']} {c['woman']} {c['view']} recent 40mm{sc}"); canvas.paste(im, (0, 0))
    # (b) clean 12 mm
    rgb, YX = panel(dr, cy, cx, 12, 3, (0.5, 99.95), minw=150)
    im = Image.fromarray(rgb.copy()); label(im, 'b recent 12mm'); canvas.paste(im, (N, 0))
    # (c) overlay 12 mm
    rgb = overlay(rgb, dr, YX, cy, cx, 12, mc_r=7, dots=True)
    im = Image.fromarray(rgb); label(im, f"c 12mm overlay thr={dr['mthr']:.2f}"); canvas.paste(im, (2*N, 0))
    # (d) clean 24 mm
    rgb, _ = panel(dr, cy, cx, 24, 3, (0.5, 99.9))
    im = Image.fromarray(rgb); label(im, 'd recent 24mm'); canvas.paste(im, (0, N))
    # (e) prior clean 12 mm
    rgb, YX = panel(dp, py, pxx, 12, 3, (0.5, 99.95), minw=150, flip=flip)
    im = Image.fromarray(rgb.copy())
    label(im, f"e prior 12mm NCC={ncc:.2f} shift=({sdy:+.1f},{sdx:+.1f})mm{' mirrored' if flip < 0 else ''}")
    canvas.paste(im, (0+N, N))
    # (f) prior overlay
    rgb = overlay(rgb, dp, YX, py, pxx, 12, flip=flip, target=False, answer=False, mc_r=7, dots=True)
    im = Image.fromarray(rgb); label(im, f"f prior overlay thr={dp['mthr']:.2f}"); canvas.paste(im, (2*N, N))
    dr_ = ImageDraw.Draw(canvas)
    for xx in (N, 2*N): dr_.line([xx-1, 0, xx-1, 2*N], fill=WHITE, width=2)
    dr_.line([0, N-1, 3*N, N-1], fill=WHITE, width=2)
    fn = f"{c['kind']}_{c['woman']}_{c['view']}_{c['i']}.png"
    canvas.save(f'{OUT}/{fn}')
    return dict(file=fn, kind=c['kind'], woman=c['woman'], view=c['view'], cy=round(cy, 1), cx=round(cx, 1),
                answer_score='' if c['score'] is None else round(c['score'], 3),
                target_present=int(c['kind'] != 'false'),
                prior_mapped_y=round(mapped[0], 1), prior_mapped_x=round(mapped[1], 1),
                prior_cy=round(py, 1), prior_cx=round(pxx, 1), ncc=round(ncc, 3),
                shift_mm=round(float(np.hypot(sdy, sdx)), 2), shift_dy_mm=round(sdy, 2), shift_dx_mm=round(sdx, 2),
                px_recent=dr['px'], px_prior=dp['px'], prior_mirrored=int(flip < 0))


def overview_half(d):
    f = 4
    g = block(d['a'].astype(np.float32), f)
    br = block(d['breast'].astype(np.float32), f) > 0.5
    lo, hi = np.percentile(g[br], (1, 99.8)) if br.any() else (0, 4095)
    rgb = np.stack([window(g, lo, hi)[0]]*3, -1)
    H, W = g.shape
    def ds(m): return block(m.astype(np.float32), f)[:H, :W] > 0
    pm = ndi.binary_dilation(ds(d['paint']), iterations=2)
    rgb[pm] = (0.5*rgb[pm]+0.5*np.array(CYAN)).astype(np.uint8)
    rgb[outline(ds(d['tmask']))] = GREEN
    rgb[outline(ds(d['amask']))] = RED
    im = Image.fromarray(rgb); dr = ImageDraw.Draw(im)
    mc = d['mc']
    for y, x, s in mc[mc[:, 2] >= d['mthr']] if len(mc) else []:
        r, c = (y+0.5)/f-0.5, (x+0.5)/f-0.5
        dr.ellipse([c-1.5, r-1.5, c+1.5, r+1.5], fill=YEL)
    ny, nx = (d['nip_pix']+0.5)/f-0.5
    dr.line([nx-8, ny, nx+8, ny], fill=MAG, width=2); dr.line([nx, ny-8, nx, ny+8], fill=MAG, width=2)
    return im


def overview(w, view, dr, dp):
    a, b = overview_half(dr), overview_half(dp)
    H = max(a.height, b.height)
    can = Image.new('RGB', (a.width+b.width+4, H), (255, 255, 255))
    can.paste(a, (0, 0)); can.paste(b, (a.width+4, 0))
    label(a, ''); d = ImageDraw.Draw(can)
    d.text((3, 2), f'{w} {view} recent px={dr["px"]}', fill=WHITE, font=FONT, stroke_width=1, stroke_fill=(0, 0, 0))
    d.text((a.width+7, 2), f'{w} {view} prior px={dp["px"]}', fill=WHITE, font=FONT, stroke_width=1, stroke_fill=(0, 0, 0))
    can.save(f'{OUT}/overview_{w}_{view}.png')


OVW = ['w02', 'w09', 'w10', 'w12', 'w14', 'w17', 'w18', 'w21', 'w23', 'w28', 'w31', 'w34', 'w38', 'w03', 'w11']


def job(key):
    w, view, cases = key
    dr, dp = load(w, view, 'recent'), load(w, view, 'prior')
    rows = [case_figure(c, dr, dp) for c in cases]
    if w in OVW: overview(w, view, dr, dp)
    print(w, view, len(rows), 'sides', dr['side'], dp['side'], flush=True)
    return rows


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    cases = json.load(open('/tmp/revS/cases.json'))
    groups = {}
    for c in cases: groups.setdefault((c['woman'], c['view']), []).append(c)
    for w in OVW:
        for v in ('CC', 'MLO'): groups.setdefault((w, v), [])
    only = sys.argv[1:]
    keys = [(w, v, cs) for (w, v), cs in sorted(groups.items()) if not only or w in only]
    from multiprocessing import Pool
    with Pool(4) as p: res = p.map(job, keys, chunksize=1)
    rows = [r for rr in res for r in rr]
    order = {'false': 0, 'missed': 1, 'found': 2}
    rows.sort(key=lambda r: (order[r['kind']], r['woman'], r['view'], r['file']))
    if not only:
        with open(f'{OUT}/index.csv', 'w', newline='') as f:
            wr = csv.DictWriter(f, fieldnames=list(rows[0])); wr.writeheader(); wr.writerows(rows)
    print(len(rows), 'case figures')
