# k1_sheet.py w im [n=24] [grtag=b1] : sheet of the n largest bodies of image im of woman w (grain table of the cache; bodies recomputed to
# get the owner image): crop of the grey image with the outline of the body (red) and of the paint (cyan). -> work/r2/fig/k1_sheet_<w>_<im>.png
import sys, pickle, numpy as np
sys.path.insert(0, 'work/scripts')
from k1_lib import *
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
w, im = sys.argv[1:3]; places = [tuple(int(v) for v in a.split(',')) for a in sys.argv[3:] if ',' in a]; rest = [a for a in sys.argv[3:] if ',' not in a]
n = int(rest[0]) if rest else 24; tag = rest[1] if len(rest) > 1 else 'b1'; EXT = int(rest[2]) if len(rest) > 2 else detect.EXTENT
gr, geo = pickle.load(open(f'work/r2/gr_{tag}/{w}.pkl', 'rb'))[im]
P = prep(w, im); J, S = P['J'], P['S']; oy, ox = P['off']; px = P['px']; C = detect.C; B = body.B
s = gr[:, C['W']] >= detect.TB
G, hold, sy, sx, T, own, fit = body.bodies(J, S, np.round(gr[s, 0]-oy), np.round(gr[s, 1]-ox), 2**gr[s, C['oct']], int(np.pi*(detect.BODY_MAX_MM/2/px)**2), detect.L_SAT, P['an'], EXT)
tg = np.load(f'data/{w}/{im}_target.npz')['mc_mask'][oy:oy+J.shape[0], ox:ox+J.shape[1]] > 0
order = np.argsort(-T[:, B['Af']])[:n]; nc = 6; nr = -(-len(order)//nc)
fig, ax = plt.subplots(nr, nc, figsize=(3*nc, 3.2*nr), squeeze=False)
for a in ax.ravel(): a.axis('off')
for k, i in enumerate(order):
    r = T[i]; cy, cx = int(r[B['cy']]), int(r[B['cx']]); h = int(max(40, 0.8*max(r[B['y1']]-r[B['y0']], r[B['x1']]-r[B['x0']])+12))
    y0, y1, x0, x1 = max(cy-h, 0), min(cy+h, J.shape[0]), max(cx-h, 0), min(cx+h, J.shape[1])
    a = ax.ravel()[k]; c = S[y0:y1, x0:x1]; a.imshow(c, cmap='gray', vmin=np.percentile(c, 1), vmax=c.max(), interpolation='nearest')
    a.contour(own[y0:y1, x0:x1] == r[0], [0.5], colors='r', linewidths=0.7)
    if tg[y0:y1, x0:x1].any(): a.contour(tg[y0:y1, x0:x1], [0.5], colors='c', linewidths=0.5)
    a.set_title('(%d,%d) %.2f mm2 G %.0f S %.0f\nrim %.2f hole %.2f ax %.1f/%.1f sat %.1f' % (cy+oy, cx+ox, r[B['Af']]*px*px, r[B['G']], r[B['S']], r[B['rim']], r[B['hole']], r[B['major']]*px, r[B['minor']]*px, r[B['sat']]), fontsize=8)
if places:
    plt.close(fig); nc = min(len(places), 4); nr = -(-len(places)//nc); fig, ax = plt.subplots(nr, nc, figsize=(5*nc, 5.2*nr), squeeze=False)
    for a in ax.ravel(): a.axis('off')
    for k, (py, px_) in enumerate(places):
        cy, cx = py-oy, px_-ox; h = 60; y0, y1, x0, x1 = max(cy-h, 0), min(cy+h, J.shape[0]), max(cx-h, 0), min(cx+h, J.shape[1])
        a = ax.ravel()[k]; c = S[y0:y1, x0:x1]; a.imshow(c, cmap='gray', vmin=np.percentile(c, 1), vmax=c.max(), interpolation='nearest')
        o = own[y0:y1, x0:x1]; col = ['r', 'orange', 'magenta', 'lime', 'deepskyblue', 'yellow']
        from scipy import ndimage as ndi
        mains = {}
        for b in np.unique(o[o > 0]):
            r = T[b-1]; mn = int(r[B['main']]); ci = mains.setdefault(mn, len(mains))
            a.contour(o == b, [0.5], colors=col[ci % 6], linewidths=0.8)
        for mn, ci in mains.items():
            r = T[mn-1]; nbm = int((T[:, B['main']] == mn).sum())
            if r[B['Ae']] > r[B['A']]:
                lab, _ = ndi.label(J >= r[B['tbase']], structure=np.ones((3, 3))); e = lab == lab[int(r[B['sy']]), int(r[B['sx']])]
                a.contour(e[y0:y1, x0:x1], [0.5], colors=col[ci % 6], linewidths=0.9, linestyles='dotted')
            a.text(r[B['cx']]-x0, r[B['ey0']]-y0-2, '%.2f/%.2f G%.0f n%d\nrho %.2f phi %.2f' % (r[B['Af']]*px*px, r[B['Aef']]*px*px, r[B['G']], nbm, r[B['rim']], r[B['hole']]), color=col[ci % 6], fontsize=7, ha='center')
        if tg[y0:y1, x0:x1].any(): a.contour(tg[y0:y1, x0:x1], [0.5], colors='c', linewidths=0.5)
        g = gr[s]; m = (np.abs(g[:, C['sy']]-py) < h) & (np.abs(g[:, C['sx']]-px_) < h) & (hold == 0) & (g[:, C['oct']] <= 1)
        a.plot(g[m, C['sx']]-ox-x0, g[m, C['sy']]-oy-y0, 'g+', ms=4, mew=0.5)
        a.set_title('(%d,%d) 120 px = %.1f mm' % (py, px_, 120*px), fontsize=9)
fig.suptitle(f'{w} {im}: {len(T)} bodies, N={fit[0]} b={fit[1]:.2f} gmin={fit[2]:.1f}; crops >= 80 px = {80*px:.1f} mm', fontsize=10)
fig.tight_layout(); fig.savefig(f'work/r2/fig/k1_sheet_{w}_{im}' + ('_p' if places else '') + '.png', dpi=100); print('bodies', len(T), fit)
