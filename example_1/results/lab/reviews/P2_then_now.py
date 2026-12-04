"""The same cluster then and now, at places matched by eye (sheets /tmp/p2/mass/named_1.png, /tmp/p2/time/*.png): operator marks (all scores
>= -3 kept in the output file, with score) and painted strokes (area mm2, height H as in P2_height.py) within RAD mm of the cluster centre,
in the recent and in the prior image."""
import json, numpy as np, scipy.ndimage as ndi
from skimage.measure import regionprops, label
O = 'organiser_runs/round_2/outputs'; RAD = 3.0
S = [('w09', 'CC', (895, 190), (1095, 282)), ('w08', 'CC', (2801, 1218), (2630, 1137)), ('w34', 'CC', (1766, 1642), (1669, 1688)), ('w34', 'MLO', (2173, 1458), (1803, 1419)),
     ('w34', 'CC', (2069, 1566), (1712, 1472)), ('w38', 'CC', (1676, 2669), (1810, 2516))]
for w, v, cr, cp in S:
    print(f'{w} {v}')
    for ex, c in (('recent', cr), ('prior', cp)):
        im = f'{v}_{ex}'; o = np.load(f'{O}/{w}/{im}.npz'); t = np.load(f'data/{w}/{im}_target.npz'); px = json.load(open(f'data/{w}/{im}.json'))['pixel_size_mm']
        mc = o['mc']; d = np.hypot(mc[:, 0]-c[0], mc[:, 1]-c[1])*px; m = mc[d <= RAD]; thr = float(o['mc_threshold'])
        I = np.load(f'data/{w}/{im}.npy', mmap_mode='r'); h = int(RAD/px)+20; y0, x0 = max(c[0]-h, 0), max(c[1]-h, 0)
        G = ndi.gaussian_filter(np.log(np.asarray(I[y0:c[0]+h, x0:c[1]+h], float)+1), 1.0); lab = label(t['mc_mask'][y0:c[0]+h, x0:c[1]+h], connectivity=2); st = []
        for p in regionprops(lab):
            if np.hypot(p.centroid[0]+y0-c[0], p.centroid[1]+x0-c[1])*px > RAD: continue
            mm = lab == p.label; ring = ndi.binary_dilation(mm, iterations=5) & ~ndi.binary_dilation(mm, iterations=2) & (lab == 0)
            st.append((p.area*px*px, G[mm].max()-np.median(G[ring])))
        st.sort(reverse=True)
        print(f'  {ex:6s} centre {c}: marks answered (score >= {thr:.2f}) {int((m[:,2]>=thr).sum())}, all marks in file {len(m)}, scores {np.sort(m[:,2])[::-1].round(1).tolist()}')
        print(f'         paint strokes {len(st)}: total area {sum(a for a, _ in st):.2f} mm2; (area, H) ' + ', '.join(f'({a:.2f}, {hh:.2f})' for a, hh in st))
