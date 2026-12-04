import sys, numpy as np
sys.path.insert(0, sys.argv[1] + '/scripts/lib'); from common import *; import transforms as T
names = ['wb_a', 'wb_b', 'wb_c', 'expo_up', 'expo_down', 'gamma']
n = 0; c255 = dict.fromkeys(names, 0); c0 = dict.fromkeys(names, 0); b255 = 0; chan = {k: np.zeros(3, int) for k in names}
for f in FRAMES:
    rgb = np.load(os.path.join(DATA, f, 'rgb.npy')); n += rgb[..., 0].size; b255 += (rgb == 255).any(-1).sum()
    for k in names:
        o = getattr(T, k)(rgb, None)[0]
        # clipped at 255 by the transform: unclipped value > 255 in at least one channel
        x = rgb.astype(np.float64)
        raw = 255 * (x / 255) ** 0.7 if k == 'gamma' else x * np.array(dict(wb_a=(1.08,1.02,.84), wb_b=(.92,1,1.16), wb_c=(1.16,1,.92), expo_up=(1.3,)*3, expo_down=(.6,)*3)[k])
        cl = np.round(raw) > 255; c255[k] += cl.any(-1).sum(); chan[k] += cl.reshape(-1, 3).sum(0)
print('pixels %d, already at 255 in some channel before transform: %d (%.4f%%)' % (n, b255, 100 * b255 / n))
for k in names: print('%-9s clipped (any channel) %d = %.4f%%  per channel R,G,B %s' % (k, c255[k], 100 * c255[k] / n, chan[k].tolist()))
