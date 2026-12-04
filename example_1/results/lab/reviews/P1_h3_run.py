"""P1_h3: measure every operator particle on every image that has >=1 paint stroke of equivalent diameter >= 0.3 mm.
usage: python P1_h3_run.py SHARD NSHARD   -> /tmp/rp/h3/parts_SHARD.csv
painted = a pixel of a paint stroke (connected component of mc_mask) with equivalent diameter >= 0.3 mm lies within
3 px (Euclidean) of the particle position (rounded y, x as given by the operator)."""
import sys, os, json, csv, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy import ndimage as ndi
from P1_h3_common import measure, DS, disc_offsets

LAB = '/lab'
D = f'{LAB}/data'; O = f'{LAB}/organiser_runs/round_1/outputs'; OUT = '/tmp/rp/h3'
IMS = ['CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior']


def big_strokes(mask, px):
    lab, n = ndi.label(mask)
    if n == 0:
        return None
    a = np.bincount(lab.ravel())[1:]
    keep = np.sqrt(4 * a / np.pi) * px >= 0.3
    if not keep.any():
        return None
    return np.concatenate([[False], keep])[lab]


def main():
    shard, nsh = int(sys.argv[1]), int(sys.argv[2])
    jobs = [(w, im) for w in sorted(os.listdir(D)) for im in IMS]
    jobs = jobs[shard::nsh]
    fn = f'{OUT}/parts_{shard}.csv'
    cols = ['woman', 'image', 'px_mm', 'y', 'x', 'score', 'w', 'h', 'hn', 'e', 'e_over_w', 'area', 'elongation',
            'major', 'minor', 'leaves96', 'n', 'g', 'peak_dy', 'peak_dx'] + [f'H{d}' for d in DS] + ['painted']
    f = open(fn, 'w', newline=''); wr = csv.writer(f); wr.writerow(cols)
    K = disc_offsets(3)
    for w, im in jobs:
        t0 = time.time()
        px = float(json.load(open(f'{D}/{w}/{im}.json'))['pixel_size_mm'])
        big = big_strokes(np.load(f'{D}/{w}/{im}_target.npz')['mc_mask'], px)
        if big is None:
            print(w, im, 'no qualifying paint: skipped', flush=True); continue
        img = np.load(f'{D}/{w}/{im}.npy')
        P = np.load(f'{O}/{w}/{im}.npz')['mc']
        Hh, Ww = img.shape
        for y, x, s in P:
            yi, xi = int(round(y)), int(round(x))
            sub = np.zeros((7, 7), bool)
            y0, x0 = yi - 3, xi - 3
            a0, a1, b0, b1 = max(y0, 0), min(y0 + 7, Hh), max(x0, 0), min(x0 + 7, Ww)
            sub[a0 - y0:a1 - y0, b0 - x0:b1 - x0] = big[a0:a1, b0:b1]
            painted = int((sub & K).any())
            o = measure(img, y, x)
            wr.writerow([w, im, px, yi, xi, f'{s:.4f}', o['w'], f"{o['h']:.2f}", f"{o['hn']:.3f}", f"{o['e']:.4f}",
                         f"{o['e'] / o['w']:.4f}", o['area'], f"{o['elong']:.3f}", f"{o['major']:.2f}",
                         f"{o['minor']:.2f}", int(o['leaves']), f"{o['n']:.2f}", f"{o['g']:.3f}", o['peak_dy'],
                         o['peak_dx']] + [f"{o[f'H{d}']:.2f}" for d in DS] + [painted])
        f.flush()
        print(w, im, len(P), f'{time.time() - t0:.0f}s', flush=True)
    f.close()


if __name__ == '__main__':
    main()
