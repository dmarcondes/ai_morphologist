# Reviewer M, reply 1: recent crop at the false region against the prior crop at the place where reviewer P reports the same
# object (REVIEW_P_1.md, table A0), and at the place the operator's nipple frame predicts (reviews/M1/fig/crops_index.csv).
# Output: reviews/M1/fig/reply_<woman>_<view>.png and the distances in mm on stdout.
import json, sys
import numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
LAB = '/lab'
CASES = [  # woman, view, recent (y, x), prior by P (y, x), prior by nipple frame (y, x)
    ('w12', 'CC', (3320, 2845), (3215, 2745), (3182, 2817)),
    ('w31', 'MLO', (668, 2476), (918, 2822), (740, 2528)),
    ('w28', 'CC', (2186, 99), (2105, 175), (2033, 99)),
    ('w21', 'MLO', (3061, 1312), (3030, 1293), (526, 1938)),
]
def load(w, im):
    a = np.load(f'{LAB}/data/{w}/{im}.npy').astype(float)
    px = json.load(open(f'{LAB}/data/{w}/{im}.json'))['pixel_size_mm']
    return a, px
def crop(a, cy, cx, h):
    y0, y1, x0, x1 = max(0, cy-h), min(a.shape[0], cy+h), max(0, cx-h), min(a.shape[1], cx+h)
    return a[y0:y1, x0:x1], (x0, x1, y1, y0)
def show(ax, a, c, half_mm, px, title, marks=()):
    h = int(round(half_mm/px)); c_, ext = crop(a, int(c[0]), int(c[1]), h)
    lo, hi = np.percentile(c_, [1, 99.9])
    ax.imshow(c_, cmap='gray', vmin=lo, vmax=hi, extent=ext, interpolation='bicubic')
    for (m, col) in marks:
        if ext[3] <= m[0] <= ext[2] and ext[0] <= m[1] <= ext[1]:
            ax.plot([m[1]], [m[0]], '+', color=col, ms=14, mew=1)
    ax.set_title(title, fontsize=9)
for w, v, r, pp, pn in CASES:
    R, px = load(w, f'{v}_recent'); P, pxp = load(w, f'{v}_prior')
    d = np.hypot(pp[0]-pn[0], pp[1]-pn[1])*pxp
    print(f'{w} {v}: pixel {px} / {pxp} mm; P place to nipple-frame place on prior: {d:.1f} mm; shapes {R.shape} {P.shape}')
    fig, ax = plt.subplots(2, 3, figsize=(18, 12))
    show(ax[0, 0], R, r, 5, px, f'{w} {v} recent at {r}, 10 mm')
    show(ax[0, 1], P, pp, 5, pxp, f'prior at P place {pp}, 10 mm')
    show(ax[0, 2], P, pn, 5, pxp, f'prior at nipple-frame place {pn}, 10 mm')
    show(ax[1, 0], R, r, 15, px, 'recent, 30 mm', [(r, 'c')])
    show(ax[1, 1], P, pp, 15, pxp, 'prior at P place, 30 mm (yellow P, magenta frame)', [(pp, 'y'), (pn, 'm')])
    show(ax[1, 2], P, pn, 15, pxp, 'prior at nipple-frame place, 30 mm', [(pp, 'y'), (pn, 'm')])
    fig.tight_layout(); fig.savefig(f'{LAB}/reviews/M1/fig/reply_{w}_{v}.png', dpi=70); plt.close(fig)
