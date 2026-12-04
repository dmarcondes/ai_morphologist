"""Overview of the training data: per image, the number of painted calcifications, the paint area, the number and size of target regions,
the air level, the share of clipped pixels. Writes work/data_overview.csv and prints a summary."""
import numpy as np, json, glob, os
from scipy import ndimage as ndi
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
rows = []
for d in sorted(glob.glob(os.path.join(ROOT, 'data', 'w*'))):
    w = os.path.basename(d)
    for n in ('CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior'):
        a = np.load(f'{d}/{n}.npy'); t = np.load(f'{d}/{n}_target.npz'); m = json.load(open(f'{d}/{n}.json')); px = m['pixel_size_mm']
        hist = np.bincount(a[::8, ::8].ravel(), minlength=4096); air = int(np.argmax(hist[:1000]))
        lab, nr = ndi.label(t['region_mask'], structure=np.ones((3, 3)))
        ar = ndi.sum(t['region_mask'], lab, range(1, nr+1))*px*px if nr else []
        mc = t['mc']; inreg = int(sum(t['region_mask'][int(round(y)), int(round(x))] for y, x, _ in mc)) if len(mc) else 0
        rows.append(dict(woman=w, image=n, px=px, rows=a.shape[0], cols=a.shape[1], air=air, clipped=float((a >= 4000).mean()),
                         n_mc=len(mc), mc_in_region=inreg, paint_px=int(t['mc_mask'].sum()), n_regions=nr,
                         region_diam_mm=';'.join(f'{2*np.sqrt(x/np.pi):.1f}' for x in ar),
                         mc_area_med=float(np.median(mc[:, 2])) if len(mc) else 0))
import csv
with open(os.path.join(ROOT, 'writer/work/data_overview.csv'), 'w') as f:
    wr = csv.DictWriter(f, rows[0].keys()); wr.writeheader(); wr.writerows(rows)
rec = [r for r in rows if 'recent' in r['image']]; pri = [r for r in rows if 'prior' in r['image']]
print('images', len(rows), 'recent with region', sum(r['n_regions'] > 0 for r in rec), 'prior with region', sum(r['n_regions'] > 0 for r in pri))
print('target regions on recent', sum(r['n_regions'] for r in rec))
d = [float(x) for r in rec for x in r['region_diam_mm'].split(';') if x]
print('region equivalent diameter mm: min %.1f median %.1f max %.1f' % (min(d), np.median(d), max(d)))
print('painted mc: recent', sum(r['n_mc'] for r in rec), 'of which in regions', sum(r['mc_in_region'] for r in rec), '; prior', sum(r['n_mc'] for r in pri))
nin = [r['mc_in_region'] for r in rec if r['n_regions']]
print('painted mc inside target regions per image with a region: ', sorted(nin))
print('air level: min %d max %d' % (min(r['air'] for r in rows), max(r['air'] for r in rows)))
