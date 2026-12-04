"""verify counts: final L, sensors L_sensor"""
import sys; sys.path.insert(0, '/lab/reviews')
from P2_pattern_lib import *
F, Lb = load_lab()
for key in ('L', 'L_sensor'):
    tot = np.zeros(3, int); sp = {}
    for fid in sorted(F):
        b, c = load_target(fid); f = F[fid]
        ap, at, fa, s = errors(b, c, f['y'], f['x'], f[key], Lb[fid]); tot += (ap, at, fa)
        for k, v in s.items(): sp[k] = sp.get(k, 0) + v
    print(key, tot, sp)
