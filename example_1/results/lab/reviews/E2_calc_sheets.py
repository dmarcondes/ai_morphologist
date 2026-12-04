"""E2_calc_sheets.py (reviewer E, round 2 helper): calcification evidence pack, part B (sheets). Needs the CSVs of E2_calc_counts.py.
Read-only on the lab; writes /tmp/reviewE2/calc/sheets/*.png, *_index.csv. Tiles: raw crop stretched to its own 1st-99.5th percentile
(pixels inside the array only; outside the array = dark purple), nearest-neighbour upsampling by an integer factor (box downsampling for
crops larger than the tile); overlay tile: paint contour green, target region contour yellow, round-2 answers red circles (r = 3 display
px; score printed for the centre one), round-1 answers blue dots; context tile: raw, orange cross at the item only."""
import os, csv, math, json
import numpy as np
from scipy import ndimage as ndi
from PIL import Image, ImageDraw, ImageFont

L = '/lab'; C = '/tmp/reviewE2/calc'; OUT = f'{C}/sheets'; os.makedirs(OUT, exist_ok=True)
UNPAINTED = ['w04', 'w06', 'w13', 'w29']; LN7 = math.log(7)
T = 250; GAP = 6; HEAD = 36; SW = 1600
F13 = ImageFont.load_default(size=13); F16 = ImageFont.load_default(size=16)


def rcsv(fn):
    return list(csv.DictReader(open(f'{C}/{fn}')))


S = rcsv('strokes.csv'); A1 = rcsv('answers_r1.csv'); A2 = rcsv('answers_r2.csv')
ANS = {1: {}, 2: {}}
for k, A in ((1, A1), (2, A2)):
    for a in A: ANS[k].setdefault((a['woman'], a['image']), []).append((int(a['y']), int(a['x']), float(a['score'])))
ANS = {k: {kk: np.array(v) for kk, v in d.items()} for k, d in ANS.items()}
_cache = {}


def img(w, im):
    if (w, im) not in _cache:
        if len(_cache) > 6: _cache.pop(next(iter(_cache)))
        t = np.load(f'{L}/data/{w}/{im}_target.npz')
        _cache[(w, im)] = (np.load(f'{L}/data/{w}/{im}.npy', mmap_mode='r'), t['mc_mask'].astype(bool),
                           t['region_mask'].astype(bool) if im.endswith('recent') else None,
                           float(json.load(open(f'{L}/data/{w}/{im}.json'))['pixel_size_mm']))
    return _cache[(w, im)]


def crop(a, cy, cx, n, fill=0):
    y0, x0 = cy - n // 2, cx - n // 2
    out = np.full((n, n), fill, dtype=a.dtype); inside = np.zeros((n, n), bool)
    ys, xs, ye, xe = max(y0, 0), max(x0, 0), min(y0 + n, a.shape[0]), min(x0 + n, a.shape[1])
    if ye > ys and xe > xs:
        out[ys - y0:ye - y0, xs - x0:xe - x0] = a[ys:ye, xs:xe]; inside[ys - y0:ye - y0, xs - x0:xe - x0] = True
    return out, inside, y0, x0


def gray(c, inside):
    v = c.astype(np.float32); lo, hi = np.percentile(v[inside], [1, 99.5]) if inside.any() else (0, 1)
    g = (np.clip((v - lo) / max(hi - lo, 1e-6), 0, 1) * 255).astype(np.uint8)
    rgb = np.stack([g] * 3, -1); rgb[~inside] = (45, 0, 60)
    return rgb


def outline(m):
    return m & ~ndi.binary_erosion(m, structure=np.ones((3, 3), bool), border_value=0)


def cross(d, c0):
    for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        d.line([c0 + dx * 7, c0 + dy * 7, c0 + dx * 16, c0 + dy * 16], fill=(255, 150, 0), width=2)


def tiles(it, mm, ctx_mm=None):
    """it: dict woman,image,y,x[,score]. Returns list of PIL tiles: raw, overlay[, context]."""
    w, im, cy, cx = it['woman'], it['image'], int(it['y']), int(it['x'])
    a, pm, rm, px = img(w, im)
    n = int(round(mm / px)) | 1; c, ins, y0, x0 = crop(a, cy, cx, n); k = max(1, T // n)
    raw = np.kron(gray(c, ins), np.ones((k, k, 1), np.uint8)); D = n * k
    ov = raw.copy()
    if rm is not None:
        ov[outline(np.kron(crop(rm, cy, cx, n)[0], np.ones((k, k), bool)))] = (255, 255, 0)
    ov[outline(np.kron(crop(pm, cy, cx, n)[0], np.ones((k, k), bool)))] = (0, 255, 0)
    ra, ro = Image.fromarray(raw), Image.fromarray(ov); d = ImageDraw.Draw(ro)
    for r, col in ((1, (60, 140, 255)), (2, (255, 40, 40))):
        P = ANS[r].get((w, im), np.zeros((0, 3)))
        sel = P[(P[:, 0] >= y0) & (P[:, 0] < y0 + n) & (P[:, 1] >= x0) & (P[:, 1] < x0 + n)] if len(P) else P
        for py, pxx, s in sel:
            qy, qx = (py - y0 + .5) * k, (pxx - x0 + .5) * k
            if r == 1: d.ellipse([qx - 2, qy - 2, qx + 2, qy + 2], fill=col)
            else: d.ellipse([qx - 3, qy - 3, qx + 3, qy + 3], outline=col, width=1)
        if r == 2 and 'score' in it and len(sel):
            j = np.argmin((sel[:, 0] - cy) ** 2 + (sel[:, 1] - cx) ** 2)
            if abs(sel[j, 0] - cy) + abs(sel[j, 1] - cx) <= 2:
                qy, qx = (sel[j, 0] - y0 + .5) * k, (sel[j, 1] - x0 + .5) * k
                d.text((min(qx + 6, D - 40), max(qy - 18, 0)), f'{sel[j, 2]:.2f}', fill=(255, 80, 80), font=F13)
    out = [ra, ro]
    if ctx_mm:
        n2 = int(round(ctx_mm / px)) | 1; c2, ins2, _, _ = crop(a, cy, cx, n2); g2 = gray(c2, ins2)
        if n2 <= T:
            k2 = max(1, T // n2); ci = Image.fromarray(np.kron(g2, np.ones((k2, k2, 1), np.uint8))); c0 = (n2 // 2 + .5) * k2
        else:
            ci = Image.fromarray(g2).resize((T, T), Image.BOX); c0 = (n2 // 2 + .5) * T / n2
        cross(ImageDraw.Draw(ci), c0); out.append(ci)
    return out, n, k


def sheets(name, items, mm, ctx_mm, title, label):
    """items: dicts with woman,image,y,x and 'line2'. ctx -> triplets (8 per sheet), else pairs (12 per sheet)."""
    nt = 3 if ctx_mm else 2; per = 24 // nt; iw = nt * T + (nt - 1) * GAP; ncol = max(1, (SW - 20) // (iw + 16))
    files = []; idx = []
    for s0 in range(0, len(items), per):
        ch = items[s0:s0 + per]; nrow = math.ceil(len(ch) / ncol)
        sh = Image.new('RGB', (ncol * (iw + 16) + 20, 56 + nrow * (T + HEAD + 14)), (18, 18, 18)); d = ImageDraw.Draw(sh)
        sn = f'{name}_{s0 // per + 1}.png'
        d.text((10, 6), f'{title}   [{sn}, {len(items)} items]', fill=(255, 255, 255), font=F16)
        leg = f'per item: raw {mm} mm crop | overlay (green paint, yellow target region, red o round-2 answers, blue dots round-1 answers)'
        d.text((10, 28), leg + (f' | {ctx_mm} mm context (orange cross)' if ctx_mm else ''), fill=(180, 180, 180), font=F13)
        for j, it in enumerate(ch):
            tid = f'{label}-{s0 + j + 1:02d}'; tl, n, k = tiles(it, mm, ctx_mm)
            gx, gy = 10 + (j % ncol) * (iw + 16), 56 + (j // ncol) * (T + HEAD + 14)
            d.text((gx, gy), f"{tid}  {it['woman']} {it['image']}  y={it['y']} x={it['x']}", fill=(255, 255, 0), font=F13)
            d.text((gx, gy + 17), it['line2'], fill=(210, 210, 210), font=F13)
            for q, t_ in enumerate(tl): sh.paste(t_, (gx + q * (T + GAP), gy + HEAD))
            idx.append(dict(tile=tid, sheet=sn, **{kk: it[kk] for kk in it if kk != 'line2'}))
        sh.save(f'{OUT}/{sn}'); files.append((sn, sh.size, len(ch)))
    with open(f'{OUT}/{name}_index.csv', 'w', newline='') as f:
        cols = list(dict.fromkeys(kk for r in idx for kk in r)); wr = csv.DictWriter(f, cols); wr.writeheader(); [wr.writerow(r) for r in idx]
    return files


def sline(s):
    return (f"d={float(s['diam_mm']):.2f} mm  {s['split']}  best r2 {float(s['best_r2']):.2f} r1 {float(s['best_r1']):.2f}"
            f"  found r1/r2 {s['found_r1']}/{s['found_r2']}")


def aline(a, r1=None):
    dp = a['d_paint_px']; return (f"score {float(a['score']):.2f}  d_paint {dp} px  border {float(a['d_border_mm']):.1f} mm"
                                  f"{'  REG' if a['in_region'] == '1' else ''}{'  tied' if a['promoted_value'] == '1' else ''}")


R = {}
# S1
big = [s for s in S if float(s['diam_mm']) >= 1.5 and s['found_r2'] == '0']
R['S1'] = sheets('S1_unanswered_big', [dict(s, line2=sline(s)) for s in big], 8, 24,
                 'S1: strokes >= 1.5 mm with no round-2 answer within 4 px (centre = stroke centroid pixel)', 'S1')
# S2
rng = np.random.default_rng(2)
lost = [s for s in S if s['found_r1'] == '1' and s['found_r2'] == '0' and 0.3 <= float(s['diam_mm']) < 1]
pick = []
for inside in ('1', '0'):
    pool = [s for s in lost if s['inside_region'] == inside]
    pick += [pool[i] for i in sorted(rng.choice(len(pool), min(20, len(pool)), replace=False))]
R['S2'] = sheets('S2_lost_0.3-1mm', [dict(s, line2=sline(s)) for s in pick], 4, None,
                 f'S2: strokes 0.3-1 mm found in round 1, lost in round 2 ({sum(s["inside_region"] == "1" for s in lost)} inside target regions, '
                 f'{sum(s["inside_region"] == "0" for s in lost)} outside: all shown)', 'S2')
# S3
rng = np.random.default_rng(2)
away = [a for a in A2 if a['on_paint'] == '0']; pick = []; pools = {}
for lo, hi in ((LN7, 4), (4, 8), (8, 15), (15, 1e9)):
    band = [a for a in away if lo <= float(a['score']) < hi]
    rec = [a for a in band if a['recent'] == '1']; pri = [a for a in band if a['recent'] == '0']
    nr = min(len(rec), max(6, 12 - len(pri))); np_ = min(len(pri), 12 - nr)
    pools[(round(lo, 3), hi)] = (len(rec), len(pri), nr, np_)
    pick += [rec[i] for i in sorted(rng.choice(len(rec), nr, replace=False))] + [pri[i] for i in sorted(rng.choice(len(pri), np_, replace=False))]
R['S3'] = sheets('S3_away_from_paint', [dict(a, line2=aline(a)) for a in pick], 4, 16,
                 'S3: round-2 answers > 6 px from paint, 12 per score band [ln7,4) [4,8) [8,15) >=15, recent then prior (seed 2)', 'S3')
# S4
bord = [a for a in A2 if float(a['d_border_mm']) < 1.5]
R['S4'] = sheets('S4_border', [dict(a, line2=aline(a)) for a in bord], 6, 24, 'S4: round-2 answers within 1.5 mm of the array border', 'S4')
# S5
up = [a for a in A2 if a['woman'] in UNPAINTED]
if len(up) > 60:
    rng = np.random.default_rng(2); up = [up[i] for i in sorted(rng.choice(len(up), 60, replace=False))]
R['S5'] = sheets('S5_unpainted_women', [dict(a, line2=aline(a)) for a in up], 4, None,
                 'S5: round-2 answers in the unpainted women w04 w06 w13 w29 (all)', 'S5')
lines = ['# Calcification evidence pack (reviewer E2 helper)', '',
         'Scripts: reviews/E2_calc_counts.py (part A: counts.md and CSVs in this directory), reviews/E2_calc_sheets.py (part B: sheets/).',
         'Tiles: raw crop stretched to its own 1st-99.5th percentile (array pixels only; outside the array = dark purple), nearest-neighbour '
         'upsampling by an integer factor to ~250 px (box downsampling for crops larger than that); overlay tile: paint contour green, target '
         'region contour yellow (recent images), round-2 answers red circles r = 3 display px (score of the centre one printed), round-1 answers '
         'blue dots; context tile: raw with an orange cross. Tile line 2: score, distance to paint (px), distance to array border (mm), REG = in '
         'target region, tied = carries a promoted-member value; for strokes: diameter, split, best mc score within 4 px r2/r1 (-99 none).', '',
         '## CSVs', '', '- strokes.csv: every stroke (8-conn component of mc_mask) with diameter, split, found/best per round',
         '- answers_r1.csv, answers_r2.csv: every answer with distance to paint, border, chest wall (CC), region, tied flag',
         '- lost_gained.csv (A2), big_unfound_r2.csv (A3), border.csv and chestwall.csv (A5), cc_side.csv (chest-wall side per CC image)', '',
         '## Sheets (sheets/)', '']
for key, desc in (('S1', 'round-2 unanswered strokes >= 1.5 mm, 8 mm crop + 24 mm context'),
                  ('S2', 'lost strokes 0.3-1 mm, 4 mm crop (fewer than 20 per stratum exist: all shown)'),
                  ('S3', f'48 round-2 answers > 6 px from paint by score band, 4 mm + 16 mm context'),
                  ('S4', 'all round-2 answers < 1.5 mm from the array border, 6 mm + 24 mm context'),
                  ('S5', 'all round-2 answers in w04 w06 w13 w29, 4 mm crop')):
    for sn, sz, nn in R[key]: lines.append(f'- `sheets/{sn}` ({sz[0]}x{sz[1]}, {nn} items): {desc}')
    lines.append(f'  index: `sheets/{R[key][0][0].rsplit("_", 1)[0]}_index.csv`' if R[key] else f'- {key}: no items')
lines += ['', 'S3 pools per score band (lo, hi): (recent available, prior available, recent picked, prior picked): ' +
          '; '.join(f'[{lo}, {hi}): {v}' for (lo, hi), v in pools.items())]
open(f'{C}/README.md', 'w').write('\n'.join(lines) + '\n'); print('\n'.join(lines))
