"""E1 crops: error table and tile sheets of the round_1 operator errors. Read-only on the lab; writes /tmp/revE_crops/."""
import json, csv, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
LAB = '/lab'
OUT = '/tmp/revE_crops'
os.makedirs(OUT, exist_ok=True)
ids = [f'f{i:04d}' for i in range(1, 218)]
SESS = ['morning', 'noon', 'afternoon']
CLS = ['ap_plastic', 'ap_metal', 'at_plastic', 'at_metal']

def dist_box(y, x, b):
    b = np.asarray(b, float).reshape(-1, 4)
    dy = np.maximum(np.maximum(b[:, 0] - y, 0), y - b[:, 2])
    dx = np.maximum(np.maximum(b[:, 1] - x, 0), x - b[:, 3])
    return np.hypot(dy, dx)

def greedy(pts, boxes, tol=2.0):
    assign = -np.ones(len(pts), int); taken = -np.ones(len(boxes), int)
    if len(boxes) == 0: return assign, taken
    cy = (boxes[:, 0] + boxes[:, 2]) / 2; cx = (boxes[:, 1] + boxes[:, 3]) / 2
    for i in np.argsort(-pts[:, 2], kind='stable'):
        y, x = pts[i, :2]
        ok = (dist_box(y, x, boxes) <= tol) & (taken < 0)
        if ok.any():
            c = np.nonzero(ok)[0]; j = c[np.argmin((cy[c] - y) ** 2 + (cx[c] - x) ** 2)]
            assign[i] = j; taken[j] = i
    return assign, taken

frames = {}
misses, falses, founds = [], [], []
for f in ids:
    sess = json.load(open(f'{LAB}/data/{f}/frame.json'))['time_of_day']
    t = np.load(f'{LAB}/data/{f}/frame_target.npz')
    boxes = np.asarray(t['boxes'], float).reshape(-1, 4); cls = [str(c) for c in t['classes']]
    o = np.load(f'{LAB}/organiser_runs/round_1/outputs/{f}.npz')
    M = np.asarray(o['mines'], float).reshape(-1, 3); thr = float(o['threshold'])
    A = M[M[:, 2] >= thr]
    assign, taken = greedy(A, boxes)
    frames[f] = dict(sess=sess, boxes=boxes, cls=cls, M=M, A=A, thr=thr)
    for j, b in enumerate(boxes):
        h = b[2] - b[0] + 1; w = b[3] - b[1] + 1
        border = bool(b[0] <= 2 or b[1] <= 2 or b[2] >= 512 - 1 - 2 or b[3] >= 640 - 1 - 2)
        d_all = dist_box(0, 0, b)  # placeholder
        inb = np.nonzero(np.array([dist_box(p[0], p[1], b)[0] <= 2 for p in M], bool))[0] if len(M) else np.array([], int)
        best = M[inb[np.argmax(M[inb, 2])]] if len(inb) else None
        sub = inb[M[inb, 2] < thr] if len(inb) else inb
        bestsub = M[sub[np.argmax(M[sub, 2])]] if len(sub) else None
        dA = float(np.min([dist_box(p[0], p[1], b)[0] for p in A])) if len(A) else np.nan
        rec = dict(frame=f, session=sess, cls=cls[j], j=j, box=b.astype(int).tolist(), hs=(h + w) / 4, border=border,
                   best=best, bestsub=bestsub, dA=dA)
        if taken[j] < 0: misses.append(rec)
        else:
            rec['found_by'] = A[taken[j]]; founds.append(rec)
    for i in np.nonzero(assign < 0)[0]:
        p = A[i]
        d = dist_box(p[0], p[1], boxes) if len(boxes) else np.array([])
        k = int(np.argmin(d)) if len(d) else -1
        falses.append(dict(frame=f, session=sess, pt=p, dbox=float(d[k]) if k >= 0 else np.nan, nbox=k,
                           nbox_cls=cls[k] if k >= 0 else '', nbox_found=bool(taken[k] >= 0) if k >= 0 else False,
                           n_ans=len(A)))

for n, r in enumerate(misses, 1): r['id'] = f'M{n:03d}'
for n, r in enumerate(falses, 1): r['id'] = f'F{n:03d}'
ap_miss = sum(r['cls'].startswith('ap') for r in misses); at_miss = len(misses) - ap_miss
S = json.load(open(f'{LAB}/organiser_runs/round_1/summary.json'))['errors (three kinds, never added together)']
exp = (S['anti-personnel mines not found'], S['anti-tank mines not found'], S['answer points that found no mine'])
print('totals', ap_miss, at_miss, len(falses), 'expected', exp, 'MATCH' if (ap_miss, at_miss, len(falses)) == exp else 'MISMATCH')

# ---- CSV
fmt = lambda v: '' if v is None or (isinstance(v, float) and np.isnan(v)) else (f'{v:.4f}' if isinstance(v, float) else v)
with open(f'{OUT}/errors.csv', 'w', newline='') as fh:
    w = csv.writer(fh)
    w.writerow(['err_id', 'kind', 'frame', 'session', 'class', 'box_y0', 'box_x0', 'box_y1', 'box_x1', 'box_halfsize',
                'touches_border', 'best_score_in_box2px', 'best_y', 'best_x', 'best_is_above_thr', 'dist_nearest_answer_pt',
                'fa_score', 'fa_y', 'fa_x', 'dist_nearest_box', 'nearest_box_class', 'nearest_box_already_found_duplicate',
                'n_answer_pts_frame'])
    for r in misses:
        b = r['box']; bs = r['best']
        w.writerow([r['id'], 'miss', r['frame'], r['session'], r['cls'], *b, fmt(float(r['hs'])), r['border'],
                    fmt(float(bs[2])) if bs is not None else '', int(bs[0]) if bs is not None else '',
                    int(bs[1]) if bs is not None else '', bool(bs[2] >= frames[r['frame']]['thr']) if bs is not None else '',
                    fmt(r['dA']), '', '', '', '', '', '', len(frames[r['frame']]['A'])])
    for r in falses:
        p = r['pt']; fr = frames[r['frame']]; k = r['nbox']
        b = fr['boxes'][k].astype(int).tolist() if k >= 0 else ['', '', '', '']
        hs = fmt(float((b[2] - b[0] + b[3] - b[1] + 2) / 4)) if k >= 0 else ''
        bord = bool(p[0] <= 2 or p[1] <= 2 or p[0] >= 509 or p[1] >= 637)
        w.writerow([r['id'], 'false', r['frame'], r['session'], '', *b, hs, bord, '', '', '', '', '',
                    fmt(float(p[2])), int(p[0]), int(p[1]), fmt(r['dbox']), r['nbox_cls'], r['nbox_found'], r['n_ans']])

# ---- tiles
FONT = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed.ttf', 13)
CROP = 190; GAP = 4; TW = 2 * CROP + GAP + 8; TH = 36 + CROP + 19
COLS, ROWS = 4, 3; SHEET_W = COLS * TW + 2 * (COLS + 1)

def crop(img, cy, cx, s):
    y0 = int(round(cy - s / 2)); x0 = int(round(cx - s / 2))
    out = np.full((s, s, 3), 64, np.uint8)
    ya, xa = max(y0, 0), max(x0, 0); yb, xb = min(y0 + s, 512), min(x0 + s, 640)
    if yb > ya and xb > xa: out[ya - y0:yb - y0, xa - x0:xb - x0] = img[ya:yb, xa:xb]
    return out, y0, x0

def tile(fr_id, cy, cx, s, main_box, title1, title2, ring=None, yellow=None):
    fr = frames[fr_id]
    rgb = np.load(f'{LAB}/data/{fr_id}/rgb.npy'); lw = np.load(f'{LAB}/data/{fr_id}/lwir.npy')
    T = Image.new('RGB', (TW, TH), (255, 255, 255)); d = ImageDraw.Draw(T)
    d.text((4, 2), title1, font=FONT, fill=(0, 0, 0)); d.text((4, 19), title2, font=FONT, fill=(60, 60, 60))
    for c, img in enumerate([rgb, lw]):
        cr, y0, x0 = crop(img, cy, cx, s); k = CROP / s
        im = Image.fromarray(cr).resize((CROP, CROP), Image.NEAREST); dd = ImageDraw.Draw(im)
        tr = lambda y, x: ((x - x0) * k, (y - y0) * k)
        for j, b in enumerate(fr['boxes']):
            if b[2] < y0 or b[0] >= y0 + s or b[3] < x0 or b[1] >= x0 + s: continue
            p0 = tr(b[0], b[1]); p1 = tr(b[2] + 1, b[3] + 1)
            if main_box is not None and j == main_box:
                dd.rectangle([p0, (p1[0] - 1, p1[1] - 1)], outline=(0, 255, 0), width=2)
            else:
                dd.rectangle([p0, (p1[0] - 1, p1[1] - 1)], outline=(0, 230, 230), width=1)
        for p in fr['A']:
            if y0 <= p[0] < y0 + s and x0 <= p[1] < x0 + s:
                X, Y = tr(p[0] + 0.5, p[1] + 0.5)
                dd.line([(X - 5, Y), (X + 5, Y)], fill=(255, 0, 0), width=2); dd.line([(X, Y - 5), (X, Y + 5)], fill=(255, 0, 0), width=2)
        if yellow is not None:
            X, Y = tr(yellow[0] + 0.5, yellow[1] + 0.5); dd.ellipse([X - 4, Y - 4, X + 4, Y + 4], outline=(255, 255, 0), width=2)
        if ring is not None:
            X, Y = tr(ring[0] + 0.5, ring[1] + 0.5); dd.ellipse([X - 9, Y - 9, X + 9, Y + 9], outline=(255, 0, 255), width=2)
        T.paste(im, (4 + c * (CROP + GAP), 36))
    d.text((4, 36 + CROP + 2), f'RGB | LWIR   window {s}px  x{CROP / s:.2f}', font=FONT, fill=(90, 90, 90))
    return T

def box_tile(r, kind):
    b = np.array(r['box'], float); h = b[2] - b[0] + 1; w = b[3] - b[1] + 1
    s = int(max(48, 3 * max(h, w))); cy = (b[0] + b[2] + 1) / 2; cx = (b[1] + b[3] + 1) / 2
    bs = r['best']; ys = r['bestsub']
    bstr = f'{bs[2]:.2f}' if bs is not None else 'none'
    t1 = f"{r['id']} {r['frame']} {r['session']} {r['cls']} hs={r['hs']:.1f} best={bstr}"
    if kind == 'found':
        t2 = f"found by score {r['found_by'][2]:.2f}  box {h:.0f}x{w:.0f}" + ('  BORDER' if r['border'] else '')
    else:
        t2 = f"box {h:.0f}x{w:.0f}  d_ans={r['dA']:.1f}px" + ('  BORDER' if r['border'] else '')
    return box_tile_draw(r, s, cy, cx, t1, t2, ys)

def box_tile_draw(r, s, cy, cx, t1, t2, ys):
    return tile(r['frame'], cy, cx, s, r['j'], t1, t2, yellow=(ys[:2] if ys is not None else None))

def false_tile(r):
    p = r['pt']
    t1 = f"{r['id']} {r['frame']} {r['session']} false score={p[2]:.2f} @({int(p[0])},{int(p[1])})"
    t2 = (f"d_box={r['dbox']:.1f}px ({r['nbox_cls']}{(', DUP' if r['dbox'] <= 10 else ', box found') if r['nbox_found'] else ', box missed'})  n_ans={r['n_ans']}"
          if r['nbox'] >= 0 else f"no box in frame  n_ans={r['n_ans']}")
    return tile(r['frame'], p[0] + 0.5, p[1] + 0.5, 48, None, t1, t2, ring=p[:2])

def sheets(tiles_fn, items, prefix, header):
    names = []
    for si in range(0, len(items), COLS * ROWS):
        chunk = items[si:si + COLS * ROWS]
        nrows = (len(chunk) + COLS - 1) // COLS
        Sh = Image.new('RGB', (SHEET_W, 24 + nrows * (TH + 2) + 2), (200, 200, 200)); d = ImageDraw.Draw(Sh)
        n = si // (COLS * ROWS) + 1
        d.text((6, 4), f'{header}  sheet {n}  ({si + 1}-{si + len(chunk)} of {len(items)})   green=this target, cyan=other boxes, red+=answer pts (>=thr), yellow o=best sub-thr pt in box+2px, magenta o=the false pt',
               font=FONT, fill=(0, 0, 0))
        for k, it in enumerate(chunk):
            Sh.paste(tiles_fn(it), (2 + (k % COLS) * (TW + 2), 24 + (k // COLS) * (TH + 2)))
        name = f'{prefix}_{n:02d}.png'; Sh.save(f'{OUT}/{name}'); names.append(name)
    return names

for old in os.listdir(OUT):
    if old.endswith('.png'): os.remove(f'{OUT}/{old}')
made = {}
for s in SESS:
    it = [r for r in misses if r['session'] == s]
    made[f'misses_{s}'] = sheets(lambda r: box_tile(r, 'miss'), it, f'misses_{s}', f'Missed targets, {s}')
made['false'] = sheets(false_tile, falses, 'false', 'False answer points')
rng = np.random.default_rng(0); sample = []
for s in SESS:
    for c in CLS:
        pool = [r for r in founds if r['session'] == s and r['cls'] == c]
        pick = rng.choice(len(pool), size=min(2, len(pool)), replace=False) if pool else []
        sample += [pool[i] for i in sorted(pick)]
for n, r in enumerate(sample, 1): r['id'] = f'C{n:03d}'
made['found_sample'] = sheets(lambda r: box_tile(r, 'found'), sample, 'found_sample', 'CONTROL: found targets (seed 0, 2 per session x class)')

# ---- README
tab = {(s, c): 0 for s in SESS for c in CLS}; tot = {(s, c): 0 for s in SESS for c in CLS}
for r in misses: tab[(r['session'], r['cls'])] += 1
for f, fr in frames.items():
    for c in fr['cls']: tot[(fr['sess'], c)] += 1
fa_s = {s: sum(r['session'] == s for r in falses) for s in SESS}
dup = sum(r['nbox_found'] and r['dbox'] <= 10 for r in falses)
L = ['# E1 crops: round_1 operator errors on the 217 January frames', '',
     f'Recomputed with the PROBLEM.md rule (greedy by score, inside box or <=2 px, nearest box centre among free): '
     f'AP missed {ap_miss}, AT missed {at_miss}, false {len(falses)}; summary.json: {exp[0]}, {exp[1]}, {exp[2]} -> '
     + ('match.' if (ap_miss, at_miss, len(falses)) == exp else 'MISMATCH.'), '',
     '## Misses per session and class (missed / boxes)', '', '| session | ' + ' | '.join(CLS) + ' | AP | AT | false pts |',
     '|' + '---|' * (len(CLS) + 4)]
for s in SESS:
    apm = tab[(s, 'ap_plastic')] + tab[(s, 'ap_metal')]; apt = tot[(s, 'ap_plastic')] + tot[(s, 'ap_metal')]
    atm = tab[(s, 'at_plastic')] + tab[(s, 'at_metal')]; att = tot[(s, 'at_plastic')] + tot[(s, 'at_metal')]
    L.append(f'| {s} | ' + ' | '.join(f'{tab[(s, c)]}/{tot[(s, c)]}' for c in CLS) + f' | {apm}/{apt} | {atm}/{att} | {fa_s[s]} |')
L.append(f'| all | ' + ' | '.join(f'{sum(tab[(s, c)] for s in SESS)}/{sum(tot[(s, c)] for s in SESS)}' for c in CLS)
         + f' | {ap_miss} | {at_miss} | {len(falses)} |')
L += ['', f'False points whose nearest box (<=10 px) was already found by another point (duplicates): {dup} of {len(falses)}.', '',
      '## Files', '', '- `errors.csv`: one row per error (M### misses in frame order, F### false points).']
for k, v in made.items():
    L.append(f'- {k}: ' + ', '.join(f'`{x}`' for x in v))
L += ['', 'Tile: RGB crop | LWIR crop, window max(48, 3 x box side) centred on the box (48 px on a false point), nearest-neighbour '
      'upscale to 190 px. Green = the target shown, thin cyan = other boxes, red cross = answer point (score >= threshold), '
      'yellow circle = best sub-threshold point inside box+2px, magenta ring = the false point. hs = (h+w)/4; best = best score '
      'of any operator point (incl. sub-threshold) inside box+2px; d_ans = distance to nearest answer point. Script: '
      '`reviews/E1_crops.py`.']
open(f'{OUT}/README.md', 'w').write('\n'.join(L) + '\n')
print({k: len(v) for k, v in made.items()}, 'sample', len(sample))
