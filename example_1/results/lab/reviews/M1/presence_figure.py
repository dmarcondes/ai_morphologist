# Reviewer M, round 1. presence_figure.py : check figure /tmp/reviewM/presence/check.png (6 groups, recent | prior at x* = c + t*).
# Raw images, local 1-99.5 percentile stretch, 16 mm wide panels. Recent: members (circles). Prior: predicted places x* + q_i,
# colour = member ratio min(1, D/W) (green >= 0.8, red <= 0.3, yellow between); dashed circle = rho = 1 mm.
import pickle
import numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
LAB = '/lab'; PD = '/tmp/reviewM/presence'
SEL = [('w18', 'MLO', (1597, 2055), None, 'false'), ('w38', 'CC', (1859, 2891), None, 'false'), ('w34', 'CC', (1768, 1646), None, 'false'),
       ('w31', 'MLO', (668, 2477), None, 'false'), ('w09', 'MLO', None, 0.68, 'TARGET'), ('w19', 'MLO', None, 7.65, 'TARGET')]
HALF = 8.0


def crop(a, cy, cx, px):
    h = int(round(HALF/px)); y0, x0 = int(round(cy))-h, int(round(cx))-h
    pad = np.pad(a.astype(np.float32), h+2, mode='constant', constant_values=np.nan)
    c = pad[y0+h+2:y0+3*h+3, x0+h+2:x0+3*h+3]
    lo, hi = np.nanpercentile(c, 1), np.nanpercentile(c, 99.5)
    return np.clip((c-lo)/max(hi-lo, 1e-6), 0, 1), y0, x0


fig, ax = plt.subplots(3, 4, figsize=(16, 12.5))
for n, (w, v, cen, sc, lab) in enumerate(SEL):
    r = pickle.load(open(f'{PD}/res_{w}_{v}.pkl', 'rb'))
    gs = r['groups']
    g = min(gs, key=lambda g: np.hypot(g['cy']-cen[0], g['cx']-cen[1])) if cen else min(gs, key=lambda g: abs(g['score']-sc))
    pxr, pxp = r['pxr'], r['pxp']; d = g[1.0]
    ar = np.load(f'{LAB}/data/{w}/{v}_recent.npy', mmap_mode='r'); ap = np.load(f'{LAB}/data/{w}/{v}_prior.npy', mmap_mode='r')
    A = ax[n//2, 2*(n % 2)]; B = ax[n//2, 2*(n % 2)+1]
    c, y0, x0 = crop(ar, g['cy'], g['cx'], pxr)
    A.imshow(c, cmap='gray', interpolation='nearest')
    for (yy, xx), W in zip(g['yx'], g['W']):
        A.add_patch(plt.Circle((xx-x0, yy-y0), 0.5/pxr, fill=False, color='cyan', lw=1))
    A.set_title(f"{w} {v} {lab} score {g['score']:.2f} k {g['k']}\nrecent, centre ({g['cy']:.0f}, {g['cx']:.0f})", fontsize=9)
    xs = g['c']+d['t']; py, pxx = xs/pxp-0.5
    c2, y0, x0 = crop(ap, py, pxx, pxp)
    B.imshow(c2, cmap='gray', interpolation='nearest')
    for q, ra in zip(g['q'], d['ratio']):
        p = (xs+q)/pxp-0.5; col = 'lime' if ra >= 0.8 else ('red' if ra <= 0.3 else 'yellow')
        B.add_patch(plt.Circle((p[1]-x0, p[0]-y0), 0.5/pxp, fill=False, color=col, lw=1))
        B.add_patch(plt.Circle((p[1]-x0, p[0]-y0), 1.0/pxp, fill=False, color=col, lw=0.5, ls='--'))
    B.set_title(f"prior at c + t*, |t*| {np.hypot(*d['t']):.1f} mm, ({py:.0f}, {pxx:.0f})\nF {d['F']:.2f} p {d['p']:.3f} F2 {g[2.0]['F']:.2f}", fontsize=9)
    for X in (A, B): X.set_xticks([]); X.set_yticks([])
fig.suptitle('presence check: recent members (cyan) | prior predicted places x*+q_i (green ratio>=0.8, yellow, red <=0.3; dashed = 1 mm); 16 mm panels, raw image, local 1-99.5 % stretch', fontsize=10)
plt.tight_layout(); plt.savefig(f'{PD}/check.png', dpi=110)
print('ok')
