"""Round 2 (organiser_runs/round_2), adapted from figs.py: case figures (3x2 panels), zoom figures (2x3 panels: 6 mm clean,
6 mm overlay, 12 mm hard window; recent row and registered prior row), overviews of all women and index.csv.
Reads reviews/S_results/r2_cases.json (r2_match.py). Writes only under reviews/S_fig/r2/cases.
Changes against figs.py: detect.breast_mask now takes px (round-2 signature breast_mask(a, px)); temporal.nipple is the
round-2 nipple (prominence of the silhouette; same signature)."""
import sys, os, json, csv
sys.dont_write_bytecode = True
os.environ.setdefault('OMP_NUM_THREADS', '1'); os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
import numpy as np
from scipy import ndimage as ndi
from scipy.signal import fftconvolve
from PIL import Image, ImageDraw, ImageFont
sys.path.append('/lab/operators/final')   # appended: operator.py would shadow stdlib
import detect, temporal

LAB = '/lab'
OUT = LAB+'/reviews/S_fig/r2/cases'
RUN = 'round_2'
FAR_MM = 1.5      # zoom: centre on the paint inside the target region when its centroid is farther than this from the target centroid
N = 512
FONT = ImageFont.load_default(size=11)
GREEN, RED, CYAN, YEL, ORA, WHITE, MAG = (0, 255, 0), (255, 40, 40), (0, 255, 255), (255, 255, 0), (255, 140, 0), (255, 255, 255), (255, 0, 255)


# ---------------------------------------------------------------- data
def load(w, view, rnd):
    a = np.load(f'{LAB}/data/{w}/{view}_{rnd}.npy')
    px = json.load(open(f'{LAB}/data/{w}/{view}_{rnd}.json'))['pixel_size_mm']
    t = np.load(f'{LAB}/data/{w}/{view}_{rnd}_target.npz')
    o = np.load(f'{LAB}/organiser_runs/{RUN}/outputs/{w}/{view}_{rnd}.npz')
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
    m = detect.breast_mask(ac, px)          # round 2: px argument (as detect.grains calls it)
    ys, xs = np.nonzero(m)
    q = 2**detect.N_OCT                     # = 16, as detect.grains
    y0, y1 = detect._fit(ys.min(), ys.max()+1, ac.shape[0], q); x0, x1 = detect._fit(xs.min(), xs.max()+1, ac.shape[1], q)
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


def overlay(rgb, d, YX, cy, cx, S, flip=1, target=True, answer=True, paint=True, mc_r=0, dots=False, dot_floor=-3,
            dot_r=1.6):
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
            for i in np.nonzero(ins & (mc[:, 2] >= dot_floor) & (mc[:, 2] < d['mthr']))[0]:
                dr.ellipse([c[i]-dot_r, r[i]-dot_r, c[i]+dot_r, r[i]+dot_r], fill=ORA)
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


def target_info(c, dr):
    """zoom centre (target centroid, or the centroid of the paint inside the target region when that is farther than
    FAR_MM; answer-region centroid for a false region) and the best score of any region (any score) whose centroid lies
    inside the target region or within 2 mm of it."""
    info = dict(zoom_cy=c['cy'], zoom_cx=c['cx'], zoom_centre='answer' if c['kind'] == 'false' else 'target',
                paint_px_in_target='', paint_dist_mm='', r2_best_any_region_score_near_target='')
    if c['kind'] == 'false': return info
    comp = dr['tl'] == c['target']
    pin = comp & dr['paint']
    info['paint_px_in_target'] = int(pin.sum())
    if pin.any():
        yy, xx = np.nonzero(pin); py, px_ = float(yy.mean()), float(xx.mean())
        dmm = float(np.hypot(py-c['cy'], px_-c['cx'])*dr['px']); info['paint_dist_mm'] = round(dmm, 2)
        if dmm > FAR_MM: info.update(zoom_cy=py, zoom_cx=px_, zoom_centre='paint')
    lab = dr['lab']; n = len(dr['rsc'])
    if n:
        ks = [k for k in range(1, n+1)]
        cents = ndi.center_of_mass(np.ones_like(lab), lab, ks)
        edt = ndi.distance_transform_edt(~comp)
        best = None
        for k, ce in zip(ks, cents):
            if not np.all(np.isfinite(ce)): continue
            iy, ix = int(round(ce[0])), int(round(ce[1]))
            if edt[iy, ix]*dr['px'] <= 2.0:
                s = float(dr['rsc'][k-1]); best = s if best is None else max(best, s)
        if best is not None: info['r2_best_any_region_score_near_target'] = round(best, 3)
    return info


def zoom_figure(c, dr, dp, info):
    """2 x 3 panels of 512 px: recent 6 mm clean, 6 mm overlay, 12 mm hard window; prior at the registered place, same."""
    cy, cx = info['zoom_cy'], info['zoom_cx']
    flip = 1 if dr['side'] == dp['side'] else -1
    mapped, (py, pxx), ncc, (sdy, sdx) = register(dr, dp, cy, cx, flip)
    canvas = Image.new('RGB', (3*N, 2*N), (0, 0, 0))
    sc = f" s={c['score']:.2f}" if c['score'] is not None else ''
    tag = f"{c['kind']} {c['woman']} {c['view']} {c['i']}{sc} @{info['zoom_centre']}"
    R6 = 14   # px radius of the answered-calcification circles at 6 mm (0.16 mm)
    for row, (d, y0, x0, fl, who) in enumerate(((dr, cy, cx, 1, 'recent'), (dp, py, pxx, flip, 'prior'))):
        rgb, YX = panel(d, y0, x0, 6, 3, (0.5, 99.95), flip=fl)
        im = Image.fromarray(rgb.copy())
        t0 = f"{who} 6mm clean p0.5-99.95" + (f"  {tag}" if row == 0 else
                                               f"  NCC={ncc:.2f} shift=({sdy:+.1f},{sdx:+.1f})mm{' mirrored' if fl < 0 else ''}")
        label(im, t0); canvas.paste(im, (0, row*N))
        if row == 0:
            rgb = overlay(rgb, d, YX, y0, x0, 6, mc_r=R6, dots=True, dot_floor=-np.inf, dot_r=2.5)
            t1 = f"recent 6mm overlay mc_thr={d['mthr']:.2f} (tgt grn, ans red, paint cyan)"
        else:
            rgb = overlay(rgb, d, YX, y0, x0, 6, flip=fl, target=False, answer=False, mc_r=R6, dots=True,
                          dot_floor=-np.inf, dot_r=2.5)
            t1 = f"prior 6mm overlay mc_thr={d['mthr']:.2f} (paint cyan, mc)"
        im = Image.fromarray(rgb); label(im, t1); canvas.paste(im, (N, row*N))
        rgb, _ = panel(d, y0, x0, 12, 3, (30, 99.98), flip=fl)
        im = Image.fromarray(rgb)
        label(im, f"{who} 12mm clean p30-99.98"); canvas.paste(im, (2*N, row*N))
    dr_ = ImageDraw.Draw(canvas)
    for xx in (N, 2*N): dr_.line([xx-1, 0, xx-1, 2*N], fill=WHITE, width=2)
    dr_.line([0, N-1, 3*N, N-1], fill=WHITE, width=2)
    fn = f"zoom_{c['kind']}_{c['woman']}_{c['view']}_{c['i']}.png"
    canvas.save(f'{OUT}/{fn}')
    return dict(zoom_file=fn, zoom_prior_cy=round(py, 1), zoom_prior_cx=round(pxx, 1), zoom_ncc=round(ncc, 3),
                zoom_shift_mm=round(float(np.hypot(sdy, sdx)), 2))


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


def job(key):
    w, view, cases = key
    dr, dp = load(w, view, 'recent'), load(w, view, 'prior')
    dr['tl'], _ = ndi.label(dr['tmask'])          # target components, numbered as r2_match.py numbers them
    rows = []
    for c in cases:
        r = case_figure(c, dr, dp)
        r['r2_score'] = '' if c['score'] is None else round(c['score'], 4)   # round-2 answer-region score
        info = target_info(c, dr)
        r.update(zoom_figure(c, dr, dp, info))
        r.update(zoom_centre=info['zoom_centre'], zoom_cy=round(info['zoom_cy'], 1), zoom_cx=round(info['zoom_cx'], 1),
                 paint_px_in_target=info['paint_px_in_target'], paint_dist_mm=info['paint_dist_mm'],
                 r2_best_any_region_score_near_target=info['r2_best_any_region_score_near_target'])
        rows.append(r)
    overview(w, view, dr, dp)
    print(w, view, len(rows), 'sides', dr['side'], dp['side'], flush=True)
    return rows


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    cases = json.load(open(f'{LAB}/reviews/S_results/r2_cases.json'))
    women = sorted(d for d in os.listdir(f'{LAB}/data') if d.startswith('w'))
    groups = {(w, v): [] for w in women for v in ('CC', 'MLO')}     # overviews of every woman, both views
    for c in cases: groups[(c['woman'], c['view'])].append(c)
    only = sys.argv[1:]
    keys = [(w, v, cs) for (w, v), cs in sorted(groups.items(), key=lambda kv: -len(kv[1])) if not only or w in only]
    from multiprocessing import Pool
    with Pool(4, maxtasksperchild=4) as p: res = p.map(job, keys, chunksize=1)
    rows = [r for rr in res for r in rr]
    order = {'false': 0, 'missed': 1, 'found': 2}
    rows.sort(key=lambda r: (order[r['kind']], r['woman'], r['view'], r['file']))
    if not only:
        with open(f'{OUT}/index.csv', 'w', newline='') as f:
            wr = csv.DictWriter(f, fieldnames=list(rows[0])); wr.writeheader(); wr.writerows(rows)
    print(len(rows), 'case figures', sum(1 for r in rows if r.get('zoom_file')), 'zoom figures', len(keys), 'overviews')
