"""S3_E: table + contact sheets of every error of the organiser's round_3 run (read-only on the lab).
Outputs: reviews/S3_errors.tsv, reviews/S3_E_index.md, /tmp/S3/E/{miss,fa}_<session>_<nn>.png
usage: python3 reviews/S3_E_sheets.py
"""
import sys, os, csv, numpy as np
from collections import Counter, defaultdict
from PIL import Image, ImageDraw, ImageFont
ROOT = '/lab'
sys.path.insert(0, ROOT + '/work/r3/layout')
import layout_tools as lt
OUT = '/tmp/S3/E'; os.makedirs(OUT, exist_ok=True)
IDS = ['f%04d' % i for i in range(1, 218)]; H, W = 512, 640
SESS = ['morning', 'noon', 'afternoon']


def session(fid):
    i = int(fid[1:]); return 'morning' if i <= 75 else ('noon' if i <= 158 else 'afternoon')


def load(fid):
    t = np.load(f'{ROOT}/data/{fid}/frame_target.npz', allow_pickle=True)
    o = np.load(f'{ROOT}/organiser_runs/round_3/outputs/{fid}.npz', allow_pickle=True)
    return (t['boxes'].reshape(-1, 4).astype(float), np.array([str(c) for c in t['classes']]),
            o['mines'].reshape(-1, 3).astype(float), float(o['threshold']))


def box_dist(yx, boxes):
    """(n points, m boxes) euclidean distance of points to the (inclusive) box; 0 inside."""
    y, x = yx[:, 0:1], yx[:, 1:2]
    dy = np.maximum(np.maximum(boxes[None, :, 0] - y, y - boxes[None, :, 2]), 0)
    dx = np.maximum(np.maximum(boxes[None, :, 1] - x, x - boxes[None, :, 3]), 0)
    return np.hypot(dy, dx)


def match(boxes, ans):
    """PROBLEM.md rule; ans sorted by score desc. Greedy: each answer (highest score first) takes the nearest
    still-unfound box within 2 px. Returns pt (answer idx per box, -1) and tp (box idx per answer, -1)."""
    pt = -np.ones(len(boxes), int); tp = -np.ones(len(ans), int)
    if len(boxes) == 0 or len(ans) == 0: return pt, tp
    D = box_dist(ans[:, :2], boxes)
    for i in range(len(ans)):
        d = np.where(pt < 0, D[i], np.inf); j = int(np.argmin(d))
        if d[j] <= 2: pt[j] = i; tp[i] = j
    return pt, tp


def lab(sid): return lt.site_label(int(sid)) if sid >= 0 else ''


# ---------------- 1. errors
off = {r['frame']: (int(r['ap_missed']), int(r['at_missed']), int(r['false_mines']))
       for r in csv.DictReader(open(f'{ROOT}/organiser_runs/round_3/errors_by_frame.csv'))}
F = {}; errs = []; diff = []; tot = np.zeros(3, int)
site_boxes = Counter()                     # (session, site label) -> number of boxes
for fid in IDS:
    boxes, cls, m, thr = load(fid)
    ans = m[m[:, 2] >= thr]; ans = ans[np.argsort(-ans[:, 2], kind='stable')]
    pt, tp = match(boxes, ans)
    ap = np.char.startswith(cls, 'ap') if len(cls) else np.zeros(0, bool)
    c = (int(((pt < 0) & ap).sum()), int(((pt < 0) & ~ap).sum()), int((tp < 0).sum()))
    tot += c
    if c != off[fid]: diff.append((fid, c, off[fid]))
    s = session(fid); reg = lt.registered(fid)
    at = lt.frame_at_size(fid) if reg else np.nan
    bs = lt.box_sites(fid) if len(boxes) else np.zeros(0, int)
    fl = lt.box_flags(fid) if len(boxes) else np.zeros(0, str)
    slab = [lab(q) if q >= 0 else ('slip' if f == 'slip' else 'none') for q, f in zip(bs, fl)]
    for L_ in slab: site_boxes[(s, L_)] += 1
    F[fid] = dict(boxes=boxes, cls=cls, ans=ans, tp=tp, pt=pt, slab=slab, at=at, reg=reg)
    Dall = box_dist(m[:, :2], boxes) if len(boxes) else np.zeros((len(m), 0))
    fa_idx = np.where(tp < 0)[0]
    for j in np.where(pt < 0)[0]:
        y0, x0, y1, x1 = boxes[j]; cy, cx = (y0 + y1) / 2, (x0 + x1) / 2
        hs = max(y1 - y0 + 1, x1 - x0 + 1) / 2
        near = np.where(Dall[:, j] <= 2)[0]
        e = dict(kind='missAP' if ap[j] else 'missAT', fid=fid, session=s, y=cy, x=cx, cls=cls[j], half=hs,
                 site=slab[j], at=at, border=min(cy, cx, H - 1 - cy, W - 1 - cx), box=j)
        if len(near):
            k = near[np.argmax(m[near, 2])]
            e.update(bib_score=m[k, 2], bib_y=m[k, 0], bib_x=m[k, 1])
        if len(fa_idx):
            dd = np.hypot(ans[fa_idx, 0] - cy, ans[fa_idx, 1] - cx); k = int(np.argmin(dd))
            if dd[k] <= 1.5 * 2 * hs:
                e.update(disp_score=ans[fa_idx[k], 2], disp_dist=dd[k], disp_i=int(fa_idx[k]))
        errs.append(e)
    if len(fa_idx):
        cp = lt.classify_points(fid, ans[fa_idx, :2])
        for k, i in enumerate(fa_idx):
            y, x, sc = ans[i]
            e = dict(kind='FA', fid=fid, session=s, y=y, x=x, score=sc, at=at, border=min(y, x, H - 1 - y, W - 1 - x),
                     ai=int(i))
            q = int(cp['site'][k])
            if not reg: e.update(fa_class='unregistered', site='')
            elif q < 0:
                e.update(fa_class='no_site', site='(near %s)' % lab(cp['nearest'][k]), dist_at=cp['dist_at'][k])
            elif cp['boxed'][k]:
                e.update(fa_class='boxed_site', site=lab(q), site_cls=lt.site_info(q)['cls'], dist_at=cp['dist_at'][k])
            else:
                e.update(fa_class='unboxed_site', site=lab(q), site_cls=lt.site_info(q)['cls'], dist_at=cp['dist_at'][k])
            errs.append(e)

nk = Counter(e['kind'] for e in errs)
print(f"totals: missAP {nk['missAP']}  missAT {nk['missAT']}  FA {nk['FA']}  (expected 90 / 61 / 142); "
      f"csv totals {tuple(np.sum(list(off.values()), 0))}; frames differing from errors_by_frame.csv: {len(diff)}")
for d in diff: print('  DIFF', d)
assert (nk['missAP'], nk['missAT'], nk['FA']) == (90, 61, 142) and not diff

# ---------------- sort, index
SO = {s: i for i, s in enumerate(SESS)}


def SK(l):
    l = l.replace('(near ', '').strip(')'); a, _, b = l.partition(':')
    return (0, int(b)) if b.isdigit() else (1, 0 if l == 'slip' else 1)


FCO = {'unboxed_site': 0, 'boxed_site': 1, 'no_site': 2, 'unregistered': 3}
misses = sorted([e for e in errs if e['kind'] != 'FA'], key=lambda e: (SO[e['session']], SK(e['site']), e['fid'], e['y']))
fas = sorted([e for e in errs if e['kind'] == 'FA'],
             key=lambda e: (SO[e['session']], FCO[e['fa_class']], SK(e['site']), e['fid'], -e['score']))
rows = misses + fas
for n, e in enumerate(rows, 1): e['idx'] = n

f2 = lambda v, p=1: '' if v is None or (isinstance(v, float) and np.isnan(v)) else f'{v:.{p}f}'
cols = ['idx', 'kind', 'fid', 'session', 'y', 'x', 'cls', 'half_size_px', 'site', 'frame_at_px', 'dist_border_px',
        'best_in_box_score', 'best_in_box_y', 'best_in_box_x', 'displaced_score', 'displaced_dist_px',
        'fa_score', 'fa_class', 'fa_site_cls', 'fa_dist_site_at']
with open(f'{ROOT}/reviews/S3_errors.tsv', 'w') as f:
    f.write('\t'.join(cols) + '\n')
    for e in rows:
        g = e.get
        f.write('\t'.join([str(e['idx']), e['kind'], e['fid'], e['session'], f2(e['y']), f2(e['x']), g('cls', ''),
                           f2(g('half')), e['site'], 'NaN' if np.isnan(e['at']) else f2(e['at'], 2), f2(e['border']),
                           f2(g('bib_score'), 3), f2(g('bib_y'), 0), f2(g('bib_x'), 0), f2(g('disp_score'), 3),
                           f2(g('disp_dist')), f2(g('score'), 3), g('fa_class', ''), g('site_cls', ''),
                           f2(g('dist_at'), 2) if g('fa_class') in ('no_site', 'unboxed_site', 'boxed_site') else ''])
                + '\n')

# ---------------- 2. tiles
T = 220; CAP = 50; GAP = 3; PAD = 8
font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf', 13)
IMG = {}


def imgs(fid):
    if fid not in IMG:
        IMG.clear(); IMG[fid] = (np.load(f'{ROOT}/data/{fid}/rgb.npy'), np.load(f'{ROOT}/data/{fid}/lwir.npy'))
    return IMG[fid]


def crop(a, cy, cx, hw):
    out = np.zeros((2 * hw + 1, 2 * hw + 1, 3), np.uint8)
    y0, x0 = cy - hw, cx - hw
    ys, xs = max(0, y0), max(0, x0); ye, xe = min(H, cy + hw + 1), min(W, cx + hw + 1)
    if ye > ys and xe > xs: out[ys - y0:ye - y0, xs - x0:xe - x0] = a[ys:ye, xs:xe]
    return out


def cross(dr, u, v, col, r=5):
    dr.line([u - r, v, u + r, v], fill=col, width=2); dr.line([u, v - r, u, v + r], fill=col, width=2)


def tile(e):
    fid = e['fid']; d = F[fid]; rgb, lw = imgs(fid)
    if e['kind'] == 'FA': hw = 28 if np.isnan(e['at']) else int(max(20, round(1.2 * e['at'])))
    else: hw = int(max(20, round(3 * e['half'])))
    cy, cx = int(round(e['y'])), int(round(e['x']))   # half-pixel centres are rounded (window off by <= 0.5 px)
    wy0, wx0 = cy - hw, cx - hw; s = T / (2 * hw + 1)
    P = lambda v, o: (v - o + 0.5) * s                 # pixel centre -> tile coordinate
    im_r, im_l = [Image.fromarray(crop(a, cy, cx, hw)).resize((T, T), Image.BICUBIC) for a in (rgb, lw)]
    # RGB: only markers of the error itself
    dr = ImageDraw.Draw(im_r); MAG = (255, 0, 255)
    if e['kind'] == 'FA':
        u, v = P(e['x'], wx0), P(e['y'], wy0)
        dr.line([u, 0, u, 12], fill=MAG, width=2); dr.line([u, T - 13, u, T - 1], fill=MAG, width=2)
        dr.line([0, v, 12, v], fill=MAG, width=2); dr.line([T - 13, v, T - 1, v], fill=MAG, width=2)
    else:
        b = d['boxes'][e['box']]
        X0, Y0, X1, Y1 = (b[1] - wx0) * s - 2, (b[0] - wy0) * s - 2, (b[3] + 1 - wx0) * s + 1, (b[2] + 1 - wy0) * s + 1
        L = max(4, min(10, (X1 - X0) / 4))
        for (px, py, sx, sy) in ((X0, Y0, 1, 1), (X1, Y0, -1, 1), (X0, Y1, 1, -1), (X1, Y1, -1, -1)):
            dr.line([px, py, px + sx * L, py], fill=(255, 0, 0), width=2)
            dr.line([px, py, px, py + sy * L], fill=(255, 0, 0), width=2)
    # LWIR: everything
    dr = ImageDraw.Draw(im_l)
    for j, b in enumerate(d['boxes']):
        r = [(b[1] - wx0) * s - 1, (b[0] - wy0) * s - 1, (b[3] + 1 - wx0) * s, (b[2] + 1 - wy0) * s]
        if r[2] < 0 or r[3] < 0 or r[0] > T or r[1] > T: continue
        dr.rectangle(r, outline=(255, 255, 255) if d['pt'][j] >= 0 else (255, 0, 0), width=2 if j == e.get('box') else 1)
    for sv in lt.sites_in_view(fid):
        if sv['boxed']: continue
        u, v = P(sv['x'], wx0), P(sv['y'], wy0); R = 7
        if -R <= u <= T + R and -R <= v <= T + R: dr.ellipse([u - R, v - R, u + R, v + R], outline=(0, 255, 255), width=2)
    for i, (y, x, sc) in enumerate(d['ans']):
        u, v = P(x, wx0), P(y, wy0)
        if -6 <= u <= T + 6 and -6 <= v <= T + 6:
            cross(dr, u, v, (0, 255, 0) if d['tp'][i] >= 0 else (255, 0, 255), 6 if i == e.get('ai') else 4)
    t = Image.new('RGB', (T, CAP + 2 * T + GAP), (0, 0, 0))
    t.paste(im_r, (0, CAP)); t.paste(im_l, (0, CAP + T + GAP))
    dr = ImageDraw.Draw(t)
    if e['kind'] == 'FA':
        l1 = f"#{e['idx']} {fid} FA  sc={e['score']:.2f}"
        cl = {'unboxed_site': 'unboxed', 'boxed_site': 'boxed'}.get(e['fa_class'], e['fa_class']) + (f" {e['site_cls']}" if 'site_cls' in e else '')
        l2 = f"{e['site'] or '-'}  {cl}"
        l3 = f"AT={f2(e['at'])}" + (f" d={e['dist_at']:.2f}AT" if 'dist_at' in e else '') + f" bd={e['border']:.0f}"
    else:
        l1 = f"#{e['idx']} {fid} {e['site']}"
        l2 = f"{e['cls']} hs={e['half']:.1f}  AT={f2(e['at'])}"
        l3 = f"best={f2(e.get('bib_score'), 2) or 'none'}" + (f" disp {e['disp_score']:.1f}@{e['disp_dist']:.0f}"
                                                             if 'disp_score' in e else '') + f" bd={e['border']:.0f}"
    for k, l in enumerate((l1, l2, l3)): dr.text((3, 2 + 16 * k), l, fill=(255, 255, 255), font=font)
    return t


def sheets(lst, prefix):
    out = []
    by = defaultdict(list)
    for e in lst: by[e['session']].append(e)
    th = CAP + 2 * T + GAP
    for s in SESS:
        L_ = by[s]
        for p, i in enumerate(range(0, len(L_), 12), 1):
            page = L_[i:i + 12]
            sh = Image.new('RGB', (4 * T + 5 * PAD, 3 * th + 4 * PAD), (60, 60, 60))
            for k, e in enumerate(page):
                sh.paste(tile(e), (PAD + (k % 4) * (T + PAD), PAD + (k // 4) * (th + PAD)))
            name = f'{prefix}_{s}_{p:02d}.png'; sh.save(f'{OUT}/{name}')
            out.append((name, page))
    return out


SM = sheets(misses, 'miss'); SF = sheets(fas, 'fa')
print(f'sheets: {len(SM)} miss, {len(SF)} fa -> {OUT}')

# ---------------- 3. index
md = ['# S3_E: errors of organiser round_3 (contact sheets)', '',
      f"Totals reproduced: missAP {nk['missAP']}, missAT {nk['missAT']}, FA {nk['FA']}; per-frame counts equal to "
      f"`organiser_runs/round_3/errors_by_frame.csv` in {217 - len(diff)}/217 frames.", '',
      'Table: `reviews/S3_errors.tsv` (column idx = tile number). Sheets in `/tmp/S3/E/` (regenerate with '
      '`python3 reviews/S3_E_sheets.py`). Tile: RGB on top (red corner ticks = missed box; magenta side ticks = FA), '
      'LWIR below (white box found, red box missed, green cross matched answer, magenta cross unmatched answer, cyan '
      'circle layout site with no box). Label: idx fid site / class half-size AT / best_in_box score, displaced '
      'answer (score@distance), bd = distance to border.', '', '## Sheets', '', '| sheet | idx | sites |', '|---|---|---|']
for name, page in SM + SF:
    sites = list(dict.fromkeys(e['site'] or e.get('fa_class') for e in page))
    md.append(f"| {name} | {page[0]['idx']}–{page[-1]['idx']} | {', '.join(sites)} |")
md += ['', '## Misses by session × site (missed / boxes of that site in the session)', '']
for s in SESS:
    ms = Counter(e['site'] for e in misses if e['session'] == s)
    md.append(f"**{s}** ({sum(ms.values())} missed): " + ', '.join(
        f"{k} {ms[k]}/{site_boxes[(s, k)]}" for k in sorted(ms, key=lambda k: (-ms[k], SK(k)))))
    md.append('')
md += ['## Misses by box half-size and class', '']
HB = [('<3', 0, 3), ('3–4', 3, 4), ('4–6', 4, 6), ('6–10', 6, 10), ('>10', 10, 1e9)]
CLS = sorted(set(e['cls'] for e in misses))
md += ['| half-size | ' + ' | '.join(CLS) + ' | all |', '|---' * (len(CLS) + 2) + '|']
for nm, a, b in HB:
    cc = [sum(1 for e in misses if e['cls'] == c and a <= e['half'] < b) for c in CLS]
    md.append(f'| {nm} | ' + ' | '.join(map(str, cc)) + f' | {sum(cc)} |')
md += ['', '(bins are [a, b) in px, half of the larger side)', '', '## FAs by session × classification', '']
FC = list(FCO)
md += ['| session | ' + ' | '.join(FC) + ' | all |', '|---' * (len(FC) + 2) + '|']
for s in SESS + ['all']:
    cc = [sum(1 for e in fas if e['fa_class'] == c and s in ('all', e['session'])) for c in FC]
    md.append(f'| {s} | ' + ' | '.join(map(str, cc)) + f' | {sum(cc)} |')
md += ['', 'unboxed_site by site: ' + ', '.join(f'{k} ({v})' for k, v in sorted(
    Counter(f"{e['site']} {e['site_cls']}" for e in fas if e['fa_class'] == 'unboxed_site').items(),
    key=lambda kv: (SO[kv[0].split(':')[0]], SK(kv[0].split()[0]))))]
bd = [e for e in fas if e['border'] <= 12]
md += ['', f'## FAs within 12 px of the border: {len(bd)} of {len(fas)}', '',
       ', '.join(f"#{e['idx']} {e['fid']} ({e['border']:.0f} px, {e['fa_class']})" for e in bd), '']
open(f'{ROOT}/reviews/S3_E_index.md', 'w').write('\n'.join(md))
print('wrote reviews/S3_errors.tsv, reviews/S3_E_index.md')
