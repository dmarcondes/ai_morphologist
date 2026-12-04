import os, sys
os.environ['OMP_NUM_THREADS'] = '1'
import numpy as np
sys.path.insert(0, sys.argv[1] + '/scripts/lib'); from common import *
M = load_model(sys.argv[2]); g = np.array([1.08, 1.02, 0.84])
over = tot = 0; d1 = []; d2 = []; rel = []
for f in FRAMES[::22]:
    u = load(f); x = u['rgb'].astype(np.float64); lw = u['lwir']
    V0 = M.statistics(x, lw)['V']; V1 = M.statistics(x * g, lw)['V']; xr = np.round(x * g); V2 = M.statistics(xr, lw)['V']
    o = (xr > 255).any(-1).sum(); over += o; tot += x[..., 0].size
    a, b = np.abs(V1 - V0).max(), np.abs(V2 - V0).max(); d1.append(a); d2.append(b)
    print('%s  float: max|dV| %.3g   rounded-not-clipped: max|dV| %.3g  (mean |dV| %.3g, V range %.3g..%.3g)  px>255: %d' % (f, a, b, np.abs(V2 - V0).mean(), V0.min(), V0.max(), o), flush=True)
print('ALL: float max %.3g ; rounded max %.3g ; pixels >255 after rounding %d of %d (%.3f%%)' % (max(d1), max(d2), over, tot, 100 * over / tot))
