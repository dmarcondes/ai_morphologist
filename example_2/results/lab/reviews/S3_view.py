"""Reviewer S, round 3: frame viewer (S2_view.py pointed at round_3 and the repaired layout). RGB|LWIR side by side, boxes by class, organiser round_2 answers,
projected layout sites without a box (cyan circles).
usage: python reviews/S3_view.py f0019[,f0020] [scale]  -> /tmp/S3/view/view_<id>.png
       python reviews/S3_view.py crop out.png fid:y:x:half [fid:y:x:half ...]   (y,x may be 'm<i>' = box i)"""
import sys, json, numpy as np
from PIL import Image, ImageDraw
D = '/lab'
sys.path.insert(0, D + '/work/r3/layout')
import layout_tools as lt
COL = {'ap_plastic': (255, 255, 0), 'ap_metal': (255, 128, 0), 'at_plastic': (255, 255, 255), 'at_metal': (0, 255, 255)}


def load(fid):
    rgb = np.load(f'{D}/data/{fid}/rgb.npy'); lw = np.load(f'{D}/data/{fid}/lwir.npy')
    t = np.load(f'{D}/data/{fid}/frame_target.npz', allow_pickle=True)
    o = np.load(f'{D}/organiser_runs/round_3/outputs/{fid}.npz', allow_pickle=True)
    return rgb, lw, t['boxes'], [str(c) for c in t['classes']], o['mines'].reshape(-1, 3), float(o['threshold'])


def match(boxes, mines, thr):
    m = mines[mines[:, 2] >= thr]; m = m[np.argsort(-m[:, 2], kind='stable')]
    found = np.zeros(len(boxes), bool); used = np.zeros(len(m), bool)
    for j, (y, x, s) in enumerate(m):
        best = None
        for i, (y0, x0, y1, x1) in enumerate(boxes):
            if found[i]: continue
            dy = max(y0 - y, y - y1, 0); dx = max(x0 - x, x - x1, 0); d = (dy * dy + dx * dx) ** .5
            if d <= 2 and (best is None or d < best[0]): best = (d, i)
        if best: found[best[1]] = True; used[j] = True
    return found, m, used


def unboxed_sites(fid):
    if not lt.registered(fid): return []
    return [(s['y'], s['x'], s['label'], s['cls'], s['exp_size']) for s in lt.sites_in_view(fid, 0) if not s['boxed']]


def view(fid, sc=2):
    rgb, lw, boxes, cls, mines, thr = load(fid)
    found, m, used = match(boxes, mines, thr)
    ims = []
    for k, a in enumerate((rgb, lw)):
        im = Image.fromarray(a).resize((640 * sc, 512 * sc), Image.BICUBIC); d = ImageDraw.Draw(im)
        for i, ((y0, x0, y1, x1), c, f) in enumerate(zip(boxes, cls, found)):
            d.rectangle([x0 * sc - 2, y0 * sc - 2, x1 * sc + 2, y1 * sc + 2], outline=COL[c] if f else (255, 0, 0), width=1)
            d.text((x0 * sc, y0 * sc - 12), ('%d' % i) + ('' if f else ' MISS ' + c), fill=(255, 0, 0) if not f else COL[c])
        for (y, x, s), u in zip(m, used):
            if not u:
                d.ellipse([x * sc - 9, y * sc - 9, x * sc + 9, y * sc + 9], outline=(255, 0, 255), width=2)
                d.text((x * sc + 10, y * sc), 'FA %.1f' % s, fill=(255, 0, 255))
        for (y, x, lab, c, e) in unboxed_sites(fid):
            R = max(4, e * sc / 2 + 4)
            d.ellipse([x * sc - R, y * sc - R, x * sc + R, y * sc + R], outline=(0, 255, 255), width=1)
            d.text((x * sc - R, y * sc + R), lab.split(':')[1] + ' ' + c[:2] + c[3], fill=(0, 255, 255))
        ims.append(im)
    Wm = Image.new('RGB', (1280 * sc, 512 * sc)); Wm.paste(ims[0], (0, 0)); Wm.paste(ims[1], (640 * sc, 0))
    Wm.save(f'/tmp/S3/view/view_{fid}.png')
    meta = json.load(open(f'{D}/data/{fid}/frame.json'))
    print(fid, meta.get('time_of_day'), 'boxes', len(boxes), 'found', int(found.sum()), 'FA', int((~used).sum()),
          'AT px %.1f' % lt.frame_at_size(fid), 'unboxed sites', len(unboxed_sites(fid)))


def crop(fid, y, x, h, Z=320):
    rgb, lw, boxes, cls, mines, thr = load(fid); found, m, used = match(boxes, mines, thr)
    y0, x0 = int(round(y - h)), int(round(x - h)); s = Z / (2 * h); out = []
    for k, a in enumerate((rgb, lw)):
        p = np.zeros((2 * h, 2 * h, 3), np.uint8)
        ya, yb = max(y0, 0), min(y0 + 2 * h, 512); xa, xb = max(x0, 0), min(x0 + 2 * h, 640)
        if yb > ya and xb > xa: p[ya - y0:yb - y0, xa - x0:xb - x0] = a[ya:yb, xa:xb]
        im = Image.fromarray(p).resize((Z, Z), Image.BICUBIC); d = ImageDraw.Draw(im)
        if k == 1:
            for (b0, b1, b2, b3), c, f in zip(boxes, cls, found):
                d.rectangle([(b1 - x0) * s, (b0 - y0) * s, (b3 + 1 - x0) * s, (b2 + 1 - y0) * s], outline=COL[c] if f else (255, 0, 0))
            for (my, mx, ms), u in zip(m, used):
                cx, cy = (mx - x0 + .5) * s, (my - y0 + .5) * s
                col = (0, 255, 0) if u else (255, 0, 255)
                d.line([cx - 5, cy, cx + 5, cy], fill=col); d.line([cx, cy - 5, cx, cy + 5], fill=col)
            for (sy, sx, lab, c, e) in unboxed_sites(fid):
                cx, cy = (sx - x0 + .5) * s, (sy - y0 + .5) * s
                d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], outline=(0, 255, 255))
        d.text((3, 3), f'{fid} y{int(y)} x{int(x)} h{h}', fill=(255, 255, 0)); out.append(im)
    Wm = Image.new('RGB', (Z, 2 * Z)); Wm.paste(out[0], (0, 0)); Wm.paste(out[1], (0, Z)); return Wm


if __name__ == '__main__':
    if sys.argv[1] == 'crop':
        tiles = []
        for it in sys.argv[3:]:
            fid, y, x, h = it.split(':')
            if y.startswith('m'):
                b = load(fid)[2][int(y[1:])]; y = (b[0] + b[2]) / 2; x = (b[1] + b[3]) / 2
            tiles.append(crop(fid, float(y), float(x), int(h)))
        Wm = Image.new('RGB', (320 * len(tiles), 640))
        for i, t in enumerate(tiles): Wm.paste(t, (320 * i, 0))
        Wm.save(sys.argv[2]); print('saved', sys.argv[2])
    else:
        sc = int(sys.argv[2]) if len(sys.argv) > 2 else 2
        for f in sys.argv[1].split(','): view(f, sc)
