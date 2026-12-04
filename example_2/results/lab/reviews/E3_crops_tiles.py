"""E3_crops_tiles.py -- tiles and sheets of every error of organiser_runs/round_3 (ids from reviews/E3_crops_errors.tsv,
written by reviews/E3_crops_eval.py) and of 40 control found boxes (fixed seed, stratified by session x class).

Tile = visible crop | thermal crop (as given), same place, side s px centred on the box centre (misses, controls) or on
the answer (answers on no box). s = max(64, 4*max(h,w)) for a box; for an answer on no box s = max(64, 4*median
max(h,w) of the frame's boxes) (64 if the frame has no box). Each crop is resampled nearest-neighbour to 192x192 px
(scale 192/s, printed). Pixels outside the frame: dark grey.
Overlays: boxes as a 1-display-px outline just OUTSIDE the box (green = found, red = missed; the tile's own box 2 px);
answers as crosses with an open centre (yellow = score >= threshold, cyan = below); the score of the answer nearest
to the tile centre is printed in each image's top-left corner (and in the caption).
Sheets: 4 columns x 5 rows, 1600 px wide, in reviews/E3_sheets/: miss_NN (session, class, half-size), fa_NN (session,
score descending), ctrl_NN (session, class). Index: /tmp/revE3/crops/sheets.json, controls: /tmp/revE3/crops/controls.tsv.
usage: python3 -I reviews/E3_crops_tiles.py
"""
import os, sys, json, csv
import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.dont_write_bytecode = True
LAB = '/lab'
RUN = f'{LAB}/organiser_runs/round_3'
TMP = '/tmp/revE3/crops'
OUTD = f'{LAB}/reviews/E3_sheets'
PX = 192
GAP = 4
CW, CAPH = 400, 86
CH = PX + CAPH + 6
NC, NR = 4, 5
HEAD = 40
SEED = 20261129
FD = '/usr/share/fonts/truetype/dejavu/'
FONT = ImageFont.truetype(FD + 'DejaVuSans.ttf', 13)
FONTB = ImageFont.truetype(FD + 'DejaVuSans-Bold.ttf', 14)
FONTS = ImageFont.truetype(FD + 'DejaVuSans-Bold.ttf', 11)
FONTH = ImageFont.truetype(FD + 'DejaVuSans-Bold.ttf', 17)
GREEN, RED, YELLOW, CYAN, WHITE = (0, 230, 0), (255, 40, 40), (255, 230, 0), (0, 200, 255), (255, 255, 255)
SESS = ['morning', 'noon', 'afternoon']
CLS = ['ap_metal', 'ap_plastic', 'at_metal', 'at_plastic']


def read_tsv_sections(p):
    rows = [l.rstrip('\n').split('\t') for l in open(p) if not l.startswith('#')]
    out, hdr = {}, None
    for r in rows:
        if r[0] == 'kind':
            hdr = r; continue
        out.setdefault(r[0], []).append(dict(zip(hdr, r)))
    return out


_cache = {}


def frame(fid):
    if fid not in _cache:
        if len(_cache) > 6:
            _cache.clear()
        t = np.load(f'{LAB}/data/{fid}/frame_target.npz'); o = np.load(f'{RUN}/outputs/{fid}.npz')
        _cache[fid] = dict(rgb=np.load(f'{LAB}/data/{fid}/rgb.npy'), lwir=np.load(f'{LAB}/data/{fid}/lwir.npy'),
                           boxes=t['boxes'].astype(int).reshape(-1, 4), mines=np.asarray(o['mines'], float).reshape(-1, 3),
                           thr=float(o['threshold']))
    return _cache[fid]


def crop(img, cy, cx, s):
    """s x s crop with top-left (oy, ox) = round(c - s/2); outside = grey 40. returns crop, oy, ox."""
    oy = int(round(cy - s / 2)); ox = int(round(cx - s / 2))
    out = np.full((s, s, 3), 40, np.uint8)
    y0, x0 = max(oy, 0), max(ox, 0); y1, x1 = min(oy + s, img.shape[0]), min(ox + s, img.shape[1])
    if y1 > y0 and x1 > x0:
        out[y0 - oy:y1 - oy, x0 - ox:x1 - ox] = img[y0:y1, x0:x1]
    return out, oy, ox


def make_tile(t, missed_set):
    """t: dict(fid, cy, cx, s, own_box (index or -1), lines [str], hl (y,x) or None). returns PIL image CW x CH."""
    F = frame(t['fid']); s = t['s']; k = PX / s
    tile = Image.new('RGB', (CW, CH), (0, 0, 0))
    M = F['mines']
    in_t = []
    # nearest answer (any score) to the tile centre
    near = None
    if len(M):
        dd = np.hypot(M[:, 0] - t['cy'], M[:, 1] - t['cx']); near = int(np.argmin(dd))
    for q, key in enumerate(('rgb', 'lwir')):
        c, oy, ox = crop(F[key], t['cy'], t['cx'], s)
        im = Image.fromarray(c).resize((PX, PX), Image.NEAREST)
        d = ImageDraw.Draw(im)
        for j, b in enumerate(F['boxes']):
            X0 = (b[1] - ox) * k - 1; Y0 = (b[0] - oy) * k - 1; X1 = (b[3] + 1 - ox) * k; Y1 = (b[2] + 1 - oy) * k
            if X1 < 0 or Y1 < 0 or X0 > PX or Y0 > PX:
                continue
            col = RED if (t['fid'], j) in missed_set else GREEN
            wd = 2 if j == t['own_box'] else 1
            d.rectangle([X0 - (wd - 1), Y0 - (wd - 1), X1 + (wd - 1), Y1 + (wd - 1)], outline=col, width=wd)
        for i, (y, x, sc) in enumerate(M):
            X = (x + 0.5 - ox) * k; Y = (y + 0.5 - oy) * k
            if not (-8 <= X <= PX + 8 and -8 <= Y <= PX + 8):
                continue
            col = YELLOW if sc >= F['thr'] else CYAN
            for a, b2 in ((3, 8),):
                d.line([X - b2, Y, X - a, Y], fill=col, width=1); d.line([X + a, Y, X + b2, Y], fill=col, width=1)
                d.line([X, Y - b2, X, Y - a], fill=col, width=1); d.line([X, Y + a, X, Y + b2], fill=col, width=1)
        if near is not None:  # nearest answer's score, in the image's top-left corner (never on the object)
            txt = f'nearest {M[near, 2]:.2f}'
            d.rectangle([0, 0, 7 * len(txt) + 2, 13], fill=(0, 0, 0))
            d.text((2, 0), txt, fill=YELLOW if M[near, 2] >= F['thr'] else CYAN, font=FONTS)
        tile.paste(im, (q * (PX + GAP), 0))
    d = ImageDraw.Draw(tile)
    lines = list(t['lines']) + [f'tile {s}px  x{k:.2f}  nearest ans {M[near, 2]:.3f}' if near is not None else f'tile {s}px x{k:.2f}']
    for n, ln in enumerate(lines[:5]):
        d.text((2, PX + 3 + n * 16 - (0 if n == 0 else 1)), ln, fill=WHITE, font=FONTB if n == 0 else FONT)
    return tile


def sheet(tiles, title, path, missed_set):
    img = Image.new('RGB', (NC * CW, HEAD + NR * CH), (20, 20, 20))
    d = ImageDraw.Draw(img)
    d.text((6, 4), title, fill=WHITE, font=FONTH)
    d.text((6, 22), 'left visible | right thermal.  box: green found, red missed (own box thick).  '
           'cross: yellow score>=thr, cyan below.  "nearest" = score of the answer nearest the tile centre.', fill=(200, 200, 200), font=FONT)
    for n, t in enumerate(tiles):
        r, c = divmod(n, NC)
        img.paste(make_tile(t, missed_set), (c * CW + (CW - (2 * PX + GAP)) // 2, HEAD + r * CH))
    img.save(path)


def f3(v, nd=2):
    try:
        return f'{float(v):.{nd}f}'
    except ValueError:
        return '-'


def main():
    os.makedirs(OUTD, exist_ok=True)
    S = read_tsv_sections(f'{LAB}/reviews/E3_crops_errors.tsv')
    MS, FS = S['miss'], S['false']
    missed_set = {(r['frame'], int(r['box'])) for r in MS}
    found = list(csv.DictReader(open(f'{TMP}/found.tsv'), delimiter='\t'))
    # ---- misses
    for r in MS:
        h, w = int(r['h']), int(r['w'])
        r['_t'] = dict(fid=r['frame'], cy=(int(r['y0']) + int(r['y1'])) / 2 + 0.5, cx=(int(r['x0']) + int(r['x1'])) / 2 + 0.5,
                       s=max(64, 4 * max(h, w)), own_box=int(r['box']),
                       lines=[f"{r['id']} {r['frame']} {r['session']}" + (f"  (E2 {r['e2_id']})" if r['e2_id'] else '  (new)'),
                              f"{r['cls']}  half {float(r['half']):.1f}  box {h}x{w}" + ('  BORDER' if r['touches_border'] == '1' else ''),
                              f"best {r['best_score'] or '-'}  n in box+2 {r['n_cand']}",
                              f"lab: {r['lab_label']}" + (f" ({r['site_flag']})" if r['site_flag'] else '')])
    MS.sort(key=lambda r: (SESS.index(r['session']), CLS.index(r['cls']), float(r['half']), r['id']))
    # ---- answers on no box
    for r in FS:
        F = frame(r['frame']); b = F['boxes']
        s = max(64, int(4 * np.median(np.maximum(b[:, 2] - b[:, 0] + 1, b[:, 3] - b[:, 1] + 1)))) if len(b) else 64
        r['_t'] = dict(fid=r['frame'], cy=float(r['y']) + 0.5, cx=float(r['x']) + 0.5, s=s, own_box=-1,
                       lines=[f"{r['id']} {r['frame']} {r['session']}" + (f"  (E2 {r['e2_id']})" if r['e2_id'] else '  (new)'),
                              f"no box  score {r['score']}",
                              f"nearest box {f3(r['dist_nearest_box'], 1)}px {r['nearest_box_cls']}"
                              + (' (missed)' if r['nearest_box_missed'] == '1' else '') + f"  edge {f3(r['dist_frame_border'], 0)}px",
                              f"lab: {r['lab_category']} {r['lab_site_label']}"])
    FS.sort(key=lambda r: (SESS.index(r['session']), -float(r['score']), r['id']))
    # ---- controls: 40 found boxes, stratified session x class, equal allocation (3 each, 4 extra to largest strata)
    rng = np.random.default_rng(SEED)
    strata = {(s, c): [r for r in found if r['session'] == s and r['cls'] == c] for s in SESS for c in CLS}
    alloc = {k: min(3, len(v)) for k, v in strata.items()}
    order = sorted(strata, key=lambda k: -len(strata[k]))
    q = 0
    while sum(alloc.values()) < 40:
        k = order[q % len(order)]
        if alloc[k] < len(strata[k]):
            alloc[k] += 1
        q += 1
    ctrl = []
    for k in sorted(strata, key=lambda k: (SESS.index(k[0]), CLS.index(k[1]))):
        v = strata[k]
        pick = sorted(rng.choice(len(v), alloc[k], replace=False).tolist()) if alloc[k] else []
        ctrl += [v[i] for i in pick]
    for n, r in enumerate(ctrl):
        r['id'] = f'C{n + 1:02d}'
        h, w = int(r['h']), int(r['w'])
        r['_t'] = dict(fid=r['frame'], cy=(int(r['y0']) + int(r['y1'])) / 2 + 0.5, cx=(int(r['x0']) + int(r['x1'])) / 2 + 0.5,
                       s=max(64, 4 * max(h, w)), own_box=int(r['box']),
                       lines=[f"{r['id']} {r['frame']} {r['session']}  control (found)",
                              f"{r['cls']}  half {float(r['half']):.1f}  box {h}x{w}",
                              f"found by score {r['ans_score']}",
                              f"lab: {r['site_label'] or '-'}"])
    with open(f'{TMP}/controls.tsv', 'w') as fh:
        keys = ['id', 'frame', 'session', 'box', 'cls', 'half', 'ans_score', 'site_label']
        fh.write('\t'.join(keys) + '\n')
        for r in ctrl:
            fh.write('\t'.join(r[x] for x in keys) + '\n')
    index = {}
    per = NC * NR
    for name, L, title in (('miss', MS, 'missed boxes (session, class, half-size)'),
                           ('fa', FS, 'answers on no box (session, score descending)'),
                           ('ctrl', ctrl, 'controls: found boxes, seed %d, stratified session x class' % SEED)):
        for p in range(0, len(L), per):
            fn = f'{name}_{p // per + 1:02d}.png'
            part = L[p:p + per]
            sheet([r['_t'] for r in part], f'round 3, {title} -- {fn}', f'{OUTD}/{fn}', missed_set)
            index[fn] = [r['id'] for r in part]
            print(fn, len(part), part[0]['id'], '...', part[-1]['id'])
    json.dump(dict(index=index, alloc={f'{k[0]}/{k[1]}': [alloc[k], len(strata[k])] for k in strata}),
              open(f'{TMP}/sheets.json', 'w'), indent=1)


if __name__ == '__main__':
    main()
