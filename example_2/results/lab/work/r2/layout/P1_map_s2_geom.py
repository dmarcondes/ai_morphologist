# Derived from reviews/P1_map_s2_geom.py by referee P (copied unchanged except: output dir /lab/work/r2/layout/out -> work/r2/layout/out).
"""Stage 2: geometry of the session maps (plot + lanes, pitch, nearest-neighbour distances) and overlay figure.
Outputs /lab/work/r2/layout/out/map.png, overlay_examples.png, geometry.txt"""
import numpy as np, pickle, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from P1_map_lib import load_frames, apply, inv, match, SESS, L
OUT = '/lab/work/r2/layout/out'
F = load_frames()
M = pickle.load(open(f'{OUT}/maps.pkl', 'rb'))
ST = pickle.load(open(f'{OUT}/stats.pkl', 'rb'))
SR = ST['site_rows']
AT_M = 0.30
lines = []
col = {'at_plastic': 'tab:cyan', 'at_metal': 'tab:blue', 'ap_plastic': 'tab:orange', 'ap_metal': 'tab:red'}

fig, ax = plt.subplots(3, 1, figsize=(15, 16))
for a, s in zip(ax, SESS):
    q = [x for x in SR if x['sess'] == s]
    for x in q:
        a.scatter(x['x'], x['y'], s=250 * x['rel_size_mean'] ** 2, c=col[x['majority']], alpha=0.35 if x['n_frames'] < 3 else 0.8,
                  edgecolors='k' if x['class_consistency'] == 1 else 'm', linewidths=1 if x['class_consistency'] == 1 else 2.5)
        a.text(x['x'] + 0.3, x['y'] - 0.3, f"{x['site']} {x['majority'].replace('_plastic','P').replace('_metal','M')} "
               f"{x['rel_size_mean']:.2f} n{x['n_frames']}", fontsize=7)
    a.set_aspect('equal'); a.invert_yaxis(); a.grid(alpha=.3)
    a.set_title(f'{s} map ({len(q)} sites). units = median AT box size (~0.3 m). label: index class rel.size n_frames; '
                f'magenta edge = inconsistent class; faint = seen in <3 frames', fontsize=9)
for c, v in col.items():
    ax[0].scatter([], [], c=v, label=c)
ax[0].legend(loc='upper right', fontsize=8)
plt.tight_layout(); plt.savefig(f'{OUT}/map.png', dpi=90); plt.close()

# ---- regularity
for s in SESS:
    q = [x for x in SR if x['sess'] == s and x['n_frames'] >= 2]
    z = np.array([x['x'] + 1j * x['y'] for x in q])
    D = np.abs(z[:, None] - z[None]); np.fill_diagonal(D, np.inf)
    nn = D.min(1)
    ext = (z.real.max() - z.real.min(), z.imag.max() - z.imag.min())
    lines.append(f'\n[{s}] sites seen in >=2 frames: {len(z)}; extent along principal axis {ext[0]:.1f} AT ({ext[0]*AT_M:.1f} m), across {ext[1]:.1f} AT ({ext[1]*AT_M:.1f} m)')
    lines.append(f'  NN distance (AT units): min {nn.min():.2f} p25 {np.percentile(nn,25):.2f} median {np.median(nn):.2f} p75 {np.percentile(nn,75):.2f} max {nn.max():.2f} '
                 f'-> metres median {np.median(nn)*AT_M:.2f} (min {nn.min()*AT_M:.2f}, max {nn.max()*AT_M:.2f})')
    isat = np.array([x['majority'].startswith('at') for x in q])
    if isat.sum() > 1:
        Da = D[np.ix_(isat, isat)]; nna = Da.min(1)
        lines.append(f'  AT-to-AT NN: median {np.median(nna):.2f} AT ({np.median(nna)*AT_M:.2f} m), range {nna.min():.2f}-{nna.max():.2f}')
    # lanes: 1D k-means of the across-axis coordinate, k=1..4; report within-lane sd
    y = np.sort(z.imag)
    best = None
    for kk in range(1, 5):
        c = np.quantile(y, (np.arange(kk) + 0.5) / kk)
        for _ in range(50):
            lab = np.argmin(np.abs(y[:, None] - c[None]), 1)
            c = np.array([y[lab == j].mean() if (lab == j).any() else c[j] for j in range(kk)])
        sd = np.sqrt(np.mean((y - c[lab]) ** 2))
        lines.append(f'  k={kk} lanes: centres {np.round(c,2).tolist()} sizes {np.bincount(lab, minlength=kk).tolist()} pooled within-lane sd {sd:.2f} AT')
        if kk == 3:
            best = (c, lab)
    c, lab = best
    lanes = [y[lab == j] for j in range(3)]
    lines.append(f'  across-axis coordinate sorted: {np.round(y,1).tolist()}')
    lines.append(f'  using k=3 lanes: {len(lanes)} with centres {[round(float(np.mean(l)),1) for l in lanes]} and sizes {[len(l) for l in lanes]}')
    # pitch along strip within each lane
    for li, l in enumerate(lanes):
        sel = (z.imag >= l.min() - 1e-9) & (z.imag <= l.max() + 1e-9)
        xs = np.sort(z.real[sel])
        if len(xs) > 1:
            d = np.diff(xs)
            lines.append(f'    lane {li}: n={sel.sum()} along-axis spacings (AT) {np.round(d,1).tolist()} median {np.median(d):.2f} ({np.median(d)*AT_M:.2f} m)')
    # global along-axis spacing of all sites
    xs = np.sort(z.real); d = np.diff(xs)
    lines.append(f'  along-axis spacing of all sites (sorted x): median {np.median(d):.2f} AT, cv {d.std()/d.mean():.2f}')

open(f'{OUT}/geometry.txt', 'w').write('\n'.join(lines))
print('\n'.join(lines))


# ---- overlay examples
def overlay(ax_, k):
    f = F[k]; s = f['sess']; m = M[s]
    rgb = np.load(f'{L}/data/{k}/rgb.npy'); ax_.imshow(rgb)
    for b in f['boxes']:
        ax_.add_patch(plt.Rectangle((b[1] - .5, b[0] - .5), b[3] - b[1] + 1, b[2] - b[0] + 1, fill=False, ec='cyan', lw=1))
    if k in m['G']:
        P = apply(inv(m['G'][k]), m['sites'])
        r = 0.5 * f['medAT']
        for si, p in enumerate(P):
            if not (-r <= p.real <= 640 + r and -r <= p.imag <= 512 + r):
                continue
            ax_.add_patch(plt.Circle((p.real, p.imag), r, fill=False, ec='yellow', lw=1.2))
            ax_.text(p.real + r, p.imag - r, str(si), color='yellow', fontsize=9, clip_on=True)
        ttl = f"scale {1/abs(m['G'][k][0]):.1f}px/AT"
    else:
        ttl = 'NOT REGISTERED: ' + m['how'][k]
    pts = f['mines'][f['mines'][:, 2] >= f['thr']]
    ax_.plot(pts[:, 1], pts[:, 0], '+', color='lime', ms=10, mew=1.8)
    ax_.set_xlim(-30, 670); ax_.set_ylim(542, -30); ax_.axis('off')
    ax_.set_title(f"{k} {s} medAT={f['medAT']:.1f}px {ttl}", fontsize=9)


if __name__ == '__main__':
    ex = ['f0016', 'f0051', 'f0089', 'f0138', 'f0185', 'f0206']
    fig, ax = plt.subplots(3, 2, figsize=(16, 19))
    for a, k in zip(ax.flat, ex):
        overlay(a, k)
    plt.tight_layout(); plt.savefig(f'{OUT}/overlay_examples.png', dpi=75); plt.close()
