"""S2_A_montage.py: per-site montages (boxed top row, unboxed bottom row) and check overlays f0020/f0185.
Inputs: /tmp/S2/A/cases.tsv. Outputs: /tmp/S2/A/site_*.png, montage_index.txt, check_f0020.png, check_f0185.png"""
import csv, sys
import numpy as np
from PIL import Image, ImageDraw

LAB = '/lab'
sys.path.insert(0, f'{LAB}/work/r2/layout')
import layout_tools as lt  # noqa
OUT = '/tmp/S2/A'
H, W = 512, 640
T = 150; CAP = 16; GAP = 6
R = list(csv.DictReader(open(f'{OUT}/cases.tsv'), delimiter='\t'))
for r in R:
    for k in ('boxed',):
        r[k] = int(r[k])
    for k in ('exp_size', 'at_size', 'y', 'x', 'border', 'op_score'):
        r[k] = float(r[k])
IMG = {}


def img(fid, kind):
    if (fid, kind) not in IMG:
        IMG[(fid, kind)] = np.load(f'{LAB}/data/{fid}/{kind}.npy')
    return IMG[(fid, kind)]


def crop(a, y, x, hw):
    y0, y1 = int(round(y - hw)), int(round(y + hw)) + 1
    x0, x1 = int(round(x - hw)), int(round(x + hw)) + 1
    out = np.full((y1 - y0, x1 - x0, 3), 128, np.uint8)
    sy0, sy1, sx0, sx1 = max(y0, 0), min(y1, H), max(x0, 0), min(x1, W)
    out[sy0 - y0:sy1 - y0, sx0 - x0:sx1 - x0] = a[sy0:sy1, sx0:sx1]
    im = Image.fromarray(out).resize((T, T), Image.BICUBIC)
    d = ImageDraw.Draw(im); c = T // 2; L = 10
    for (a0, b0, a1, b1) in [(c, 0, c, L), (c, T - 1 - L, c, T - 1), (0, c, L, c), (T - 1 - L, c, T - 1, c)]:
        d.line([(a0, b0), (a1, b1)], fill=(255, 0, 255), width=2)
    return im


def tile(r):
    t = Image.new('RGB', (2 * T + 2, T + CAP), (255, 255, 255))
    hw = 1.2 * r['at_size']
    t.paste(crop(img(r['frame'], 'rgb'), r['y'], r['x'], hw), (0, CAP))
    t.paste(crop(img(r['frame'], 'lwir'), r['y'], r['x'], hw), (T + 2, CAP))
    ImageDraw.Draw(t).text((2, 2), f"{r['frame']} es={r['exp_size']:.1f} op={r['op_score']:.1f}", fill=(0, 0, 0))
    return t


def pick(cs, n=8):
    cs = sorted(cs, key=lambda r: -r['exp_size'])
    out = []
    for r in cs:
        if all(abs(int(r['frame'][1:]) - int(q['frame'][1:])) >= 3 for q in out):
            out.append(r)
        if len(out) == n:
            return out
    for r in cs:  # relax spacing if needed
        if r not in out and all(r['frame'] != q['frame'] for q in out):
            out.append(r)
        if len(out) == n:
            break
    return out


inner = [r for r in R if r['border'] >= 1.0 * r['at_size']]
sites = sorted(set(r['site'] for r in inner))
unb = {s: sum(1 for r in inner if r['site'] == s and not r['boxed']) for s in sites}
top = sorted(sites, key=lambda s: -unb[s])[:14]
idx = []
TW = 2 * T + 2
for s in top:
    b = pick([r for r in inner if r['site'] == s and r['boxed']])
    u = pick([r for r in inner if r['site'] == s and not r['boxed']])
    M = Image.new('RGB', (8 * TW + 9 * GAP, 2 * (T + CAP) + 3 * GAP + 20), (255, 255, 255))
    cls = [r['cls'] for r in R if r['site'] == s][0]
    nb = sum(1 for r in inner if r['site'] == s and r['boxed'])
    ImageDraw.Draw(M).text((GAP, 4), f"{s} {cls}  (centre >= 1 AT inside: boxed {nb}, unboxed {unb[s]})  "
                           f"top: BOXED  bottom: UNBOXED  each tile: RGB | LWIR, half-width 1.2 AT", fill=(0, 0, 0))
    for row, cs in enumerate((b, u)):
        for i, r in enumerate(cs):
            M.paste(tile(r), (GAP + i * (TW + GAP), 20 + GAP + row * (T + CAP + GAP)))
    fn = f"site_{s.replace(':', '_')}.png"
    M.save(f'{OUT}/{fn}')
    idx.append(f"{fn}\t{s}\t{cls}\tinner_cases_boxed={nb}\tinner_cases_unboxed={unb[s]}\tshown_boxed={len(b)}\tshown_unboxed={len(u)}")
open(f'{OUT}/montage_index.txt', 'w').write('\n'.join(idx) + '\n')
print('\n'.join(idx))

# check overlays
for fid in ('f0020', 'f0185'):
    im = Image.fromarray(img(fid, 'rgb')).resize((2 * W, 2 * H), Image.NEAREST)
    d = ImageDraw.Draw(im)
    t = np.load(f'{LAB}/data/{fid}/frame_target.npz')
    for (y0, x0, y1, x1) in t['boxes']:
        d.rectangle([2 * x0, 2 * y0, 2 * x1 + 1, 2 * y1 + 1], outline=(255, 255, 0), width=1)
    for v in lt.sites_in_view(fid, 0):
        c = (0, 255, 0) if v['boxed'] else (255, 0, 0)
        rr = max(v['exp_size'], 4)
        cy, cx = 2 * v['y'] + 0.5, 2 * v['x'] + 0.5
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=c, width=2)
        d.text((cx + rr + 2, cy - 6), v['label'].split(':')[1], fill=c)
    d.text((6, 6), f'{fid}: yellow = boxes, circles = projected sites (green boxed, red unboxed), r = exp_size px at 2x',
           fill=(255, 255, 255))
    im.save(f'{OUT}/check_{fid}.png')
