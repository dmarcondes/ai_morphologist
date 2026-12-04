# E_const_grains.py (evidence referee): is the cached grain table work/gr7/<w>_<im>.npz (key 'o') the output of the final detector?
# Recompute detect.grains on the raw image with an identical copy of operators/final and compare. Reads only; prints.
import sys, json, numpy as np
LAB = '/lab'
sys.path.insert(0, '/tmp/reviewE/constants/run/operators/final')
from detect import grains
for w, im in [(a.split(':')[0], a.split(':')[1]) for a in sys.argv[1:]]:
    a = np.load(f'{LAB}/data/{w}/{im}.npy'); px = json.load(open(f'{LAB}/data/{w}/{im}.json'))['pixel_size_mm']
    o, geo = grains(a, px=px); z = np.load(f'{LAB}/work/gr7/{w}_{im}.npz')
    same_shape = o.shape == z['o'].shape
    print(f'{w} {im}: recomputed {o.shape} cached {z["o"].shape} | identical: {same_shape and np.allclose(o, z["o"], equal_nan=True)}'
          f' | max abs diff {np.nanmax(np.abs(o-z["o"])) if same_shape else "n/a"} | off {geo["off"]} vs {tuple(z["off"])} | d equal {np.array_equal(geo["d"], z["d"])}')
