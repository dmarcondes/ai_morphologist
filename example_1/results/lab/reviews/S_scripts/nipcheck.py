"""Nipple (lab's temporal.nipple) of recent and prior of each view: flag implausible ones."""
import sys, os, json
sys.dont_write_bytecode = True
import numpy as np
sys.path.append('/lab/reviews/S_scripts')
from figs import geometry, LAB
from multiprocessing import Pool
def f(k):
    w, v = k; out = []
    for r in ('recent', 'prior'):
        a = np.load(f'{LAB}/data/{w}/{v}_{r}.npy'); px = json.load(open(f'{LAB}/data/{w}/{v}_{r}.json'))['pixel_size_mm']
        g = geometry(a, px); out.append((g['nip_pix'][0]*px, g['nip_pix'][1]*px, a.shape[0]*px))
    return w, v, out
if __name__ == '__main__':
  ks = [(w, v) for w in sorted(os.listdir(f'{LAB}/data')) if w.startswith('w') for v in ('CC', 'MLO')]
  with Pool(6) as p:
    for w, v, ((yr, xr, Hr), (yp, xp, Hp)) in p.map(f, ks):
        flag = '  <-- ' if abs(yr-yp) > 25 or min(yr, Hr-yr, yp, Hp-yp) < 10 else ''
        print(f'{w} {v} recent nip y={yr:6.1f} x={xr:6.1f} mm | prior y={yp:6.1f} x={xp:6.1f} mm{flag}')
