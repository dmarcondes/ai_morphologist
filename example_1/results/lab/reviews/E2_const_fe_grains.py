# E2_const_fe_grains.py w im : recompute the grain table of one image with a /tmp copy of operators/final (detect.grains, as r2_grains.py
# does) and compare with the lab cache work/r2/gr_x1/<w>.pkl. Writes nothing in the lab; prints the comparison.
import sys, json, pickle, time, numpy as np
LAB = '/lab'
sys.path.insert(0, '/tmp/reviewE2/const_fe/lab/operators/final')
import detect
w, im = sys.argv[1:3]
a = np.load(f'{LAB}/data/{w}/{im}.npy'); px = json.load(open(f'{LAB}/data/{w}/{im}.json'))['pixel_size_mm']
t0 = time.time(); o, geo = detect.grains(a, px=px); dt = time.time()-t0
oc, gc = pickle.load(open(f'{LAB}/work/r2/gr_x1/{w}.pkl', 'rb'))[im]
def cmp(x, y):
    x = np.asarray(x); y = np.asarray(y)
    if x.shape != y.shape: return 'shape %s vs %s' % (x.shape, y.shape)
    if x.dtype.kind in 'fc': return 'equal' if np.array_equal(x, y, equal_nan=True) else 'max|d| %.3g' % np.nanmax(np.abs(x-y))
    return 'equal' if np.array_equal(x, y) else 'differ (%d entries)' % (x != y).sum()
print(w, im, '%.0f s' % dt, '| grains', o.shape, 'cache', oc.shape, '| table:', cmp(o, oc), '| detect.CROSS =', detect.CROSS)
ks = sorted(set(geo) | set(gc))
for k in ks:
    if k not in geo or k not in gc: print('   geo key %s only in %s' % (k, 'new' if k in geo else 'cache')); continue
    v, u = geo[k], gc[k]
    r = cmp(v, u) if isinstance(v, np.ndarray) or isinstance(u, np.ndarray) else ('equal' if v == u else 'differ: %r vs %r' % (v, u))
    print('   geo[%s]: %s' % (k, r))
