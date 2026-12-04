# P2_mass_sheet.py : contact sheets. usage: P2_mass_sheet.py worst <npzfile> <key-prefix e.g. raw|tophat|star> <R or star> <idx,idx,..>
#                                         P2_mass_sheet.py named
# raw crops, linear display between 1st and 99.9th pct of each crop, nearest-neighbour x3 (>=40 screen px/mm); disc(s) drawn in red
# around the re-centred centre, given point = small green cross.
import sys, json, math, numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, '/lab/reviews')
from P2_mass_run import img, crop, OUT, LAB
F = 3

def tile(w, v, e, given, ctr, radii, half_mm, label):
    a, px = img(w, v, e); h = int(round(half_mm/px))
    raw, r0, c0 = crop(a, ctr[0], ctr[1], h)
    lo, hi = np.percentile(raw, [1, 99.9]); u = np.clip((raw-lo)/max(hi-lo, 1)*255, 0, 255).astype(np.uint8)
    im = Image.fromarray(u).resize((u.shape[1]*F, u.shape[0]*F), Image.NEAREST).convert('RGB'); d = ImageDraw.Draw(im)
    cy, cx = (ctr[0]-r0+0.5)*F, (ctr[1]-c0+0.5)*F
    for R in radii:
        rr = R/px*F; d.ellipse([cx-rr, cy-rr, cx+rr, cy+rr], outline=(255, 0, 0))
    gy, gx = (given[0]-r0+0.5)*F, (given[1]-c0+0.5)*F
    d.line([gx-6, gy, gx+6, gy], fill=(0, 255, 0)); d.line([gx, gy-6, gx, gy+6], fill=(0, 255, 0))
    d.rectangle([0, 0, im.size[0], 14], fill=(0, 0, 0)); d.text((2, 1), label, fill=(255, 255, 0))
    d.line([5, im.size[1]-6, 5+F/px, im.size[1]-6], fill=(255, 255, 0), width=3)  # 1 mm bar
    return im

def sheet(rows, fn):
    W = sum(t.size[0] for t in rows[0]) + 10; H = sum(r[0].size[1] for r in rows) + 4*len(rows)
    S = Image.new('RGB', (W, H), (40, 40, 40)); y = 0
    for r in rows:
        x = 0
        for t in r: S.paste(t, (x, y)); x += t.size[0] + 10
        y += r[0].size[1] + 4
    S.save(fn); print(fn, S.size)

if sys.argv[1] == 'worst':
    X = np.load(LAB+'work/r2/k9_size_b2.npy'); Z = dict(np.load(OUT+'pairs.npz')); Z.update(dict(np.load(sys.argv[2])))
    var = sys.argv[3].split('|')[0]; key = sys.argv[3]; idx = [int(i) for i in sys.argv[5].split(',')]
    rows = []
    for i in idx:
        row = X[i]; w, v = int(row[0]), ('MLO' if row[1] else 'CC')
        R = float(Z['Rstar'][i]) if sys.argv[4] == 'star' else float(sys.argv[4])
        t = []
        for e, g in (('recent', row[10:12]), ('prior', row[12:14])):
            c = Z[f'{var}|ctr|{e}'][i]; val = Z[f'{key}|{e}'][i]
            t.append(tile(w, v, e, g, c, [R], float(sys.argv[6]) if len(sys.argv) > 6 else 3.0, '#%d w%02d %s %s (%d,%d) M=%.3g R=%.2f' % (i, w, v, e, c[0], c[1], val, R)))
        rows.append(t)
    sheet(rows, OUT+(sys.argv[7] if len(sys.argv) > 7 else 'worst.png'))
else:
    N = json.load(open(OUT+'th_named.json'))
    for part in (0, 1):
        rows = []
        for k, d in enumerate(N[part*5:(part+1)*5]):
            t = []
            for e in ('recent', 'prior'):
                c = d[f'raw_{e}']['ctr']
                t.append(tile(d['w'], d['v'], e, d[f'given_{e}'], c, [2, 3, 4], 5.0, '%d. w%02d %s %s given %s ctr (%d,%d)' % (part*5+k+1, d['w'], d['v'], e, tuple(d[f'given_{e}']), c[0], c[1])))
            rows.append(t)
        sheet(rows, OUT+'named_%d.png' % (part+1))
