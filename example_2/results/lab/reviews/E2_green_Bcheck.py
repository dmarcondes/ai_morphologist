"""E2 green: is the float affine map (B) / float orig (E) the same run as orig? Per variant: frames with bitwise-equal
output, frames whose answer set (score >= 0, positions) differs, max |score difference| over matched objects
(objects paired by position after sorting). python3 -I reviews/E2_green_Bcheck.py"""
import os
import numpy as np
O = '/tmp/revE2/green/out'
for v in ['E', 'B']:
    fs = sorted(f for f in os.listdir(os.path.join(O, v))); bw = ad = shp = 0; md = 0.0
    for f in fs:
        o = np.load(os.path.join(O, 'orig', f)); a = np.load(os.path.join(O, v, f))
        bw += o.shape == a.shape and np.array_equal(o, a)
        ka = lambda z: z[np.lexsort((z[:, 1], z[:, 0]))]
        ao, aa = ka(o[o[:, 2] >= 0]), ka(a[a[:, 2] >= 0])
        ad += not (ao.shape == aa.shape and np.array_equal(ao[:, :2], aa[:, :2]))
        if ao.shape == aa.shape: md = max(md, float(np.abs(ao[:, 2] - aa[:, 2]).max()) if len(ao) else 0.0)
        shp += o.shape != a.shape
    print('%s: frames %d, bitwise equal %d, object count differs %d, answer set differs %d, max |answer score diff| %.2g' % (v, len(fs), bw, shp, ad, md))
