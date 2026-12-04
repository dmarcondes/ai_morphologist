# r2_view.py <run dir> <out.png> <half px> w:image:y:x ... : for each place three tiles in a row: the image (stretched on the tile),
# the same with the run's calcification answers (yellow dots), the paint (cyan outline) and the place (red cross at the border), and the
# context at 4 x the field. To read the errors one by one.
import sys, pickle, numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
run, out, half = sys.argv[1], sys.argv[2], int(sys.argv[3]); T = 420; rows = []
def tile(a, cy, cx, h):
    y0, x0 = int(cy)-h, int(cx)-h; t = np.zeros((2*h, 2*h), np.float32)
    ys = slice(max(y0, 0), min(y0+2*h, a.shape[0])); xs = slice(max(x0, 0), min(x0+2*h, a.shape[1]))
    t[ys.start-y0:ys.stop-y0, xs.start-x0:xs.stop-x0] = a[ys, xs]
    v = t[t > 0]; lo, hi = (np.percentile(v, 1), np.percentile(v, 99.9)) if len(v) else (0, 1)
    return Image.fromarray((255*np.clip((t-lo)/max(hi-lo, 1e-6), 0, 1)).astype(np.uint8)).resize((T, T), Image.LANCZOS).convert('RGB'), y0, x0
for it in sys.argv[4:]:
    w, im, y, x = it.split(':'); y, x = float(y), float(x)
    a = np.load(f'data/{w}/{im}.npy').astype(np.float32); tg = np.load(f'data/{w}/{im}_target.npz'); r = pickle.load(open(f'{run}/{w}.pkl', 'rb'))
    t0, y0, x0 = tile(a, y, x, half); t1 = t0.copy(); d = ImageDraw.Draw(t1); z = T/(2*half)
    mm = tg['mc_mask'] > 0; edge = mm & ~ndi.binary_erosion(mm)
    for (py, px_) in np.argwhere(edge[max(y0, 0):y0+2*half, max(x0, 0):x0+2*half]):
        yy = (py+max(y0, 0)-y0)*z; xx = (px_+max(x0, 0)-x0)*z; d.point((xx, yy), fill=(0, 255, 255))
    rm = tg['region_mask'] > 0; redge = rm & ~ndi.binary_erosion(rm)
    for (py, px_) in np.argwhere(redge[max(y0, 0):y0+2*half, max(x0, 0):x0+2*half]):
        d.point(((px_+max(x0, 0)-x0)*z, (py+max(y0, 0)-y0)*z), fill=(0, 255, 0))
    mc = np.asarray(r[im]['mc']).reshape(-1, 3)
    for (my, mx, ms) in mc:
        if abs(my-y) < half and abs(mx-x) < half and ms >= -3:
            c = (255, 255, 0) if ms >= r[im]['mc_threshold'] else (255, 120, 0); q = 5 if ms >= r[im]['mc_threshold'] else 3
            d.ellipse(((mx-x0)*z-q, (my-y0)*z-q, (mx-x0)*z+q, (my-y0)*z+q), outline=c)
    d.text((4, 4), f'{w} {im} ({y:.0f},{x:.0f})', fill=(255, 0, 0))
    t2, _, _ = tile(a, y, x, 4*half); d2 = ImageDraw.Draw(t2); d2.rectangle((T*3/8, T*3/8, T*5/8, T*5/8), outline=(255, 0, 0))
    row = Image.new('RGB', (3*T+8, T)); row.paste(t0, (0, 0)); row.paste(t1, (T+4, 0)); row.paste(t2, (2*T+8, 0)); rows.append(row)
sheet = Image.new('RGB', (3*T+8, (T+4)*len(rows)))
for i, rw in enumerate(rows): sheet.paste(rw, (0, i*(T+4)))
sheet.save(out); print(out, sheet.size)
