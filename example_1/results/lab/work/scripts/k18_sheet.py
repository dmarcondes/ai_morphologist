# k18_sheet.py [grtag=b3] [per=4] : K18, a stratified random sample of the calcification answers (S >= ln 7) AWAY from paint, to be read.
#  strata: image without any paint | image with paint (answer > 4 px from paint)  x  score [ln 7, 4), [4, 8), >= 8  x  fine object | body.
#  per stratum `per` answers drawn at random (seed 0) over all 152 images. Tile = zoom (64 px = 4.5 mm, x3, stretched on itself) + context
#  (192 px = 13.4 mm, stretched 1-99.9 %). -> work/r2/fig/k18_sheet_{0,1}.png, list in work/r2/k18_sheet.txt (to be annotated by reading).
import sys, math, numpy as np
sys.path.insert(0, 'work/scripts')
from objlib import *
from PIL import Image, ImageDraw
tag = sys.argv[1] if len(sys.argv) > 1 else 'b3'; per = int(sys.argv[2]) if len(sys.argv) > 2 else 4
rows = []
for w in WOMEN:
    D = load(tag, w, target=True)
    for im in IM:
        d = D[im]; a = (d['S'] >= math.log(7)) & (d['paint'] <= 0)
        for i in np.nonzero(a)[0]:
            rows.append((w, im, float(d['c'][i, 0]), float(d['c'][i, 1]), float(d['S'][i]), int(d['ib'][i] >= 0), float(d['A'][i]), int(d['paint'][i]), float(d['o'][i, C['dskin']]), int(d['o'][i, C['oct']])))
n = len(rows); S = np.array([r[4] for r in rows]); body = np.array([r[5] for r in rows]); nop = np.array([r[7] for r in rows]) == -1
print(f'answers away from paint: {n} (in images without any paint {nop.sum()}, in images with paint {(~nop).sum()}); bodies {body.sum()}, fine {(1-body).sum()}')
rng = np.random.default_rng(0); pick = []
print('stratum (image, score, type): number of answers')
for ip, pn in ((True, 'no paint in image'), (False, 'image with paint')):
    for lo, hi in ((math.log(7), 4), (4, 8), (8, 1e9)):
        for b in (0, 1):
            idx = np.nonzero((nop == ip) & (S >= lo) & (S < hi) & (body == b))[0]
            print('  %-18s | S in [%.1f, %s) | %s: %d' % (pn, lo, '%.0f' % hi if hi < 1e8 else 'inf', 'body' if b else 'fine', len(idx)))
            pick += list(rng.choice(idx, min(per, len(idx)), replace=False))
out = open('work/r2/k18_sheet.txt', 'w'); out.write('# no | woman image (y, x) | S | type | area mm2 | octave | mm from skin | image has paint\n')
Z = 32; Cx = 96; TW, TH = 2*192+4, 192+4; cols = 4; per_sheet = 24
for sh in range(math.ceil(len(pick)/per_sheet)):
    sel = pick[sh*per_sheet:(sh+1)*per_sheet]; sheet = Image.new('L', (cols*TW, math.ceil(len(sel)/cols)*TH), 0); dr = ImageDraw.Draw(sheet)
    for t, i in enumerate(sel):
        w, im, y, x, s, b, A, p, dsk, oc = rows[i]; a = np.load(f'data/{w}/{im}.npy', mmap_mode='r'); y0, x0 = int(round(y)), int(round(x))
        def crop(h):
            c = np.zeros((2*h, 2*h), np.float32); ys = slice(max(0, y0-h), min(a.shape[0], y0+h)); xs = slice(max(0, x0-h), min(a.shape[1], x0+h))
            c[ys.start-(y0-h):ys.stop-(y0-h), xs.start-(x0-h):xs.stop-(x0-h)] = a[ys, xs]; return c
        z = crop(Z); lo, hi = np.percentile(z, 1), z.max(); z = np.clip((z-lo)/max(hi-lo, 1), 0, 1)
        c = crop(Cx); lo, hi = np.percentile(c[c > 0] if (c > 0).any() else c, 1), np.percentile(c, 99.9); c = np.clip((c-lo)/max(hi-lo, 1), 0, 1)
        ox, oy = (t % cols)*TW, (t//cols)*TH
        sheet.paste(Image.fromarray((255*z).astype(np.uint8)).resize((192, 192), Image.NEAREST), (ox, oy)); sheet.paste(Image.fromarray((255*c).astype(np.uint8)), (ox+194, oy))
        dr.rectangle([ox+194+Cx-Z, oy+Cx-Z, ox+194+Cx+Z, oy+Cx+Z], outline=255); dr.text((ox+3, oy+2), str(sh*per_sheet+t+1), fill=255)
        out.write('%2d | %s %-10s (%4d,%4d) | S %5.1f | %s | %5.2f | %d | %5.1f | %s\n' % (sh*per_sheet+t+1, w, im, y0, x0, s, 'body' if b else 'fine', A, oc, dsk, 'no' if p == -1 else 'yes'))
    sheet.save(f'work/r2/fig/k18_sheet_{sh}.png')
out.close(); print(open('work/r2/k18_sheet.txt').read())
