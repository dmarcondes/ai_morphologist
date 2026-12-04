"""Reviewer E: contact sheets of operator calcifications / regions vs images and paint.
Read-only on the lab; writes only to /tmp/reviewE/crops/.
"""
import os, json, csv, math
import numpy as np
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
from PIL import Image, ImageDraw, ImageFont

LAB = '/lab'
DATA = f'{LAB}/data'
OUTS = f'{LAB}/organiser_runs/round_1/outputs'
OUT = '/tmp/reviewE/crops'
os.makedirs(OUT, exist_ok=True)
os.makedirs(f'{OUT}/E_regions', exist_ok=True)
WOMEN = [f'w{i:02d}' for i in range(1, 39)]
IMAGES = ['CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior']
SEED = 20261121
ST8 = np.ones((3, 3), bool)
LN12 = math.log(12)


def font(sz):
    try:
        return ImageFont.load_default(size=sz)
    except TypeError:
        return ImageFont.load_default()


F14, F16 = font(14), font(16)


def load(w, im):
    img = np.load(f'{DATA}/{w}/{im}.npy', mmap_mode='r')
    meta = json.load(open(f'{DATA}/{w}/{im}.json'))
    t = np.load(f'{DATA}/{w}/{im}_target.npz')
    o = np.load(f'{OUTS}/{w}/{im}.npz')
    return img, meta, t, o


def crop(a, cy, cx, h, w, fill=0):
    """crop a[cy-h//2 : cy-h//2+h, cx-w//2 : ...] with padding."""
    y0, x0 = cy - h // 2, cx - w // 2
    out = np.full((h, w), fill, dtype=a.dtype)
    ys, xs = max(y0, 0), max(x0, 0)
    ye, xe = min(y0 + h, a.shape[0]), min(x0 + w, a.shape[1])
    if ye > ys and xe > xs:
        out[ys - y0:ye - y0, xs - x0:xe - x0] = a[ys:ye, xs:xe]
    return out, y0, x0


def stretch(c):
    v = c.astype(np.float32)
    lo, hi = np.percentile(v, [1, 99.8])
    if hi <= lo:
        hi = lo + 1
    return (np.clip((v - lo) / (hi - lo), 0, 1) * 255).astype(np.uint8)


def outline(m):
    m = m.astype(bool)
    return m & ~ndi.binary_erosion(m, structure=ST8, border_value=0)


# ---------------------------------------------------------------- pass 1
calc_rows = []      # every mc row (any score), with dist/region info
strokes = []        # paint strokes >= 0.3 mm
region_rows = []    # E index
answered_by_img = {}
paint_women = {}

for w in WOMEN:
    paint_women[w] = False
    for im in IMAGES:
        img, meta, t, o = load(w, im)
        ps = float(meta['pixel_size_mm'])
        mcm = t['mc_mask'].astype(bool)
        rm = t['region_mask'].astype(bool)
        mc = np.asarray(o['mc'], float).reshape(-1, 3)
        thr = float(o['mc_threshold'])
        H, W = mcm.shape
        yy = np.clip(np.rint(mc[:, 0]).astype(int), 0, H - 1)
        xx = np.clip(np.rint(mc[:, 1]).astype(int), 0, W - 1)
        sc = mc[:, 2]
        ans = sc >= thr
        answered_by_img[(w, im)] = np.stack([yy[ans], xx[ans], sc[ans]], 1)
        has_paint = bool(mcm.any())
        paint_women[w] |= has_paint
        if has_paint:
            tree = cKDTree(np.argwhere(mcm))
            dist = tree.query(np.stack([yy, xx], 1))[0] if len(mc) else np.zeros(0)
            del tree
        else:
            dist = np.full(len(mc), np.inf)
        inreg = rm[yy, xx]
        for i in range(len(mc)):
            calc_rows.append(dict(woman=w, image=im, y=int(yy[i]), x=int(xx[i]), score=float(sc[i]),
                                  answered=bool(ans[i]), dist=float(dist[i]), in_region=bool(inreg[i]),
                                  img_has_paint=has_paint))
        # strokes
        if has_paint:
            lab, n = ndi.label(mcm, structure=ST8)
            areas = np.bincount(lab.ravel(), minlength=n + 1)
            objs = ndi.find_objects(lab)
            near = dist <= 6.0
            ny, nx, nsc, nans = yy[near], xx[near], sc[near], ans[near]
            for k in range(1, n + 1):
                eqd = 2 * math.sqrt(areas[k] / math.pi) * ps
                if eqd < 0.3:
                    continue
                sl = objs[k - 1]
                y0, y1 = max(sl[0].start - 7, 0), min(sl[0].stop + 7, H)
                x0, x1 = max(sl[1].start - 7, 0), min(sl[1].stop + 7, W)
                sub = lab[y0:y1, x0:x1] == k
                sel = (ny >= y0) & (ny < y1) & (nx >= x0) & (nx < x1)
                any6, best, ans6 = 0, np.nan, 0
                if sel.any():
                    le = ndi.distance_transform_edt(~sub)
                    d = le[ny[sel] - y0, nx[sel] - x0]
                    m6 = d <= 6.0
                    any6 = int(m6.sum())
                    if any6:
                        best = float(nsc[sel][m6].max())
                        ans6 = int(nans[sel][m6].sum())
                cy, cx = ndi.center_of_mass(sub)
                strokes.append(dict(woman=w, image=im, y=int(round(cy + y0)), x=int(round(cx + x0)),
                                    area_px=int(areas[k]), eqdiam_mm=eqd, n_answered_6px=ans6,
                                    n_mcrows_6px=any6, best_score_6px=best,
                                    in_region=bool(rm[int(round(cy + y0)), int(round(cx + x0))])))
            del lab
        # ------------------------------------------------ E: regions on recent images
        if im.endswith('recent'):
            rl = np.asarray(o['region_labels'])
            rsc = np.asarray(o['region_scores'], float).ravel()
            rthr = float(o['region_threshold'])
            tlab, nt = ndi.label(rm, structure=ST8)
            tcent = ndi.center_of_mass(rm, tlab, range(1, nt + 1)) if nt else []
            tdist_maps = [None] * nt
            # answer regions
            aregs = []
            for k in range(1, len(rsc) + 1):
                if rsc[k - 1] < rthr:
                    continue
                m = rl == k
                if not m.any():
                    continue
                cy, cx = ndi.center_of_mass(m)
                aregs.append(dict(k=k, score=float(rsc[k - 1]), cy=cy, cx=cx))
            # distance from each answer centroid to each target (mm)
            tpix = [np.argwhere(tlab == j + 1) for j in range(nt)] if nt else []
            for a in aregs:
                ds = []
                py_, px_ = int(round(a['cy'])), int(round(a['cx']))
                for j in range(nt):
                    if tlab[py_, px_] == j + 1:
                        ds.append(0.0)
                    else:
                        q = tpix[j]
                        ds.append(float(np.sqrt(((q[:, 0] - py_) ** 2 + (q[:, 1] - px_) ** 2).min())) * ps)
                a['dists'] = ds
                if nt:
                    j = int(np.argmin(ds))
                    a['nearest'] = j + 1
                    a['nearest_mm'] = ds[j]
                    a['cand'] = ds[j] <= 2.0
                else:
                    a['nearest'], a['nearest_mm'], a['cand'] = 0, np.inf, False
            found_by = {}
            for a in sorted(aregs, key=lambda a: -a['score']):
                a['found'] = 0
                if a['cand'] and a['nearest'] not in found_by:
                    found_by[a['nearest']] = a['k']
                    a['found'] = a['nearest']
            if aregs or nt:
                full = np.asarray(img)
                half = int(round(24.0 / ps)) // 2
                side = 2 * half + 1
                ansd = answered_by_img[(w, im)]
                amask = np.isin(rl, [a['k'] for a in aregs]) & (rl > 0)

                def render(cy, cx, title, fname):
                    cy, cx = int(round(cy)), int(round(cx))
                    c, y0, x0 = crop(full, cy, cx, side, side)
                    g = stretch(c)
                    tm = crop(rm, cy, cx, side, side)[0]
                    am = crop(amask, cy, cx, side, side)[0]
                    pm = crop(mcm, cy, cx, side, side)[0]
                    rgb = np.stack([g] * 3, -1)
                    ov = rgb.copy()
                    ov[outline(pm)] = (255, 0, 0)
                    ov[outline(tm)] = (255, 255, 0)
                    ov[outline(am)] = (0, 255, 0)
                    scale = 1
                    if side > 700:
                        scale = 700 / side
                    pa = Image.fromarray(rgb)
                    pb = Image.fromarray(ov)
                    if scale < 1:
                        nsz = (int(side * scale), int(side * scale))
                        pa, pb = pa.resize(nsz, Image.LANCZOS), pb.resize(nsz, Image.LANCZOS)
                    S = pa.size[0]
                    canvas = Image.new('RGB', (2 * S + 10, S + 44), (0, 0, 0))
                    canvas.paste(pa, (0, 44))
                    canvas.paste(pb, (S + 10, 44))
                    d = ImageDraw.Draw(canvas)
                    sel = (ansd[:, 0] >= y0) & (ansd[:, 0] < y0 + side) & (ansd[:, 1] >= x0) & (ansd[:, 1] < x0 + side)
                    r = max(3 * scale, 2)
                    for py, px, _ in ansd[sel]:
                        qy, qx = (py - y0) * scale + 44, (px - x0) * scale + S + 10
                        d.ellipse([qx - r, qy - r, qx + r, qy + r], outline=(0, 255, 255))
                    d.text((4, 2), title, fill=(255, 255, 255), font=F16)
                    d.text((4, 22), f'24 mm crop, {ps} mm/px, scale {scale:.2f}; yellow=target, green=answer region, '
                                     f'red=paint, cyan=answered calcs', fill=(180, 180, 180), font=F14)
                    canvas.save(f'{OUT}/E_regions/{fname}')

                for a in aregs:
                    if a['found']:
                        status = f"found target T{a['found']} ({a['nearest_mm']:.2f} mm)"
                    elif a['cand']:
                        status = f"FALSE (target T{a['nearest']} at {a['nearest_mm']:.2f} mm taken by higher score)"
                    elif nt:
                        status = f"FALSE (nearest target T{a['nearest']} at {a['nearest_mm']:.1f} mm)"
                    else:
                        status = 'FALSE (no target on image)'
                    fn = f'{w}_{im}_answer{a["k"]}.png'
                    render(a['cy'], a['cx'], f'{w} {im}  answer region A{a["k"]}  score {a["score"]:.3f} / {status}', fn)
                    region_rows.append(dict(file=f'E_regions/{fn}', woman=w, image=im, kind='answer', id=a['k'],
                                            cy=round(a['cy'], 1), cx=round(a['cx'], 1), score=a['score'],
                                            status='found' if a['found'] else 'FALSE',
                                            target=a['found'] or '', nearest_target=a['nearest'],
                                            nearest_target_mm=round(a['nearest_mm'], 3)))
                for j in range(nt):
                    cy, cx = tcent[j]
                    if (j + 1) in found_by:
                        kk = found_by[j + 1]
                        sc_ = [a['score'] for a in aregs if a['k'] == kk][0]
                        status = f'found by answer A{kk} (score {sc_:.3f})'
                    else:
                        kk, sc_ = '', ''
                        status = 'MISSED'
                    fn = f'{w}_{im}_target{j + 1}.png'
                    render(cy, cx, f'{w} {im}  target region T{j + 1} / {status}', fn)
                    region_rows.append(dict(file=f'E_regions/{fn}', woman=w, image=im, kind='target', id=j + 1,
                                            cy=round(cy, 1), cx=round(cx, 1), score=sc_,
                                            status='found' if kk else 'MISSED', target=j + 1,
                                            nearest_target='', nearest_target_mm=''))
                del full
        print(w, im, len(mc), int(ans.sum()), has_paint, flush=True)

# ---------------------------------------------------------------- selection
rng = np.random.default_rng(SEED)
ansrows = [r for r in calc_rows if r['answered']]


def sample(rows, n):
    if len(rows) <= n:
        return list(rows)
    idx = np.sort(rng.choice(len(rows), n, replace=False))
    return [rows[i] for i in idx]


A_pool = [r for r in ansrows if r['img_has_paint'] and r['dist'] > 6]
A_bins = [('A1', LN12, 6), ('A2', 6, 12), ('A3', 12, np.inf)]
A_sets = {}
for name, lo, hi in A_bins:
    A_sets[name] = sample([r for r in A_pool if lo <= r['score'] < hi], 20)
nopaint_women = [w for w in WOMEN if not paint_women[w]]
B_pool = [r for r in ansrows if r['woman'] in nopaint_women]
B = sample(B_pool, 60)
C_pool = [r for r in ansrows if r['dist'] <= 2]
C = sample(C_pool, 30)
D_pool = [s for s in strokes if s['n_answered_6px'] == 0]
D = sample(D_pool, 60)

# ---------------------------------------------------------------- render A-D
CS, UP = 49, 4
P = CS * UP


def crop_pair(full, mcm, ansd, cy, cx):
    c, y0, x0 = crop(full, cy, cx, CS, CS)
    g = stretch(c)
    g = np.kron(g, np.ones((UP, UP), np.uint8))
    rgb = np.stack([g] * 3, -1)
    pm = np.kron(crop(mcm, cy, cx, CS, CS)[0].astype(np.uint8), np.ones((UP, UP), np.uint8))
    ov = rgb.copy()
    ov[outline(pm)] = (255, 0, 0)
    a, b = Image.fromarray(rgb), Image.fromarray(ov)
    c0 = CS // 2 * UP + UP / 2
    for im_ in (a, b):
        d = ImageDraw.Draw(im_)
        for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            d.line([c0 + dx * 8 * UP, c0 + dy * 8 * UP, c0 + dx * 12 * UP, c0 + dy * 12 * UP],
                   fill=(255, 160, 0), width=2)
    d = ImageDraw.Draw(b)
    sel = (ansd[:, 0] >= y0) & (ansd[:, 0] < y0 + CS) & (ansd[:, 1] >= x0) & (ansd[:, 1] < x0 + CS)
    r = 3 * UP
    for py, px, _ in ansd[sel]:
        qy, qx = (py - y0) * UP + UP / 2, (px - x0) * UP + UP / 2
        d.ellipse([qx - r, qy - r, qx + r, qy + r], outline=(0, 255, 255), width=1)
    return a, b


def make_sheets(prefix, rows, per_sheet, ncols=4, kind='calc', title='', ioff=0):
    """renders rows in chunks; returns list of (png, csv, n)."""
    # group renders by image to load each once
    tiles = {}
    by_img = {}
    for i, r in enumerate(rows):
        by_img.setdefault((r['woman'], r['image']), []).append(i)
    for (w, im), ids in by_img.items():
        full = np.asarray(np.load(f'{DATA}/{w}/{im}.npy', mmap_mode='r'))
        mcm = np.load(f'{DATA}/{w}/{im}_target.npz')['mc_mask'].astype(bool)
        for i in ids:
            r = rows[i]
            tiles[i] = crop_pair(full, mcm, answered_by_img[(w, im)], r['y'], r['x'])
        del full, mcm
    out = []
    LH = 34
    cw, ch = 2 * P + 6 + 14, P + LH + 10
    nsheets = max(1, math.ceil(len(rows) / per_sheet))
    for s in range(nsheets):
        chunk = list(range(s * per_sheet, min(len(rows), (s + 1) * per_sheet)))
        nrows = math.ceil(len(chunk) / ncols)
        Wd, Ht = ncols * cw + 10, nrows * ch + 40
        assert Wd <= 2000 and Ht <= 2600, (Wd, Ht)
        sheet = Image.new('RGB', (Wd, Ht), (20, 20, 20))
        d = ImageDraw.Draw(sheet)
        d.text((10, 8), f'{title}  (sheet {s + 1}/{nsheets}; left raw, right paint=red, answered=cyan; '
                        f'49x49 px x4, ticks r=8-12 px)', fill=(255, 255, 255), font=F16)
        sname = f'{prefix}_sheet{s + 1}' if nsheets > 1 else prefix
        with open(f'{OUT}/{sname}.csv', 'w', newline='') as fh:
            if kind == 'calc':
                cols = ['index', 'woman', 'image', 'y', 'x', 'score', 'dist_to_paint_px', 'in_target_region']
            else:
                cols = ['index', 'woman', 'image', 'y', 'x', 'area_px', 'eqdiam_mm', 'any_mcrow_within_6px',
                        'n_mcrows_within_6px', 'best_score_within_6px', 'dist_to_paint_px', 'in_target_region']
            wr = csv.writer(fh)
            wr.writerow(cols)
            for j, i in enumerate(chunk):
                r = rows[i]
                gx, gy = 10 + (j % ncols) * cw, 40 + (j // ncols) * ch
                a, b = tiles[i]
                lab_ = f'{prefix.split("_")[0]}{i + 1 + ioff:02d}'
                if kind == 'calc':
                    dtxt = 'nopaint' if not np.isfinite(r['dist']) else f"{r['dist']:.1f}"
                    info = f"{r['woman']} {r['image']} s={r['score']:.2f} d={dtxt} {'R' if r['in_region'] else ''}"
                    wr.writerow([lab_, r['woman'], r['image'], r['y'], r['x'], f"{r['score']:.4f}",
                                 dtxt, 'y' if r['in_region'] else 'n'])
                else:
                    bs = '' if np.isnan(r['best_score_6px']) else f"{r['best_score_6px']:.3f}"
                    info = (f"{r['woman']} {r['image']} {r['eqdiam_mm']:.2f}mm best={bs or '-'} "
                            f"{'R' if r['in_region'] else ''}")
                    wr.writerow([lab_, r['woman'], r['image'], r['y'], r['x'], r['area_px'], f"{r['eqdiam_mm']:.3f}",
                                 'y' if r['n_mcrows_6px'] else 'n', r['n_mcrows_6px'], bs, '0.0',
                                 'y' if r['in_region'] else 'n'])
                d.text((gx, gy), lab_, fill=(255, 255, 0), font=F16)
                d.text((gx + 48, gy + 2), info, fill=(200, 200, 200), font=F14)
                sheet.paste(a, (gx, gy + LH - 12))
                sheet.paste(b, (gx + P + 6, gy + LH - 12))
        sheet.save(f'{OUT}/{sname}.png')
        out.append((f'{sname}.png', f'{sname}.csv', len(chunk), (Wd, Ht)))
    return out


results = {}
off = 0
A_all = A_sets['A1'] + A_sets['A2'] + A_sets['A3']
# A: one sheet per stratum, indices continuous A01..A60
resA = []
for bi, (name, lo, hi) in enumerate(A_bins):
    rows = A_sets[name]
    # make_sheets numbers from 1 within call; to keep global numbering pad with offset
    res = make_sheets(f'A_far_from_paint_{name}', rows, 20, title=f'A ({name}): answered calcs >6 px from paint, '
                      f'score in [{lo:.3f},{hi})', ioff=20 * bi)
    resA += [(r, name, lo, hi) for r in res]
results['B'] = make_sheets('B_nopaint_women', B, 32, title=f'B: answered calcs, women with no paint {nopaint_women}')
results['C'] = make_sheets('C_on_paint', C, 32, title='C: answered calcs within 2 px of paint (reference)')
results['D'] = make_sheets('D_unanswered_strokes', D, 32, kind='stroke',
                           title='D: paint strokes >=0.3 mm eq.diam with no answer within 6 px (centre = stroke centroid)')

with open(f'{OUT}/E_regions_index.csv', 'w', newline='') as fh:
    cols = ['file', 'woman', 'image', 'kind', 'id', 'cy', 'cx', 'score', 'status', 'target', 'nearest_target',
            'nearest_target_mm']
    wr = csv.DictWriter(fh, cols)
    wr.writeheader()
    for r in region_rows:
        wr.writerow(r)

# ---------------------------------------------------------------- INDEX.md
nA = sum(1 for r in region_rows if r['kind'] == 'answer')
nAF = sum(1 for r in region_rows if r['kind'] == 'answer' and r['status'] == 'FALSE')
nT = sum(1 for r in region_rows if r['kind'] == 'target')
nTM = sum(1 for r in region_rows if r['kind'] == 'target' and r['status'] == 'MISSED')
L = ['# Reviewer E crop sheets', '',
     f'Source: organiser_runs/round_1 outputs, data/ targets. Seed {SEED}. Answer = score >= mc_threshold (ln 12). '
     'Distances to paint in px (Euclidean, to nearest mc_mask pixel). A-D crops: 49x49 px at full res, x4 nearest, '
     'per-crop stretch 1-99.8 pct; left raw with orange ticks at r=8-12 px, right with paint outline red and answered '
     'calcs cyan (r=3 px). Tile label: index, woman, image, score, d=distance to paint, R = inside target region.', '',
     '## Pools', '',
     f'- answered calcs total: {len(ansrows)}; on images with paint and >6 px from paint: {len(A_pool)} '
     f'(by stratum: ' + ', '.join(f"{n}={sum(1 for r in A_pool if lo <= r['score'] < hi)}" for n, lo, hi in A_bins) + ')',
     f'- women with no paint on any of the four images: {nopaint_women}; answered calcs there: {len(B_pool)}',
     f'- answered calcs within 2 px of paint: {len(C_pool)}',
     f'- paint strokes (8-conn) with eq. diameter >= 0.3 mm: {len(strokes)}; with no answer within 6 px: {len(D_pool)} '
     f'(of which with any mc row within 6 px: {sum(1 for s in D_pool if s["n_mcrows_6px"])})', '',
     '## Sheets', '']
for (png, cs, n, sz), name, lo, hi in resA:
    L.append(f'- `{png}` / `{cs}`: A {name}, {n} answered calcs >6 px from paint on painted images, '
             f'score in [{lo:.3f}, {hi}) ({sz[0]}x{sz[1]})')
for key, desc in [('B', f'answered calcs in no-paint women {nopaint_women}'),
                  ('C', 'answered calcs within 2 px of paint (reference)'),
                  ('D', 'paint strokes >=0.3 mm with no answer within 6 px; CSV has any mc row within 6 px and best score')]:
    for png, cs, n, sz in results[key]:
        L.append(f'- `{png}` / `{cs}`: {key}, {n} {desc} ({sz[0]}x{sz[1]})')
L += [f'- `E_regions/*.png` + `E_regions_index.csv`: E, one PNG per region on recent images: {nA} answer regions '
      f'(score >= region_threshold; {nAF} FALSE, {nA - nAF} found a target) and {nT} target regions '
      f'({nTM} missed, {nT - nTM} found). 24 mm crops at full resolution, raw | overlay '
      '(yellow target, green answer region, red paint, cyan answered calcs). Matching per PROBLEM.md: answer centroid '
      'to nearest target (distance to region, 0 inside), <= 2 mm, one-to-one, highest score wins.', '']
open(f'{OUT}/INDEX.md', 'w').write('\n'.join(L))
print('\n'.join(L))
