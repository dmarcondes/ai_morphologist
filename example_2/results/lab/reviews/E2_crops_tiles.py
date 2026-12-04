"""E2_crops_tiles.py -- tile sheets of every error of organiser_runs/round_2 (ids from reviews/E2_crops_errors.tsv),
control sheets of found mines, and full-frame overviews.  Output: /tmp/revE2/crops/.

Tile = rgb crop | lwir crop (as given), same place, side s = max(48, 4*max(h,w)) px around the box centre (misses);
for false answers s = max(48, 4*median max(h,w) of the frame's boxes) (48 if no box) around the answer point.
Upscaled x3 nearest-neighbour; when 3*s > CELL px the crop is resampled nearest to CELL px (effective scale CELL/s,
printed in the caption).  Pixels outside the frame: dark grey.
Overlays (never on the object): boxes as a 1-display-px outline 2 frame px OUTSIDE the box (magenta = the tile's
target, cyan = other boxes); answers as crosses with an open centre (green = score >= threshold, yellow = below).
usage: python3 -I reviews/E2_crops_tiles.py
"""
import os, sys, json, csv
import numpy as np
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont

LAB = '/lab'
RUN = f'{LAB}/organiser_runs/round_2'
OUT = '/tmp/revE2/crops'
CELL = 264
FONT = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 14)
FONTB = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 15)
FONTS = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 11)
GREEN, YELLOW, MAGENTA, CYAN, RED, WHITE = (0, 255, 0), (255, 230, 0), (255, 0, 255), (0, 255, 255), (255, 0, 0), (255, 255, 255)
SEED = 20261128


def read_errors():
    rows = [l.rstrip('\n').split('\t') for l in open(f'{LAB}/reviews/E2_crops_errors.tsv') if not l.startswith('#')]
    h = [i for i, r in enumerate(rows) if r[0] == 'kind']
    M = [dict(zip(rows[h[0]], r)) for r in rows[h[0] + 1:h[1]]]
    F = [dict(zip(rows[h[1]], r)) for r in rows[h[1] + 1:]]
    return M, F


_cache = {}


def frame(fid):
    if fid not in _cache:
        t = np.load(f'{LAB}/data/{fid}/frame_target.npz'); o = np.load(f'{RUN}/outputs/{fid}.npz')
        _cache[fid] = dict(rgb=np.load(f'{LAB}/data/{fid}/rgb.npy'), lwir=np.load(f'{LAB}/data/{fid}/lwir.npy'),
                           boxes=t['boxes'].astype(int).reshape(-1, 4), cls=[str(c) for c in t['classes']],
                           mines=np.asarray(o['mines'], float).reshape(-1, 3), thr=float(o['threshold']),
                           meta=json.load(open(f'{LAB}/data/{fid}/frame.json')))
    return _cache[fid]


def cross(d, x, y, arm, gap, col):
    d.line([(x - gap - arm, y), (x - gap, y)], fill=col); d.line([(x + gap, y), (x + gap + arm, y)], fill=col)
    d.line([(x, y - gap - arm), (x, y - gap)], fill=col); d.line([(x, y + gap), (x, y + gap + arm)], fill=col)


def crop_pair(fid, cy, cx, s, subj_box=None):
    """returns (PIL image of width 2*D+4, height D), effective scale z."""
    F = frame(fid)
    s = int(s); top = int(round(cy - s / 2)); left = int(round(cx - s / 2))
    z = 3.0 if 3 * s <= CELL else CELL / s
    D = int(round(s * z))
    out = []
    for key in ('rgb', 'lwir'):
        a = np.full((s, s, 3), 40, np.uint8)
        y0, x0 = max(top, 0), max(left, 0); y1, x1 = min(top + s, 512), min(left + s, 640)
        if y1 > y0 and x1 > x0:
            a[y0 - top:y1 - top, x0 - left:x1 - left] = F[key][y0:y1, x0:x1]
        idx = np.minimum((np.arange(D) / z).astype(int), s - 1)
        im = Image.fromarray(a[idx][:, idx])
        d = ImageDraw.Draw(im)
        for j, b in enumerate(F['boxes']):
            if b[2] + 3 < top or b[0] - 3 > top + s or b[3] + 3 < left or b[1] - 3 > left + s:
                continue
            if subj_box is not None and j == subj_box:
                col = MAGENTA if key == 'rgb' else CYAN
            else:
                col = WHITE
            # pixel i occupies display [ (i-top)*z, (i-top+1)*z ); outline 2 frame px outside
            d.rectangle([(b[1] - 2 - left) * z - 1, (b[0] - 2 - top) * z - 1,
                         (b[3] + 3 - left) * z, (b[2] + 3 - top) * z], outline=col, width=1)
        m = F['mines']
        inside = (m[:, 0] >= top) & (m[:, 0] < top + s) & (m[:, 1] >= left) & (m[:, 1] < left + s)
        for y, x, sc in m[inside][np.argsort(m[inside][:, 2])]:  # high scores drawn last
            px, py = (x - left + 0.5) * z, (y - top + 0.5) * z
            if sc >= F['thr']:
                cross(d, px, py, 5, 3, GREEN)
            else:
                cross(d, px, py, 3, 3, YELLOW)
        out.append(im)
    pair = Image.new('RGB', (2 * D + 4, D), (255, 255, 255))
    pair.paste(out[0], (0, 0)); pair.paste(out[1], (D + 4, 0))
    return pair, z


def tile_side_false(fid):
    b = frame(fid)['boxes']
    if len(b) == 0:
        return 48
    sz = np.maximum(b[:, 2] - b[:, 0] + 1, b[:, 3] - b[:, 1] + 1)
    return int(max(48, 4 * np.median(sz)))


def make_tile(spec):
    """spec: dict(kind, id, frame, ...). returns (pair image, caption lines)."""
    fid = spec['frame']; F = frame(fid); sess = F['meta']['time_of_day']
    if spec['kind'] in ('miss', 'control'):
        y0, x0, y1, x1 = (int(spec[k]) for k in ('y0', 'x0', 'y1', 'x1'))
        s = max(48, 4 * max(y1 - y0 + 1, x1 - x0 + 1)); s += s % 2
        pair, z = crop_pair(fid, (y0 + y1 + 1) / 2, (x0 + x1 + 1) / 2, s, int(spec['box']))
        l1 = f"{spec['id']}  {fid}  {spec['cls']}  half {float(spec['half']):.1f}px  {sess}"
        if spec['kind'] == 'miss':
            bsc = spec['best_score']
            l2 = f"box {y0},{x0}-{y1},{x1} ({y1 - y0 + 1}x{x1 - x0 + 1})  best ans in box: " + \
                 (f"{float(bsc):.2f}" if bsc else 'none') + f"  crop {s}px x{z:.2f}"
        else:
            l2 = f"box {y0},{x0}-{y1},{x1} ({y1 - y0 + 1}x{x1 - x0 + 1})  found by {float(spec['ans_score']):.2f}" \
                 f"  crop {s}px x{z:.2f}"
    else:
        y, x = float(spec['y']), float(spec['x'])
        s = tile_side_false(fid); s += s % 2
        pair, z = crop_pair(fid, y + 0.5, x + 0.5, s, None)
        l1 = f"{spec['id']}  {fid}  score {float(spec['score']):.2f}  {sess}"
        b = F['boxes']
        if len(b):
            sz = np.sqrt((b[:, 2] - b[:, 0] + 1) * (b[:, 3] - b[:, 1] + 1)) / 2
            hs = f"frame med half {np.median(sz):.1f}px"
        else:
            hs = 'frame has no box'
        l2 = f"at y{y:.0f} x{x:.0f}  {hs}  d-box {float(spec['dist_nearest_box']):.0f}px  crop {s}px x{z:.2f}"
    return pair, [l1, l2]


def sheet(args):
    name, specs, ncol, title = args
    tiles = [make_tile(s) for s in specs]
    PW = 2 * CELL + 4; CAP = 38; GX, GY, M = 14, 10, 8
    nrow = (len(tiles) + ncol - 1) // ncol
    HEAD = 46
    W = M * 2 + ncol * PW + (ncol - 1) * GX
    H = HEAD + M + nrow * (CELL + CAP + GY)
    im = Image.new('RGB', (W, H), (255, 255, 255)); d = ImageDraw.Draw(im)
    d.text((M, 4), title, fill=(0, 0, 0), font=FONTB)
    d.text((M, 24), 'each pair: visible rgb | thermal lwir (as given).  this box: magenta outline on rgb, cyan on lwir (drawn 2 px outside it); '
                    'white = other boxes;  crosses: green = answer >= threshold, yellow = below;  dark grey = outside frame',
           fill=(60, 60, 60), font=FONT)
    for k, (pair, cap) in enumerate(tiles):
        r, c = divmod(k, ncol)
        x0 = M + c * (PW + GX); y0 = HEAD + M + r * (CELL + CAP + GY)
        im.paste(pair, (x0 + (PW - pair.width) // 2, y0 + (CELL - pair.height) // 2))
        d.text((x0, y0 + CELL + 2), cap[0], fill=(0, 0, 0), font=FONTB)
        d.text((x0, y0 + CELL + 20), cap[1], fill=(40, 40, 40), font=FONT)
    im.save(f'{OUT}/{name}.png', optimize=True)
    return name, [s['id'] for s in specs]


def overview(args):
    fid, M, Fa = args
    F = frame(fid)
    T = 40
    im = Image.new('RGB', (1280, 512 + T), (255, 255, 255))
    im.paste(Image.fromarray(F['rgb']), (0, T)); im.paste(Image.fromarray(F['lwir']), (640, T))
    d = ImageDraw.Draw(im)
    missed = {int(r['box']): r['id'] for r in M}
    ap_m = sum(r['cls'].startswith('ap') for r in M)
    d.text((4, 4), f"{fid}  {F['meta']['time_of_day']}  boxes {len(F['boxes'])}  AP missed {ap_m}  AT missed {len(M) - ap_m}  "
                   f"false {len(Fa)}\n(green = found box, red = missed box, outlines 2-3 px outside box; red cross = false answer; "
                   f"below-threshold answers omitted; ids = E2_crops_errors.tsv)", fill=(0, 0, 0), font=FONT)
    for off in (0, 640):
        for j, b in enumerate(F['boxes']):
            col = RED if j in missed else GREEN
            d.rectangle([b[1] - 3 + off, b[0] - 3 + T, b[3] + 3 + off, b[2] + 3 + T], outline=col, width=1)
            if j in missed:
                ty = b[2] + 5 + T if b[2] < 490 else b[0] - 17 + T
                d.text((b[1] - 3 + off, ty), missed[j], fill=RED, font=FONTS, stroke_width=1, stroke_fill=(0, 0, 0))
        placed = []
        for r in Fa:
            x, y = float(r['x']) + off, float(r['y']) + T
            cross(d, x, y, 6, 3, RED)
            tx, ty = min(x + 6, off + 640 - 34), min(y + 4, 512 + T - 14)
            while any(abs(tx - px) < 34 and abs(ty - py) < 13 for px, py in placed):
                ty += 13 if ty < 512 + T - 28 else -13 * 3
            placed.append((tx, ty))
            d.text((tx, ty), r['id'], fill=RED, font=FONTS, stroke_width=1, stroke_fill=(0, 0, 0))
    im.save(f'{OUT}/frames/{fid}.png', optimize=True)
    return fid


def main():
    os.makedirs(f'{OUT}/frames', exist_ok=True)
    M, Fa = read_errors()
    for r in M: r['kind'] = 'miss'
    for r in Fa: r['kind'] = 'false'
    found = list(csv.DictReader(open(f'{LAB}/reviews/E2_crops_found.tsv'), delimiter='\t'))
    rng = np.random.default_rng(SEED)
    ctrl = {'AP': [], 'AT': []}
    for grp in ('AP', 'AT'):
        for sess in ('morning', 'noon', 'afternoon'):
            pool = [r for r in found if r['session'] == sess and r['cls'][:2].upper() == grp]
            pick = sorted(rng.choice(len(pool), 8, replace=False))
            ctrl[grp] += [dict(pool[i], kind='control') for i in pick]
    allc = ctrl['AP'] + ctrl['AT']
    for k, r in enumerate(allc):
        r['id'] = f'C{k + 1:02d}'
    jobs = []
    for k in range(0, len(M), 12):
        n = k // 12 + 1
        jobs.append((f'miss_{n:02d}', M[k:k + 12], 3, f'Missed targets {M[k]["id"]}-{M[min(k + 11, len(M) - 1)]["id"]} '
                     f'(organiser_runs/round_2, threshold 0.0)  sheet miss_{n:02d}'))
    for k in range(0, len(Fa), 12):
        n = k // 12 + 1
        jobs.append((f'false_{n:02d}', Fa[k:k + 12], 3, f'False answers {Fa[k]["id"]}-{Fa[min(k + 11, len(Fa) - 1)]["id"]} '
                     f'(organiser_runs/round_2, threshold 0.0)  sheet false_{n:02d}'))
    jobs.append(('control_01', ctrl['AP'], 3, f'CONTROLS: found AP mines, 8 per session, seed {SEED}  (C01-C24)'))
    jobs.append(('control_02', ctrl['AT'], 3, f'CONTROLS: found AT mines, 8 per session, seed {SEED}  (C25-C48)'))
    fr = sorted({r['frame'] for r in M} | {r['frame'] for r in Fa})
    ojobs = [(f, [r for r in M if r['frame'] == f], [r for r in Fa if r['frame'] == f]) for f in fr]
    with Pool(4) as p:
        res = p.map(sheet, jobs)
        p.map(overview, ojobs)
    with open(f'{LAB}/reviews/E2_crops_sheets.tsv', 'w') as fh:
        fh.write('sheet\tids\n')
        for name, ids in res:
            fh.write(f'{name}\t{" ".join(ids)}\n')
    with open(f'{LAB}/reviews/E2_crops_controls.tsv', 'w') as fh:
        keys = ['id', 'frame', 'session', 'box', 'cls', 'y0', 'x0', 'y1', 'x1', 'half', 'ans_y', 'ans_x', 'ans_score']
        fh.write('\t'.join(keys) + '\n')
        for r in allc:
            fh.write('\t'.join(str(r[k]) for k in keys) + '\n')
    print(len(res), 'sheets;', len(fr), 'frame overviews')


if __name__ == '__main__':
    main()
