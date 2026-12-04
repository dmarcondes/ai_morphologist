"""Reviewer M r3: (1) how many dev frames take the grey branch of thermal_scalar; (2) the slope of the palette scalar
tau = R + G + B clip((G - 160)/60, 0, 1) along the lab's fitted palette curves (work/r2/tests/palette_curves.npz),
per tenth of the fitted curve.  -> /tmp/revM3/palette_slope.txt"""
import numpy as np
ROOT = '/lab'; out = []; g = 0
for i in range(1, 218):
    lw = np.load(ROOT + '/data/f%04d/lwir.npy' % i).astype(np.float32); R, G, B = lw[..., 0], lw[..., 1], lw[..., 2]
    g += int(np.mean(np.abs(R - B)) < 4 and np.mean(np.abs(R - G)) < 4)
out.append('dev frames that take the grey branch: %d of 217' % g)
Z = np.load(ROOT + '/work/r2/tests/palette_curves.npz')
for k in ('morning_fit', 'noon_fit', 'afternoon_fit'):
    p = Z[k].astype(float); tau = p[:, 0] + p[:, 1] + p[:, 2] * np.clip((p[:, 1] - 160) / 60, 0, 1); q = np.linspace(0, len(p) - 1, 11).astype(int); s = np.diff(tau[q])
    out.append('%s: tau at tenths %s ; rise per tenth %s ; decreasing steps %d ; last tenth / first tenth %.0f' % (k, np.round(tau[q]).astype(int).tolist(), np.round(s).astype(int).tolist(), int((np.diff(tau) < 0).sum()), s[-1] / s[0]))
open('/tmp/revM3/palette_slope.txt', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
