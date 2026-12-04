"""Reply to RESPONSE_2, commitment L11: crops of MLO images around painted strokes near the pectoral muscle.
Block-mean downsampling by f, display = ln(raw+1) windowed on the crop; paint strokes as cyan (outside targets) or
orange (inside) circles; target outline green. Left: clean; right: overlay. Writes reviews/S_fig/r2/muscle/crop_*.png.
Also prints painted strokes that recur at the same detector position in different women (same pixel size)."""
import sys, json, csv, numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
LAB = '/lab'; OUT = LAB+'/reviews/S_fig/r2/muscle'
S = list(csv.DictReader(open(LAB+'/reviews/S_results/r2_muscle_strokes.csv')))
def crop(w, rnd, r0, r1, c0, c1, f=3, lo=2, hi=99.9):
    a = np.load(f'{LAB}/data/{w}/MLO_{rnd}.npy', mmap_mode='r'); t = np.load(f'{LAB}/data/{w}/MLO_{rnd}_target.npz')
    r0, c0 = max(r0, 0), max(c0, 0); r1, c1 = min(r1, a.shape[0]), min(c1, a.shape[1])
    r1 -= (r1-r0) % f; c1 -= (c1-c0) % f
    g = np.log(np.asarray(a[r0:r1, c0:c1], np.float32)+1).reshape((r1-r0)//f, f, (c1-c0)//f, f).mean((1, 3))
    v0, v1 = np.percentile(g, [lo, hi]); u = (255*np.clip((g-v0)/(v1-v0), 0, 1)**0.8).astype(np.uint8)
    im = Image.fromarray(u).convert('RGB'); ov = im.copy(); d = ImageDraw.Draw(ov)
    tm = t['region_mask'][r0:r1:f, c0:c1:f]; e = tm & ~ndi.binary_erosion(tm)
    for y, x in zip(*np.nonzero(e)): ov.putpixel((int(x), int(y)), (0, 255, 0))
    for s in S:
        if s['woman'] == w and s['rnd'] == rnd:
            y, x = (float(s['row'])-r0)/f, (float(s['col'])-c0)/f
            if 0 <= y < u.shape[0] and 0 <= x < u.shape[1]:
                d.ellipse([x-6, y-6, x+6, y+6], outline=(255, 140, 0) if s['in_target'] == '1' else (0, 255, 255))
    W = Image.new('RGB', (2*im.width+6, im.height), (255, 255, 255)); W.paste(im, (0, 0)); W.paste(ov, (im.width+6, 0))
    W.save(f'{OUT}/crop_{w}_MLO_{rnd}_{r0}_{c0}.png'); print(w, rnd, (r0, r1, c0, c1), 'f', f, W.size)
if __name__ == '__main__':
    for arg in sys.argv[1:]:
        p = arg.split(','); crop(p[0], p[1], *map(int, p[2:6]), f=int(p[6]) if len(p) > 6 else 3)
    # recurrence of painted strokes at the same detector position in different women
    px = {}
    for s in S:
        k = (s['woman'], s['rnd'])
        if k not in px: px[k] = json.load(open(f"{LAB}/data/{s['woman']}/MLO_{s['rnd']}.json"))['pixel_size_mm']
    P = [(s['woman'], s['rnd'], float(s['row']), float(s['col']), float(s['area_mm2']), s['in_target']) for s in S]
    rec = {}
    for i, a in enumerate(P):
        for b in P[i+1:]:
            if a[0] != b[0] and px[(a[0], a[1])] == px[(b[0], b[1])] and abs(a[2]-b[2]) <= 4 and abs(a[3]-b[3]) <= 4:
                rec.setdefault((a[0], a[1]), set()).add((round(a[2]), round(a[3]), a[4], a[5])); rec.setdefault((b[0], b[1]), set()).add((round(b[2]), round(b[3]), b[4], b[5]))
    print('strokes recurring within 4 px at the same (row, col) in another woman, same pixel size:')
    for k in sorted(rec):
        n = sum(1 for s in S if (s['woman'], s['rnd']) == k)
        print(k, 'px', px[k], len(rec[k]), 'of', n, 'max area', max(x[2] for x in rec[k]), 'in target', sum(x[3] == '1' for x in rec[k]))
