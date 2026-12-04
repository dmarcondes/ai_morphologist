"""Crops (rgb | lwir, 96 px, x3) around answer points of run B that found no mine, lie within <dmax> px of the frame border and
have no false point of run A within 10 px. usage: s14_crops_points.py <run A> <run B> <dmax> out.png"""
import numpy as np, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'lib')); from common import *
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
A, B, dmax, out = sys.argv[1], sys.argv[2], float(sys.argv[3]), sys.argv[4]; items = []
def falses(run, f):
    o = np.load(os.path.join(run, f + '.npz')); b, c = targets(f); m = o['mines']; ans = m[m[:, 2] >= float(o['threshold'])]; found, used, _ = match(b, ans); return ans[~used]
for f in FRAMES:
    fa, fb = falses(A, f), falses(B, f)
    for p in fb:
        if min(p[0], p[1], 511 - p[0], 639 - p[1]) > dmax: continue
        if len(fa) and np.hypot(fa[:, 0] - p[0], fa[:, 1] - p[1]).min() < 10: continue
        items.append((f, p))
print(len(items), 'points'); items = items[:24]; n = len(items); fig, ax = plt.subplots((n + 3) // 4, 8, figsize=(16, 2.1 * ((n + 3) // 4)), squeeze=False)
for a in ax.ravel(): a.axis('off')
for i, (f, p) in enumerate(items):
    u = load(f); y, x = int(round(p[0])), int(round(p[1])); h = 48
    for j, im in enumerate((u['rgb'], u['lwir'])):
        pad = np.pad(im, ((h, h), (h, h), (0, 0)), constant_values=128); cr = pad[y:y + 2 * h, x:x + 2 * h]; a = ax[i // 4, 2 * (i % 4) + j]; a.imshow(cr, interpolation='nearest')
        a.plot([h - 9, h - 5], [h, h], 'w-', lw=1); a.plot([h + 5, h + 9], [h, h], 'w-', lw=1); a.plot([h, h], [h - 9, h - 5], 'w-', lw=1); a.plot([h, h], [h + 5, h + 9], 'w-', lw=1)
        for b in u['boxes']: a.add_patch(plt.Rectangle((b[1] - x + h - .5, b[0] - y + h - .5), b[3] - b[1] + 1, b[2] - b[0] + 1, fill=False, ec='cyan', lw=.8))
        a.set_xlim(-.5, 2 * h - .5); a.set_ylim(2 * h - .5, -.5)
        if j == 0: a.set_title('%s (%d,%d) %.1f' % (f, y, x, p[2]), fontsize=8)
plt.tight_layout(); plt.savefig(out, dpi=75)
