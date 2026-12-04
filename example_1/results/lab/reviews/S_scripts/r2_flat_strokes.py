"""r2_flat_strokes: reproduce P2_height.py per-stroke table (computation copied exactly), list large flat (H < 0.8) painted
strokes outside target regions, compare with large strokes inside target regions, and make crops / contact sheets.
Read-only on the lab. Writes only:
  reviews/S_fig/r2/flat/*.png, reviews/S_results/r2_flat_strokes.md, reviews/S_results/r2_flat_strokes.csv
Usage (from anywhere): python -I reviews/S_scripts/r2_flat_strokes.py"""
import json, os, numpy as np, scipy.ndimage as ndi
from skimage.measure import regionprops, label
from scipy.spatial import ConvexHull
from PIL import Image, ImageDraw, ImageFont

LAB = '/lab'
FIG = f'{LAB}/reviews/S_fig/r2/flat'
RES = f'{LAB}/reviews/S_results/r2_flat_strokes'
os.makedirs(FIG, exist_ok=True)
IMS = ('CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior')
PANEL = 420


def feret(coords):
    """max Feret (length) and extent perpendicular to it (width), in px, using pixel-corner convex hull."""
    c = np.concatenate([coords + d for d in ([-.5, -.5], [-.5, .5], [.5, -.5], [.5, .5])]).astype(float)
    h = c[ConvexHull(c).vertices]
    D = np.linalg.norm(h[:, None] - h[None], axis=2)
    i, j = np.unravel_index(D.argmax(), D.shape)
    u = (h[j] - h[i]) / D[i, j]; v = np.array([-u[1], u[0]])
    p = h @ v
    return D[i, j], p.max() - p.min()


# ---------------- 1. per-stroke table, computation copied from reviews/P2_height.py ----------------
rows = []
meta = {}   # (i, im) -> dict(px, has_target)
for i in range(1, 39):
    w = f'w{i:02d}'
    for im in IMS:
        t = np.load(f'{LAB}/data/{w}/{im}_target.npz'); px = json.load(open(f'{LAB}/data/{w}/{im}.json'))['pixel_size_mm']
        lab = label(t['mc_mask'], connectivity=2); rm = t['region_mask']
        meta[(i, im)] = dict(px=px, has_target=bool(rm.any()))
        if lab.max() == 0: continue
        I = np.load(f'{LAB}/data/{w}/{im}.npy', mmap_mode='r')
        edt = ndi.distance_transform_edt(~rm) if rm.any() else None
        for p in regionprops(lab):
            a = p.area*px*px
            if a < 0.1: continue
            y0, x0, y1, x1 = p.bbox; y0, x0 = max(y0-12, 0), max(x0-12, 0); y1, x1 = y1+12, x1+12
            G = ndi.gaussian_filter(np.log(np.asarray(I[y0:y1, x0:x1], float)+1), 1.0); m = lab[y0:y1, x0:x1] == p.label
            ring = ndi.binary_dilation(m, iterations=5) & ~ndi.binary_dilation(m, iterations=2) & (lab[y0:y1, x0:x1] == 0)
            if ring.sum() < 10: continue
            cy, cx = map(int, p.centroid)
            H = G[m].max()-np.median(G[ring])
            extra = {}
            if a >= 1.5:
                L, Wd = feret(p.coords)
                extra = dict(feret_mm=L*px, perp_mm=Wd*px, major_mm=p.axis_major_length*px, minor_mm=p.axis_minor_length*px,
                             dist_mm=(edt[cy, cx]*px if edt is not None else np.nan), cyf=p.centroid[0], cxf=p.centroid[1])
            rows.append(dict(i=i, recent=im.endswith('recent'), cy=cy, cx=cx, a=a, H=H, inT=bool(rm[cy, cx]), im=im, **extra))
for r in rows:
    v, rnd = r['im'].split('_'); other = f'{v}_{"prior" if rnd == "recent" else "recent"}'
    r['tgt_img'] = meta[(r['i'], r['im'])]['has_target']; r['tgt_cpart'] = meta[(r['i'], other)]['has_target']

R = np.array([[r['i'], r['recent'], r['cy'], r['cx'], r['a'], r['H'], r['inT']] for r in rows], float)
def auc(x, y):  # P(x < y)
    return np.mean(x[:, None] < y[None, :]) + 0.5*np.mean(x[:, None] == y[None, :])
summ = []
for lo, hi in ((0.1, 0.3), (0.3, 0.7), (0.7, 1.5), (1.5, 3), (3, 99), (1.5, 99)):
    s = (R[:, 4] >= lo) & (R[:, 4] < hi); T = R[s & (R[:, 6] == 1)]; N = R[s & (R[:, 6] == 0)]
    tw = set(R[R[:, 6] == 1][:, 0]); Ns = N[np.isin(N[:, 0], list(tw))]
    summ.append(f'| {lo:.1f}-{hi:.1f} | {len(T)} | {np.quantile(T[:,5],[.25,.5,.75]).round(2)} | {len(N)} | {np.quantile(N[:,5],[.25,.5,.75]).round(2)} '
                f'| {auc(T[:,5], N[:,5]):.2f} | {len(Ns)} | {auc(T[:,5], Ns[:,5]):.2f} |')
big = [r for r in rows if r['a'] >= 1.5]
A = [r for r in big if not r['inT'] and r['H'] < 0.8]
B = [r for r in big if r['inT']]
C = [r for r in big if not r['inT'] and r['H'] >= 0.8]


# ---------------- 3. figures ----------------
def lg(I):
    return np.log(np.asarray(I, float) + 1)

def window(I, cy, cx, n):
    """n x n window centred at (cy, cx) (n odd), padded with NaN outside the image."""
    h = n // 2; out = np.full((n, n), np.nan)
    y0, x0 = cy - h, cx - h
    ys, xs = max(y0, 0), max(x0, 0); ye, xe = min(y0 + n, I.shape[0]), min(x0 + n, I.shape[1])
    out[ys-y0:ye-y0, xs-x0:xe-x0] = I[ys:ye, xs:xe]
    return out, (ye - ys) * (xe - xs) < n * n

def disp(win):
    """ln(raw+1) window -> 420x420 RGB, 1st-99.8th percentile of the window, bicubic."""
    v = win[np.isfinite(win)]; lo, hi = np.percentile(v, [1, 99.8])
    g = np.clip((np.nan_to_num(win, nan=lo) - lo) / max(hi - lo, 1e-9), 0, 1)
    im = Image.fromarray(g.astype(np.float32), mode='F').resize((PANEL, PANEL), Image.BICUBIC)
    a = (np.clip(np.asarray(im), 0, 1) * 255).astype(np.uint8)
    return np.stack([a] * 3, -1)

def edge(mask):
    """mask upsampled (nearest) to 420x420, 1-px inner boundary."""
    if not mask.any(): return np.zeros((PANEL, PANEL), bool)
    m = np.asarray(Image.fromarray(mask.astype(np.uint8) * 255).resize((PANEL, PANEL), Image.NEAREST)) > 127
    return m & ~ndi.binary_erosion(m, border_value=0)

def font(sz):
    try: return ImageFont.load_default(size=sz)
    except TypeError: return ImageFont.load_default()

GAP, TITLE = 10, 30
figs = []; problems = []
for k, r in enumerate(A, 1):
    w = f'w{r["i"]:02d}'; im = r['im']; v, rnd = im.split('_'); px = meta[(r['i'], im)]['px']
    I = np.load(f'{LAB}/data/{w}/{im}.npy', mmap_mode='r'); t = np.load(f'{LAB}/data/{w}/{im}_target.npz')
    cy, cx = int(round(r['cyf'])), int(round(r['cxf']))
    n10 = int(round(10 / px)) | 1; n40 = int(round(40 / px)) | 1
    w10, pad10 = window(I, cy, cx, n10); w40, pad40 = window(I, cy, cx, n40)
    m10, _ = window(t['mc_mask'], cy, cx, n10); r40, _ = window(t['region_mask'], cy, cx, n40)
    m10 = np.nan_to_num(m10) > 0; r40 = np.nan_to_num(r40) > 0
    if pad10 or pad40: problems.append(f'flat_{k:02d}: {"10 mm" if pad10 else "40 mm"} window extends past the image edge (padded, shown at the low display level)')
    p1 = disp(lg(w10)); p2 = p1.copy(); p2[edge(m10)] = (0, 255, 255)
    p3 = disp(lg(w40)); p3[edge(r40)] = (0, 255, 0)
    p3i = Image.fromarray(p3); d = ImageDraw.Draw(p3i); s = PANEL / n40
    c0 = (n40 // 2 - n10 // 2) * s; c1 = (n40 // 2 + n10 // 2 + 1) * s
    d.rectangle([c0, c0, c1, c1], outline=(255, 255, 0), width=1)
    W = 3 * PANEL + 2 * GAP
    fig = Image.new('RGB', (W, TITLE + PANEL), (255, 255, 255))
    for j, p in enumerate((Image.fromarray(p1), Image.fromarray(p2), p3i)):
        fig.paste(p, (j * (PANEL + GAP), TITLE))
    title = (f'#{k:02d}  {w} {v} {rnd}  (row {r["cy"]}, col {r["cx"]})  area {r["a"]:.2f} mm2  H {r["H"]:.2f}'
             f'   | panels: 10 mm, 10 mm + paint contours, 40 mm context')
    ImageDraw.Draw(fig).text((6, 6), title, fill=(0, 0, 0), font=font(16))
    fn = f'flat_{k:02d}_{w}_{v}_{rnd}_{r["cy"]}_{r["cx"]}.png'
    fig.save(f'{FIG}/{fn}'); figs.append(fn); r['fig'] = fn

# ---------------- 4. contact sheets ----------------
sheets = []
for s0 in range(0, len(figs), 5):
    grp = [Image.open(f'{FIG}/{f}') for f in figs[s0:s0 + 5]]
    Hs = sum(g.height for g in grp) + GAP * (len(grp) - 1)
    sh = Image.new('RGB', (grp[0].width, Hs), (128, 128, 128)); y = 0
    for g in grp: sh.paste(g, (0, y)); y += g.height + GAP
    assert sh.width <= 1300 and sh.height <= 2300, sh.size
    sn = len(sheets) + 1; sh.save(f'{FIG}/sheet_{sn}.png'); sheets.append(sh.size)
    for f in figs[s0:s0 + 5]: [r for r in A if r.get('fig') == f][0]['sheet'] = sn

# ---------------- 5. outputs ----------------
def img(r): v, rnd = r['im'].split('_'); return f'{v} {rnd}'
def dist(r): return '-' if not np.isfinite(r['dist_mm']) else f'{r["dist_mm"]:.1f}'
hdr = '| # | woman | image | centroid (row, col) | area mm2 | H | Feret L mm | perp W mm | major mm | minor mm | dist to target mm | target in image | target in counterpart |'
sep = '|' + '---|' * 13
def line(k, r):
    return (f'| {k} | w{r["i"]:02d} | {img(r)} | ({r["cy"]}, {r["cx"]}) | {r["a"]:.2f} | {r["H"]:.2f} | {r["feret_mm"]:.2f} | {r["perp_mm"]:.2f} '
            f'| {r["major_mm"]:.2f} | {r["minor_mm"]:.2f} | {dist(r)} | {"y" if r["tgt_img"] else "n"} | {"y" if r["tgt_cpart"] else "n"} |')

with open(RES + '.csv', 'w') as f:
    f.write('list,nn,woman,view,round,row,col,area_mm2,H,feret_max_mm,feret_perp_mm,major_axis_mm,minor_axis_mm,dist_to_target_mm,'
            'target_in_image,target_in_counterpart,figure,sheet\n')
    for lst, L in (('a', A), ('b', B), ('c', C)):
        for k, r in enumerate(L, 1):
            v, rnd = r['im'].split('_')
            f.write(f'{lst},{k},w{r["i"]:02d},{v},{rnd},{r["cy"]},{r["cx"]},{r["a"]:.4f},{r["H"]:.4f},{r["feret_mm"]:.3f},{r["perp_mm"]:.3f},'
                    f'{r["major_mm"]:.3f},{r["minor_mm"]:.3f},{"" if not np.isfinite(r["dist_mm"]) else round(r["dist_mm"], 2)},'
                    f'{int(r["tgt_img"])},{int(r["tgt_cpart"])},{r.get("fig", "")},{r.get("sheet", "")}\n')

TB = [r for r in big if r['inT']]; NB = [r for r in big if not r['inT']]
medT = np.median([r['H'] for r in TB]); medN = np.median([r['H'] for r in NB])
recA = [r for r in A if r['recent']]
O = []
O.append('# r2 flat strokes: large painted strokes outside target regions with low height H\n')
O.append('Script: reviews/S_scripts/r2_flat_strokes.py (computation of A, H, in/out copied verbatim from reviews/P2_height.py; '
         'P2_height.py not modified and not run). Data: data/w01..w38 only.\n')
O.append('## 1. Reproduction check\n')
O.append(f'All strokes kept by P\'s rules (area >= 0.1 mm2, ring >= 10 px): {len(rows)}.\n')
O.append(f'Area >= 1.5 mm2: target strokes (centroid in region_mask) n = {len(TB)}, median H = {medT:.3f}; '
         f'other strokes n = {len(NB)}, median H = {medN:.3f}. P reports n 26 / 155, medians 0.81 / 1.38.\n')
O.append(f'Other large strokes with H < 0.8: {len(A)} (P: 25); of these on recent images: {len(recA)} '
         f'of {len(set(r["i"] for r in recA))} women (P: eleven of nine women). '
         f'Prior-image ones whose recent counterpart has a target region: '
         + ', '.join(f'w{r["i"]:02d} {img(r)}' for r in A if not r['recent'] and r['tgt_cpart']) + '.\n')
O.append('Full size-class table as P prints it:\n')
O.append('| size mm2 | target n | target H q25/50/75 | other n | other H q25/50/75 | AUC P(H_t < H_o) | other n same women | AUC same women |')
O.append('|---|---|---|---|---|---|---|---|')
O += summ
O.append('\nColumns below: Feret L = max Feret diameter, perp W = extent perpendicular to it (pixel-corner convex hull); major/minor = '
         'ellipse-moment axis lengths; dist = Euclidean distance from centroid to nearest region_mask pixel of the same image '
         '("-" = no target region in this image; 0 = inside). "counterpart" = same view, other round.\n')
O.append(f'## 2a. Area >= 1.5 mm2, centroid outside target regions, H < 0.8 (n = {len(A)})\n')
O += [hdr, sep] + [line(k, r) for k, r in enumerate(A, 1)]
O.append(f'\n## 2b. Area >= 1.5 mm2, centroid inside target regions (n = {len(B)})\n')
O += [hdr, sep] + [line(k, r) for k, r in enumerate(B, 1)]
O.append(f'\n## 2c. Area >= 1.5 mm2, outside target regions, H >= 0.8, count by woman (n = {len(C)})\n')
O.append('| woman | recent | prior | total |'); O.append('|---|---|---|---|')
for i in sorted(set(r['i'] for r in C)):
    rr = [r for r in C if r['i'] == i]; nr = sum(r['recent'] for r in rr)
    O.append(f'| w{i:02d} | {nr} | {len(rr) - nr} | {len(rr)} |')
O.append(f'| all | {sum(r["recent"] for r in C)} | {sum(not r["recent"] for r in C)} | {len(C)} |')
O.append('\n## 3-4. Figures (reviews/S_fig/r2/flat/)\n')
O.append('Each figure: panel 1 = 10 mm window, ln(raw+1), 1st-99.8th percentile of window, bicubic to 420 px, no overlay; '
         'panel 2 = same + 1-px cyan boundary of every painted stroke (mc_mask) in the window; panel 3 = 40 mm context, '
         'same display rule, yellow box = 10 mm window, green = region_mask outline. Centre = rounded float centroid. No flip/rotation.\n')
O.append('| # | figure | sheet |'); O.append('|---|---|---|')
O += [f'| {k} | {r["fig"]} | sheet_{r["sheet"]}.png |' for k, r in enumerate(A, 1)]
O.append('\nSheets: ' + ', '.join(f'sheet_{j+1}.png {s[0]}x{s[1]}' for j, s in enumerate(sheets)) + '\n')
problems.append('Padded areas (outside the image) appear black in panel 3 (e.g. flat_08, right-hand strip).')
problems.append('P says three of the 25 are prior counterparts of targets (w03 MLO, w09 CC, w09 MLO). By the image-level criterion used here '
                '(recent image of the same view has a non-empty region_mask), 7 prior strokes qualify: '
                + ', '.join(f'#{k} w{r["i"]:02d} {img(r)}' for k, r in enumerate(A, 1) if not r['recent'] and r['tgt_cpart'])
                + '. P\'s exact criterion for "counterpart" is not stated in P2_height.py; no positional matching between rounds was done here.')
problems.append('Visual check (sheets 2 and 3 opened): in every figure inspected the listed stroke is at the centre of panels 1-2 and its '
                'cyan contour lies on a bright object. Where two listed strokes are within 10 mm of each other (#12/#13, #14/#15) both '
                'contours appear in each figure, the listed one being the centred one. #12 and #13 lie on low-contrast diffuse brightness '
                'rather than a sharply bounded object. In #06 and #08 (w15 CC recent and prior) the painted strokes lie on a straight '
                'horizontal bright band that crosses the whole 40 mm context window; reviewer to judge.')
O.append('## 5. Problems\n')
O += [f'- {p}' for p in problems] if problems else ['- none detected by the script.']
open(RES + '.md', 'w').write('\n'.join(O) + '\n')
print('\n'.join(O))
