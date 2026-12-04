# resp1.py : checks for the rebuttal reports/RESPONSE_1.md -> work/resp1.txt (delivered operator, nothing re-estimated).
# (a) the nipple of temporal.nipple on the four images of w21, w19, w37 (referees M 1a, S 2.9, P A3): position in mm and as a fraction of the image.
# (b) answers (score >= mc_threshold) of the delivered run (work/final_out) within 1 mm of the array border (referee E 3b).
# (c) the regions of the delivered run on the prior images: number with score above 3 (referee P A2) and the scores of w09 (referee M 1e).
import sys, json, pickle, numpy as np
sys.path.insert(0, 'operators/final')
from detect import grains
import temporal
out = open('work/resp1.txt', 'w')
def P(*a):
    print(*a); print(*a, file=out); out.flush()
IM = ['CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior']
W = ['w%02d' % i for i in range(1, 39)]
P('(a) nipple estimate (temporal.nipple): y, x in mm from the origin of the grid; image height, width in mm')
for w, ims in (('w21', ['MLO_recent', 'MLO_prior']), ('w19', ['MLO_recent', 'MLO_prior']), ('w37', ['MLO_recent', 'MLO_prior'])):
    for im in ims:
        a = np.load(f'data/{w}/{im}.npy'); m = json.load(open(f'data/{w}/{im}.json')); px = m['pixel_size_mm']
        o, geo = grains(a, px=px)
        nip, side = temporal.nipple(geo['d'] > 0, geo['q']); off = np.array(geo['off'], float)*px
        P(f'  {w} {im:10s} nipple y {nip[0]+off[0]:6.1f} x {nip[1]+off[1]:6.1f} | image {a.shape[0]*px:6.1f} x {a.shape[1]*px:6.1f} mm | y fraction {(nip[0]+off[0])/(a.shape[0]*px):.2f} | side {side}')
P('(b) answers within 1 mm of the array border')
n = 0; tot = 0; imgs = set(); sc = []
for w in W:
    r = pickle.load(open(f'work/final_out/{w}.pkl', 'rb'))
    for im in IM:
        m = json.load(open(f'data/{w}/{im}.json')); px = m['pixel_size_mm']; mc = np.asarray(r[im]['mc']).reshape(-1, 3)
        mc = mc[mc[:, 2] >= r[im]['mc_threshold']]; tot += len(mc)
        d = np.minimum.reduce([mc[:, 0], mc[:, 1], m['rows']-1-mc[:, 0], m['cols']-1-mc[:, 1]])*px
        k = d <= 1.0
        if k.any(): imgs.add((w, im)); n += int(k.sum()); sc += list(mc[k, 2])
P(f'  answers {tot} | within 1 mm of the array border {n} in {len(imgs)} images | scores min {min(sc):.1f} median {np.median(sc):.1f} max {max(sc):.1f}')
P('(c) regions on the prior images')
best = {}
for w in W:
    r = pickle.load(open(f'work/final_out/{w}.pkl', 'rb'))
    s = [g[2] for im in IM[2:] for g in r[im]['regs']]
    if s: best[w] = max(s)
P('  women with a region on a prior image', len(best), '| best prior score above 3:', ' '.join(f'{w} {v:.1f}' for w, v in sorted(best.items(), key=lambda t: -t[1]) if v > 3))
r = pickle.load(open('work/final_out/w09.pkl', 'rb'))
P('  w09:', {im: [(round(float(g[0])), round(float(g[1])), round(float(g[2]), 2)) for g in r[im]['regs']] for im in IM})
