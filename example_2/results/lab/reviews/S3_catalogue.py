"""Reviewer S, round 3: catalogue of the physical mines. For every site of the repaired layout, its largest boxed
view (RGB on top, LWIR below, window 1.6 x the box), one sheet per session -> /tmp/S3/cat/cat_<session>.png.
Label: site index, majority class, box size px, relative size to AT, n boxed / n view."""
import sys, numpy as np
from PIL import Image, ImageDraw
D = '/lab'
sys.path.insert(0, D + '/work/r3/layout')
import layout_tools as lt
Z = 200
def crop(a, cy, cx, h):
    y0, x0 = int(round(cy - h)), int(round(cx - h)); p = np.zeros((2 * h, 2 * h, 3), np.uint8)
    ya, yb = max(y0, 0), min(y0 + 2 * h, 512); xa, xb = max(x0, 0), min(x0 + 2 * h, 640)
    p[ya - y0:yb - y0, xa - x0:xb - x0] = a[ya:yb, xa:xb]
    return Image.fromarray(p).resize((Z, Z), Image.BICUBIC)
which = sys.argv[1] if len(sys.argv) > 1 else 'largest'   # 'largest' or 'median'
for si, sess in enumerate(['morning', 'noon', 'afternoon']):
    tiles = []
    for sid in lt.session_sites(sess, kinds=['boxed']):
        info = lt.site_info(sid); best = []
        for fid in info['boxed_frames']:
            bs = lt.box_sites(fid); t = np.load(f'{D}/data/{fid}/frame_target.npz', allow_pickle=True)
            for i in np.where(bs == sid)[0]:
                y0, x0, y1, x1 = t['boxes'][i]
                if y0 <= 1 or x0 <= 1 or y1 >= 510 or x1 >= 638: continue
                best.append((max(y1 - y0, x1 - x0) + 1, fid, i))
        if not best: continue
        best.sort()
        sz, fid, i = best[-1] if which == 'largest' else best[len(best) // 2]
        t = np.load(f'{D}/data/{fid}/frame_target.npz', allow_pickle=True); y0, x0, y1, x1 = t['boxes'][i]
        h = int(max(10, round(0.8 * sz))); cy, cx = (y0 + y1) / 2, (x0 + x1) / 2
        im = Image.new('RGB', (Z, 2 * Z + 28)); d = ImageDraw.Draw(im)
        im.paste(crop(np.load(f'{D}/data/{fid}/rgb.npy'), cy, cx, h), (0, 28)); im.paste(crop(np.load(f'{D}/data/{fid}/lwir.npy'), cy, cx, h), (0, 28 + Z))
        d.text((2, 1), f"{info['label']} {info['cls']} {fid}", fill=(255, 255, 255))
        d.text((2, 14), f"box {sz}px rel {info['rel_size']:.2f} boxed {info['n_boxed']}/{info['n_view']}", fill=(255, 255, 0))
        tiles.append(im)
    n = len(tiles); cols = 7; rows = (n + cols - 1) // cols
    W = Image.new('RGB', (cols * (Z + 4), rows * (2 * Z + 32)))
    for k, im in enumerate(tiles): W.paste(im, ((k % cols) * (Z + 4), (k // cols) * (2 * Z + 32)))
    W.save(f'/tmp/S3/cat/cat_{sess}_{which}.png'); print(sess, n, W.size)
