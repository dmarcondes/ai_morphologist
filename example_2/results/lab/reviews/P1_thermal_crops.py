"""Task 6: /tmp/revP/thermal/cold_discs.png -- rgb | lwir | s | lab tau crops (64x64) around listed metal targets,
with the box (cyan) and the strongest own-scale s blob (circle; blue=cold, red=hot) and its z from targets.pkl."""
import numpy as np, pickle, sys, os
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from P1_thermal_palette import s_frame, tau
L = '/lab'; O = '/tmp/revP/thermal'
SEL = [(134, 'at_metal'), (136, 'at_metal'), (137, 'at_metal'), (138, 'at_metal'), (150, 'at_metal'),
       (107, 'ap_metal'), (109, 'ap_metal'), (122, 'ap_metal'), (140, 'ap_metal'), (141, 'ap_metal')]
R = {(r['frame'], r['k']): r for r in pickle.load(open(f'{O}/targets.pkl', 'rb'))}
items = []
for i, c in SEL:
    t = np.load(f'{L}/data/f{i:04d}/frame_target.npz', allow_pickle=True)
    for k, cl in enumerate(t['classes']):
        if str(cl) == c: items.append((i, k, t['boxes'][k], c))
fig, ax = plt.subplots(len(items), 4, figsize=(9, 2.3 * len(items)))
for row, (i, k, b, c) in enumerate(items):
    rgb = np.load(f'{L}/data/f{i:04d}/rgb.npy'); lw = np.load(f'{L}/data/f{i:04d}/lwir.npy')
    s = s_frame(lw, i); T = tau(lw)
    cy, cx = int((b[0] + b[2]) / 2), int((b[1] + b[3]) / 2); H, W = s.shape
    y0 = min(max(cy - 32, 0), H - 64); x0 = min(max(cx - 32, 0), W - 64); sl = (slice(y0, y0 + 64), slice(x0, x0 + 64))
    r = R.get((i, k)); so = r['s_own'] if r else None
    for j, (im, nm) in enumerate([(rgb, 'rgb'), (lw, 'lwir'), (s, 's'), (T, 'lab tau')]):
        a = ax[row, j]; crop = im[sl]
        if crop.ndim == 2:
            lo, hi = np.percentile(crop, [1, 99]); a.imshow(crop, cmap='gray', vmin=lo, vmax=hi)
        else: a.imshow(crop)
        a.add_patch(plt.Rectangle((b[1] - x0 - .5, b[0] - y0 - .5), b[3] - b[1] + 1, b[2] - b[0] + 1, fill=False, ec='cyan', lw=1))
        if so is not None and so['sign'] != 0 and j >= 1:
            a.add_patch(plt.Circle((cx + so['dx'] - x0 if False else (b[1] + b[3]) / 2 + so['dx'] - x0, (b[0] + b[2]) / 2 + so['dy'] - y0),
                                   so['r'], fill=False, ec='blue' if so['sign'] < 0 else 'red', lw=1, ls='--'))
        a.set_xticks([]); a.set_yticks([])
        if j == 0:
            lab = f"f{i:04d} {c} {'found' if r and r['found'] else 'MISSED'}"
            a.set_ylabel(lab, fontsize=7)
        if j == 2 and so is not None:
            a.set_title(f"s blob z={so['z']:+.1f} r/half={so['rratio']:.1f} rk={so['rank_scale']}", fontsize=6)
        if j == 3 and r is not None:
            a.set_title(f"lab geom tau z={r['tau_lab']['z']:+.1f} rk={r['tau_lab']['rank_scale']}", fontsize=6)
        if row == 0 and j < 2: a.set_title(nm, fontsize=8)
plt.tight_layout(pad=0.3); fig.savefig(f'{O}/cold_discs.png', dpi=110)
print(len(items), 'rows')
