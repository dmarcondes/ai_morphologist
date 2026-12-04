"""Round 2: contact sheets of the MLO mammograms (recent, prior) of w01..w38 so the reviewer can judge by eye whether the
readers' painted calcifications and target regions lie over the pectoral muscle. No muscle segmentation, no judgement.
Panels: whole image, block-mean + box resample to the panel height, empty background columns cropped on the side opposite
the chest wall (chest-side edge always kept), window = percentiles of the foreground (breast + muscle) with gamma.
Overlays: painted strokes (mc_mask 8-connected components) as open circles r=4 display px at the centroid, CYAN outside
every target region / ORANGE inside; target regions GREEN outline; answered operator regions (score >= threshold) RED.
Writes only reviews/S_fig/r2/muscle/, reviews/S_results/r2_muscle.md, reviews/S_results/r2_muscle_strokes.csv."""
import sys, os, json, csv
sys.dont_write_bytecode = True
os.environ.setdefault('OMP_NUM_THREADS', '1'); os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
import numpy as np
from scipy import ndimage as ndi
from PIL import Image, ImageDraw, ImageFont
from multiprocessing import Pool

LAB = '/lab'
RUN = 'round_2'
FIG = LAB+'/reviews/S_fig/r2/muscle'
RES = LAB+'/reviews/S_results'
WOMEN = [f'w{i:02d}' for i in range(1, 39)]
RNDS = ('recent', 'prior')
PER_SHEET = 6
MAX_W = 2400
H_PREF, H_MIN, H_CLEAN = 620, 560, 900
TITLE_H = 16
GAP = 4
R_CIRC = 4
FONT = ImageFont.load_default(size=12)
GREEN, RED, CYAN, ORA, WHITE = (0, 255, 0), (255, 40, 40), (0, 255, 255), (255, 140, 0), (255, 255, 255)
GAMMA = 1.0
PCT = (0.5, 99.9)


def block(a, f):
    H, W = a.shape[0]//f*f, a.shape[1]//f*f
    return a[:H, :W].reshape(H//f, f, W//f, f).mean((1, 3))


def load(w, rnd):
    view = 'MLO'
    p = f'{LAB}/data/{w}/{view}_{rnd}.npy'
    if not os.path.exists(p):
        return None
    a = np.load(p)
    px = json.load(open(f'{LAB}/data/{w}/{view}_{rnd}.json'))['pixel_size_mm']
    t = np.load(f'{LAB}/data/{w}/{view}_{rnd}_target.npz')
    o = np.load(f'{LAB}/organiser_runs/{RUN}/outputs/{w}/{view}_{rnd}.npz')
    rsc, rthr = o['region_scores'], float(o['region_threshold'])
    keep = [k for k in range(1, len(rsc)+1) if rsc[k-1] >= rthr]
    amask = np.isin(o['region_labels'], keep) if keep else np.zeros(a.shape, bool)
    return dict(a=a, px=px, paint=t['mc_mask'].astype(bool), tmask=t['region_mask'].astype(bool), amask=amask,
                n_ans=len(keep))


def geometry(a):
    """foreground (largest component of non-background at 8x), chest side, column crop (full-res, half-open)."""
    f = 8
    g = block(a.astype(np.float32), f)
    fg = g > max(50.0, 0.05*np.percentile(g[g > 0], 50)) if (g > 0).any() else g > 0
    fg = ndi.binary_opening(fg, iterations=2)
    lab, n = ndi.label(fg)
    if n:
        sz = ndi.sum(fg, lab, range(1, n+1))
        fg = lab == (1+int(np.argmax(sz)))
    cols = np.nonzero(fg.any(0))[0]
    W = a.shape[1]
    left_mass, right_mass = fg[:, :fg.shape[1]//2].sum(), fg[:, fg.shape[1]//2:].sum()
    chest = 'left' if left_mass >= right_mass else 'right'
    margin = int(round(3.0/0.07))  # ~3 mm at 0.07 mm
    if chest == 'right':
        c0 = max(0, cols.min()*f-margin) if len(cols) else 0; c1 = W
    else:
        c0 = 0; c1 = min(W, (cols.max()+1)*f+margin) if len(cols) else W
    fg_full = np.repeat(np.repeat(fg, f, 0), f, 1)
    fgf = np.zeros(a.shape, bool); fgf[:fg_full.shape[0], :fg_full.shape[1]] = fg_full[:a.shape[0], :a.shape[1]]
    return chest, c0, c1, fgf


def strokes(d):
    lab, n = ndi.label(d['paint'], structure=np.ones((3, 3), int))
    if n == 0:
        return []
    idx = range(1, n+1)
    cen = ndi.center_of_mass(d['paint'], lab, idx)
    area = ndi.sum(d['paint'], lab, idx)
    out = []
    H, W = d['paint'].shape
    for (cy, cx), ar in zip(cen, area):
        iy, ix = min(H-1, int(round(cy))), min(W-1, int(round(cx)))
        out.append(dict(row=float(cy), col=float(cx), area_mm2=float(ar)*d['px']**2, in_target=int(d['tmask'][iy, ix])))
    return out


def downsample(img, c0, c1, h, resample):
    """crop columns, block-mean by integer factor then resize (box) to height h. Returns array, scale s (display/full)."""
    a = img[:, c0:c1]
    H, W = a.shape
    s = h/H
    wd = max(1, int(round(W*s)))
    f = max(1, int(H//h))
    if a.dtype == bool:
        b = block(a.astype(np.float32), f) if f > 1 else a.astype(np.float32)
        im = Image.fromarray(b.astype(np.float32), mode='F').resize((wd, h), Image.BILINEAR)
        return np.asarray(im) > 0.25, s, f
    b = block(a.astype(np.float32), f) if f > 1 else a.astype(np.float32)
    im = Image.fromarray(b.astype(np.float32), mode='F').resize((wd, h), resample)
    return np.asarray(im), s, f


def outline(m):
    return m & ~ndi.binary_erosion(m, border_value=1)


def render(d, geo, st, h, overlays=True):
    chest, c0, c1, fgf = geo
    g, s, f = downsample(d['a'], c0, c1, h, Image.BOX)
    fg, _, _ = downsample(fgf, c0, c1, h, None)
    sel = fg if fg.sum() > 500 else g > 0
    lo, hi = np.percentile(g[sel], PCT)
    v = np.clip((g-lo)/max(hi-lo, 1e-6), 0, 1)**GAMMA
    gray = (v*255).astype(np.uint8)
    gray[~sel & (g <= lo)] = 0
    rgb = np.stack([gray]*3, -1)
    pos = []
    if overlays:
        tm, _, _ = downsample(d['tmask'], c0, c1, h, None)
        am, _, _ = downsample(d['amask'], c0, c1, h, None)
        rgb[outline(tm)] = GREEN
        rgb[outline(am)] = RED
    im = Image.fromarray(rgb)
    dr = ImageDraw.Draw(im)
    for k in st:
        y = (k['row']+0.5)*s-0.5
        x = (k['col']-c0+0.5)*s-0.5
        pos.append((x, y))
        if overlays:
            col = ORA if k['in_target'] else CYAN
            dr.ellipse([x-R_CIRC, y-R_CIRC, x+R_CIRC, y+R_CIRC], outline=col, width=1)
    return im, s, f, pos, (lo, hi)


def job(key):
    w, rnd = key
    d = load(w, rnd)
    if d is None:
        return dict(w=w, rnd=rnd, missing=True)
    geo = geometry(d['a'])
    st = strokes(d)
    chest, c0, c1, _ = geo
    # clean panel at 900 px
    im, s9, f9, _, win9 = render(d, geo, st, H_CLEAN, overlays=False)
    im.save(f'{FIG}/clean_{w}_MLO_{rnd}.png')
    return dict(w=w, rnd=rnd, missing=False, shape=d['a'].shape, px=d['px'], chest=chest, c0=c0, c1=c1, st=st,
                n_ans=d['n_ans'], n_t=int(ndi.label(d['tmask'])[1]), clean_scale=s9)


def panel_job(args):
    w, rnd, h = args
    d = load(w, rnd)
    geo = geometry(d['a'])
    st = strokes(d)
    im, s, f, pos, win = render(d, geo, st, h, overlays=True)
    n_in = sum(k['in_target'] for k in st); n_out = len(st)-n_in
    can = Image.new('RGB', (im.width, im.height+TITLE_H), (0, 0, 0))
    can.paste(im, (0, TITLE_H))
    ImageDraw.Draw(can).text((3, 1), f'{w} MLO {rnd}  strokes: {n_out} / {n_in}', fill=WHITE, font=FONT)
    p = f'/tmp/r2_muscle_panel_{w}_{rnd}.png'
    can.save(p)
    return dict(w=w, rnd=rnd, path=p, s=s, f=f, pos=pos, width=im.width, win=win)


def main():
    os.makedirs(FIG, exist_ok=True)
    keys = [(w, r) for w in WOMEN for r in RNDS]
    with Pool(6) as pool:
        info = pool.map(job, keys)
    I = {(r['w'], r['rnd']): r for r in info}
    missing = [k for k in keys if I[k]['missing']]
    present = [k for k in keys if not I[k]['missing']]
    # sheets: 3 women (recent, prior) per sheet; panel height: largest <= 620 (>= 560) such that every sheet <= 2400 px
    sheets = [WOMEN[i:i+3] for i in range(0, len(WOMEN), 3)]
    def sheet_width(ws, h):
        tot = 0; n = 0
        for w in ws:
            for r in RNDS:
                k = (w, r)
                if I[k]['missing']: continue
                tot += int(round((I[k]['c1']-I[k]['c0'])*h/I[k]['shape'][0])); n += 1
        return tot+GAP*(n-1)
    h = H_PREF
    while h > H_MIN and max(sheet_width(ws, h) for ws in sheets) > MAX_W:
        h -= 2
    problems = []
    if max(sheet_width(ws, h) for ws in sheets) > MAX_W:
        problems.append(f'some sheets exceed {MAX_W} px even at panel height {H_MIN}')
    with Pool(6) as pool:
        pinfo = pool.map(panel_job, [(w, r, h) for (w, r) in present])
    P = {(p['w'], p['rnd']): p for p in pinfo}
    rows_csv, rows_md = [], []
    for si, ws in enumerate(sheets, 1):
        ks = [(w, r) for w in ws for r in RNDS if not I[(w, r)]['missing']]
        ims = [Image.open(P[k]['path']) for k in ks]
        W = sum(im.width for im in ims)+GAP*(len(ims)-1)
        Hs = max(im.height for im in ims)
        sheet = Image.new('RGB', (W, Hs), (255, 255, 255))
        x0 = 0
        name = f'sheet_{si:02d}.png'
        for pi, (k, im) in enumerate(zip(ks, ims), 1):
            sheet.paste(im, (x0, 0))
            r = I[k]; p = P[k]
            n_in = sum(s['in_target'] for s in r['st'])
            for s, (x, y) in zip(r['st'], p['pos']):
                rows_csv.append([k[0], k[1], f"{s['row']:.1f}", f"{s['col']:.1f}", f"{s['area_mm2']:.4f}", s['in_target'],
                                 name, pi, f'{x:.1f}', f'{y:.1f}', f'{x0+x:.1f}', f'{TITLE_H+y:.1f}'])
            rows_md.append([k[0], k[1], f"{r['shape'][0]}x{r['shape'][1]}", r['px'], f"{1/p['s']:.3f}", p['f'],
                            f"{1/r['clean_scale']:.3f}", r['chest'], f"{r['c0']}-{r['c1']}", len(r['st'])-n_in, n_in,
                            r['n_t'], r['n_ans'], name, pi])
            x0 += im.width+GAP
        sheet.save(f'{FIG}/{name}')
        print(name, sheet.size)
    for p in pinfo:
        os.remove(p['path'])
    with open(f'{RES}/r2_muscle_strokes.csv', 'w', newline='') as fh:
        wr = csv.writer(fh)
        wr.writerow(['woman', 'rnd', 'row', 'col', 'area_mm2', 'in_target', 'sheet', 'panel_index', 'panel_x', 'panel_y',
                     'sheet_x', 'sheet_y'])
        wr.writerows(rows_csv)
    with open(f'{RES}/r2_muscle.md', 'w') as fh:
        fh.write('# Round 2: MLO contact sheets for pectoral-muscle review\n\n')
        fh.write('Script: reviews/S_scripts/r2_muscle_sheets.py. Figures: reviews/S_fig/r2/muscle/sheet_NN.png (3 women per sheet, '
                 'recent then prior, panel index 1-6 left to right) and clean_<w>_MLO_<rnd>.png (no overlays, 900 px high, same crop).\n\n')
        fh.write(f'Panel image height {h} px (+{TITLE_H} px title bar), gap {GAP} px. Images not flipped or rotated. '
                 'Columns cropped only on the side opposite the chest wall (chest-side edge kept; ~3 mm margin beyond the breast). '
                 f'Display window: percentiles {PCT} of the foreground (breast + muscle, background excluded), linear (gamma {GAMMA}). '
                 'Downsampling: integer block mean (factor f) then box resampling to the panel height; "scale" = full-res px per display px.\n\n')
        fh.write('Overlays: open circle r=4 display px at each painted stroke centroid (mc_mask 8-connected component): CYAN = centroid outside '
                 'every target region, ORANGE = inside; GREEN = target region outline; RED = operator answered region (score >= region_threshold) outline. '
                 'Title "<w> MLO <rnd>  strokes: n_out / n_in". Stroke positions: r2_muscle_strokes.csv (panel_x/panel_y within the panel image, '
                 'excluding the title bar; sheet_x/sheet_y on the sheet).\n\n')
        fh.write('No muscle segmentation and no judgement of what lies over the muscle was attempted.\n\n')
        fh.write('| woman | rnd | shape (rows x cols) | pixel mm | sheet scale | block f | clean scale | chest side | cols kept | strokes out | strokes in | targets | answered regions | sheet | panel |\n')
        fh.write('|'+'---|'*15+'\n')
        for r in rows_md:
            fh.write('| '+' | '.join(str(x) for x in r)+' |\n')
        fh.write('\n## Missing images\n\n')
        fh.write(('\n'.join(f'- {w} MLO {r}' for w, r in missing) if missing else 'None (all 76 MLO images present).')+'\n')
        fh.write('\n## Problems\n\n')
        fh.write(('\n'.join(f'- {p}' for p in problems) if problems else '- none recorded by the script')+'\n')
    print('panel height', h, 'strokes', len(rows_csv), 'missing', missing, 'problems', problems)


if __name__ == '__main__':
    main()
