"""Check view: 56 mm recent/prior crops (prior in the registered, rotated frame), ROI / match at centre (red +),
coarse prediction (yellow x). python reviews/P1_h1_wide.py id [id ...] -> /tmp/rp/h1/check/<id>_wide.png"""
import os, sys, json
import numpy as np
from scipy import ndimage as ndi
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from P1_h1_common import *   # noqa

H = 400
regs = {d['id']: d for d in json.load(open(f'{OUT}/reg_cache.json'))}
os.makedirs(f'{OUT}/check', exist_ok=True)
for i in sys.argv[1:]:
    d = regs[i]; w, v = d['woman'], d['view']
    R = np.load(f'{D}/{w}/{v}_recent.npy').astype(np.float32); pr = Prior(w, v, d['px'], d['flip'])
    e = np.arange(-H, H, dtype=np.float32); EY, EX = np.meshgrid(e, e, indexing='ij'); M = rot(d['angle']); mw = np.array(d['match_w'])
    rc = ndi.map_coordinates(R, [int(d['cy'])+EY, int(d['cx'])+EX], order=1, cval=np.nan)
    pc = pr.sample(pr.native, mw[0]+M[0, 0]*EY+M[0, 1]*EX, mw[1]+M[1, 0]*EY+M[1, 1]*EX)
    cw = (np.array(d['coarse_w'])-mw) @ M+H
    fig, ax = plt.subplots(1, 2, figsize=(16, 8.3))
    for a, c in zip(ax, (rc, pc)):
        cm = plt.get_cmap('gray').copy(); cm.set_bad('black'); lo, hi = np.nanpercentile(c, [1, 99.9])
        a.imshow(c, cmap=cm, vmin=lo, vmax=hi); a.plot(H, H, 'r+', ms=25, mew=1); a.set_axis_off()
    ax[1].plot(cw[1], cw[0], 'yx', ms=15)
    fig.suptitle(f"{i} 56 mm  left recent, right prior (rotated {d['angle']})  red=centre/match, yellow=coarse  consistent={d['consistent']}")
    plt.tight_layout(); plt.savefig(f'{OUT}/check/{i}_wide.png', dpi=60); plt.close()
