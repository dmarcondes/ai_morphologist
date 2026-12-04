"""P2_thermal_example.py [fidA] [fidB] -> /tmp/p2/thermal/example.png
Row 1: Test A (visible covered | thermal untouched), boxes and Test-A answers. Row 2: Test B grey thermal with c=+4, R=R_AT implants (visible | grey thermal)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import P2_thermal_common as C, P2_thermal_run as RUN
import numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
fa = sys.argv[1] if len(sys.argv) > 1 else 'f0100'; fb = sys.argv[2] if len(sys.argv) > 2 else 'f0100'
fig, ax = plt.subplots(2, 2, figsize=(16, 13))
rgb, lw, boxes, cls, m = C.load(fa); n = int(fa[1:])
rgb2, _, _ = C.ts().cover(rgb, lw, boxes, list(range(len(boxes))), np.random.default_rng(200000 + n))
o = np.load(f'{C.OUT}/A/{fa}.npz'); A = o['mines'][o['mines'][:, 2] >= float(o['threshold'])]; tf, pu = C.match(boxes, A)
for k, im in enumerate((rgb2, lw)):
    a = ax[0, k]; a.imshow(im)
    for j, b in enumerate(boxes):
        a.add_patch(plt.Rectangle((b[1] - .5, b[0] - .5), b[3] - b[1] + 1, b[2] - b[0] + 1, fill=False, ec='lime' if tf[j] >= 0 else 'red', lw=1.2))
    for i, p in enumerate(A):
        a.plot(p[1], p[0], '+' if pu[i] >= 0 else 'x', color='cyan' if pu[i] >= 0 else 'magenta', ms=10, mew=2)
        a.text(p[1] + 4, p[0] - 4, f'{p[2]:.1f}', color='w', fontsize=8)
    a.set_axis_off()
ax[0, 0].set_title(f'Test A {fa}: visible, every box covered (box green = found, red = missed)')
ax[0, 1].set_title(f'Test A {fa}: thermal, untouched; + = answer on a box, x = answer on no box')
rgb, lw, boxes, cls, m, g, R_AT, s = RUN.frame_params(fb)
o = np.load(f'{C.OUT}/B/{fb}_rand_R1_+4.npz'); P = o['P']; R = float(o['R'])
G = RUN.implant(g, P, R, float(o['A'])); A = o['mines'][o['mines'][:, 2] >= float(o['threshold'])]
for k, im in enumerate((rgb, G)):
    a = ax[1, k]; a.imshow(im)
    for b in boxes: a.add_patch(plt.Rectangle((b[1] - .5, b[0] - .5), b[3] - b[1] + 1, b[2] - b[0] + 1, fill=False, ec='yellow', lw=1))
    for y, x in P: a.add_patch(plt.Circle((x, y), R + 2, fill=False, ec='orange', lw=1.5, ls='--'))
    for p in A: a.plot(p[1], p[0], 'x', color='magenta', ms=10, mew=2); a.text(p[1] + 4, p[0] - 4, f'{p[2]:.1f}', color='magenta', fontsize=8)
    a.set_axis_off()
ax[1, 0].set_title(f'Test B {fb}: visible (unchanged); yellow = boxes, orange = implant positions')
ax[1, 1].set_title(f'Test B {fb}: grey thermal + 6 discs c=+4 (A={float(o["A"]):.1f} grey levels), R=R_AT={R:.1f}; x = answers')
fig.tight_layout(); fig.savefig(f'{C.OUT}/example.png', dpi=70)
