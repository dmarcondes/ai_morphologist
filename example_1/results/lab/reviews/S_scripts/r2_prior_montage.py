"""Round 2 (adapted from prior_montage.py). Montages of every answer region on the PRIOR images (organiser round_2 outputs): clean 12 mm crops, the same with
overlays, and 40 mm context crops; 6 regions per page (3x2, 1536x1024). Writes only under reviews/S_fig/r2/prior.
Lab directory is read-only."""
import os, sys, json, csv
os.environ.setdefault('OMP_NUM_THREADS', '1'); os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
sys.dont_write_bytecode = True
import numpy as np
from scipy import ndimage as ndi
from PIL import Image, ImageDraw, ImageFont
LAB = '/lab'
sys.path.append(os.path.join(LAB, 'operators', 'final'))   # appended: the lab's operator.py must not shadow stdlib
from detect import field, breast_mask

OUT = os.path.join(LAB, 'reviews', 'S_fig', 'r2', 'prior')
N = 512
FONT = ImageFont.load_default(size=11)
RED, CYAN, YEL, WHITE = (255, 40, 40), (0, 255, 255), (255, 255, 0), (255, 255, 255)
VIEWS = ('CC', 'MLO')


def geometry(a, px):
    """breast mask and distance to its edge (mm) exactly as paint_pass1.geometry."""
    r0, r1, c0, c1 = field(a)
    m = breast_mask(a[r0:r1, c0:c1].astype(np.float32), px)   # round-2 signature
    full = np.zeros(a.shape, bool); full[r0:r1, c0:c1] = m
    dist = np.zeros(a.shape, np.float32)
    dist[r0:r1, c0:c1] = ndi.distance_transform_edt(np.pad(m, 1, mode='edge'))[1:-1, 1:-1]*px
    return full, dist


def grid(cy, cx, S, px, n=N):
    o = ((np.arange(n)+0.5)*S/n-S/2)/px
    return cy+o[:, None]+0*o[None, :], cx+o[None, :]+0*o[:, None]


def sample(img, Y, X, order):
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


def raw_window(a, breast, cy, cx, S, px, pct=(1, 99.8)):
    """percentiles of the raw pixels of an S mm square around (cy, cx), restricted to the breast if >= 200 pixels."""
    h = S/2/px
    y0, y1 = max(int(np.floor(cy-h)), 0), min(int(np.ceil(cy+h)), a.shape[0])
    x0, x1 = max(int(np.floor(cx-h)), 0), min(int(np.ceil(cx+h)), a.shape[1])
    v = a[y0:y1, x0:x1].astype(np.float32); b = breast[y0:y1, x0:x1]
    sel = v[b] if b.sum() >= 200 else v.ravel()
    return np.percentile(sel, pct)


def grey(a, cy, cx, S, px, lo, hi, order):
    Y, X = grid(cy, cx, S, px)
    v, valid = sample(a, Y, X, order)
    g = np.clip((v-lo)/max(hi-lo, 1e-6)*255, 0, 255).astype(np.uint8)
    g[~valid] = 0
    return np.stack([g]*3, -1), (Y, X)


def outline(m):
    return m & ~ndi.binary_erosion(m, border_value=1)


def label(im, text):
    ImageDraw.Draw(im).text((3, 2), text, fill=WHITE, font=FONT, stroke_width=1, stroke_fill=(0, 0, 0))


def process(job):
    w, view = job
    dd = os.path.join(LAB, 'data', w)
    px = float(json.load(open(os.path.join(dd, f'{view}_prior.json')))['pixel_size_mm'])
    a = np.load(os.path.join(dd, f'{view}_prior.npy'))
    paint = np.load(os.path.join(dd, f'{view}_prior_target.npz'))['mc_mask'].astype(bool)
    o = np.load(os.path.join(LAB, 'organiser_runs', 'round_2', 'outputs', w, f'{view}_prior.npz'))
    lab = o['region_labels']; rs = np.asarray(o['region_scores']).ravel(); rthr = float(o['region_threshold'])
    mc = o['mc'].reshape(-1, 3); mthr = float(o['mc_threshold'])
    ans = mc[mc[:, 2] >= mthr]
    keep = [j for j in range(1, len(rs)+1) if rs[j-1] >= rthr and (lab == j).any()]
    if not keep: return []
    breast, dist = geometry(a, px)
    pdist = ndi.distance_transform_edt(~paint) if paint.any() else np.full(a.shape, np.inf)
    H, W = a.shape
    ai = np.clip(np.round(ans[:, :2]).astype(int), 0, [H-1, W-1]) if len(ans) else np.zeros((0, 2), int)
    ai_all = np.clip(np.round(mc[:, :2]).astype(int), 0, [H-1, W-1]) if len(mc) else np.zeros((0, 2), int)
    rows = []
    for j in keep:
        reg = lab == j
        yy, xx = np.nonzero(reg); cy, cx = float(yy.mean()), float(xx.mean())
        inr = reg[ai[:, 0], ai[:, 1]] if len(ai) else np.zeros(0, bool)
        n_in = int(inr.sum())
        n_in_all = int(reg[ai_all[:, 0], ai_all[:, 1]].sum()) if len(ai_all) else 0
        frac = float((pdist[ai[inr, 0], ai[inr, 1]] <= 3).mean()) if n_in else float('nan')
        d_edge = float(dist[int(round(cy)), int(round(cx))])
        r_eq = float(np.sqrt(len(yy)/np.pi)*px)
        sc = float(rs[j-1])
        p_in = int((reg & paint).sum())
        txt = f'{w} {view} prior #{j} s={sc:.2f} n={n_in} d={d_edge:.1f} paint={"yes" if p_in else "no"}'
        # (A) clean 12 mm, window from 24 mm
        lo, hi = raw_window(a, breast, cy, cx, 24, px)
        rgb, (Y, X) = grey(a, cy, cx, 12, px, lo, hi, 3)
        imA = Image.fromarray(rgb.copy()); label(imA, txt)
        # (B) overlays
        pm, _ = sample(paint.astype(np.float32), Y, X, 0); rgb[outline(pm > 0.5)] = CYAN
        rm, _ = sample(reg.astype(np.float32), Y, X, 0); rgb[outline(rm > 0.5)] = RED
        imB = Image.fromarray(rgb); dr = ImageDraw.Draw(imB)
        S = 12; rr = 6
        if len(ans):
            r = ((ans[:, 0]-cy)*px+S/2)/(S/N)-0.5; c = ((ans[:, 1]-cx)*px+S/2)/(S/N)-0.5
            for i in np.nonzero((r > -rr) & (r < N+rr) & (c > -rr) & (c < N+rr))[0]:
                dr.ellipse([c[i]-rr, r[i]-rr, c[i]+rr, r[i]+rr], outline=YEL, width=1)
        label(imB, txt)
        # context 40 mm, window from the 40 mm crop
        lo4, hi4 = raw_window(a, breast, cy, cx, 40, px)
        rgb4, _ = grey(a, cy, cx, 40, px, lo4, hi4, 3)
        imC = Image.fromarray(rgb4); h = 12/40*N/2
        ImageDraw.Draw(imC).rectangle([N/2-h, N/2-h, N/2+h, N/2+h], outline=WHITE, width=1)
        label(imC, txt+' 40mm')
        rows.append(dict(woman=w, view=view, label=j, score=round(sc, 4), n_mc_answered_inside=n_in, n_points_all_rows=n_in_all,
                         cy=round(cy, 1), cx=round(cx, 1), paint_inside=int(p_in > 0), paint_px_inside=p_in, dist_edge_mm=round(d_edge, 2),
                         frac_on_paint_3px='' if np.isnan(frac) else round(frac, 3), eq_radius_mm=round(r_eq, 3),
                         px_mm=px, win24_lo=round(float(lo), 1), win24_hi=round(float(hi), 1),
                         _A=np.asarray(imA), _B=np.asarray(imB), _C=np.asarray(imC)))
    print(w, view, len(rows), flush=True)
    return rows


def page(ims, fn):
    can = Image.new('RGB', (3*N, 2*N), (0, 0, 0))
    for k, im in enumerate(ims):
        can.paste(Image.fromarray(im), ((k % 3)*N, (k//3)*N))
    d = ImageDraw.Draw(can)
    for xx in (N, 2*N): d.line([xx-1, 0, xx-1, 2*N], fill=WHITE, width=2)
    d.line([0, N-1, 3*N, N-1], fill=WHITE, width=2)
    can.save(fn)


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    women = sorted(d for d in os.listdir(os.path.join(LAB, 'data')) if d.startswith('w'))
    jobs = [(w, v) for w in women for v in VIEWS]
    from multiprocessing import Pool
    with Pool(4) as p: res = p.map(process, jobs, chunksize=1)
    rows = sorted((r for rr in res for r in rr), key=lambda r: (r['woman'], r['view'], r['label']))
    npg = (len(rows)+5)//6
    for pg in range(npg):
        chunk = rows[6*pg:6*pg+6]
        for key, pre in (('_A', 'clean'), ('_B', 'over'), ('_C', 'ctx')):
            page([r[key] for r in chunk], f'{OUT}/{pre}_{pg+1:02d}.png')
        for k, r in enumerate(chunk): r['page'] = pg+1; r['position'] = k+1
    cols = ['page', 'position', 'woman', 'view', 'cy', 'cx', 'score', 'n_mc_answered_inside', 'paint_inside', 'paint_px_inside', 'label',
            'dist_edge_mm', 'frac_on_paint_3px', 'eq_radius_mm', 'n_points_all_rows', 'px_mm', 'win24_lo', 'win24_hi']
    with open(f'{OUT}/index.csv', 'w', newline='') as f:
        wr = csv.DictWriter(f, fieldnames=cols, extrasaction='ignore'); wr.writeheader(); wr.writerows(rows)
    print(len(rows), 'regions on', len(jobs), 'images,', npg, 'pages')
