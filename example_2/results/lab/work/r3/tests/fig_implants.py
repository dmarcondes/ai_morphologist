"""Figure work/r3/tests/fig_implants.png: one frame's thermal implants (AT size, random placement) at c = 0, 4, 8, 16
(top row, therm_arclen grey; dashed circles of radius 2r mark the places, drawn away from the disc), and the
camera rendering cam_40_0 / cam_20_50 / cam_0_100 next to the original palette display (bottom row).
usage: python3 work/r3/tests/fig_implants.py [FID]     (default f0100)"""
import os, sys, importlib.util
import numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('r3_instruments', os.path.join(HERE, 'instruments.py'))
I = importlib.util.module_from_spec(spec); sys.modules['r3_instruments'] = I; spec.loader.exec_module(I)
fid = sys.argv[1] if len(sys.argv) > 1 else 'f0100'
fig, ax = plt.subplots(2, 4, figsize=(20, 9))
for k, s in enumerate(['imp_th_0', 'imp_th_at_+4', 'imp_th_at_+8', 'imp_th_at_+16']):
    rgb, lw, b, c, info = I.make(s, fid)
    ax[0, k].imshow(lw[..., 0], cmap='gray', vmin=0, vmax=255)
    for y, x, r in info['implants']:
        ax[0, k].add_patch(plt.Circle((x, y), 2 * r, fill=False, ls='--', color='c', lw=0.8))
    for bb in b:
        ax[0, k].add_patch(plt.Rectangle((bb[1] - 0.5, bb[0] - 0.5), bb[3] - bb[1] + 1, bb[2] - bb[0] + 1, fill=False, color='y', lw=0.5))
    ax[0, k].set_title('%s %s: c = %s, r = %.1f px, s = %.1f grey, amplitude %.0f' % (
        fid, s, info['c'], info['R_at'], info.get('s', np.nan), info.get('amp', 0)) if 'amp' in info else
        '%s therm_arclen grey (c = 0); cyan = implant places, yellow = boxes' % fid, fontsize=9)
_, lw0, _, _, _ = I.T.load(fid)
ax[1, 0].imshow(lw0); ax[1, 0].set_title('%s original thermal display (palette)' % fid, fontsize=9)
for k, s in enumerate(['cam_40_0', 'cam_20_50', 'cam_0_100']):
    _, lw, _, _, info = I.make(s, fid)
    ax[1, k + 1].imshow(lw[..., 0], cmap='gray', vmin=0, vmax=255)
    if info['area']:
        m = I.soil_mask(fid, info['area']); ax[1, k + 1].contour(m, [0.5], colors='m', linewidths=0.6)
    ax[1, k + 1].set_title('%s: warm area %d%% (magenta outline), lin %.1f, delta t %.3f' % (s, info['area'], info['lin'], info['delta']), fontsize=9)
for a in ax.ravel(): a.set_xticks([]); a.set_yticks([])
fig.tight_layout(); fig.savefig(os.path.join(HERE, 'fig_implants.png'), dpi=70); plt.close(fig)
print('wrote', os.path.join(HERE, 'fig_implants.png'))
