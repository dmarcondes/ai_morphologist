# ctx.py w im y x [half=100] [ctx=600] out : crop at full resolution (left), context x4 (right) with the breast mask edge
# and the answers of the delivered run (score >= ln 12: red; others not shown), paint in cyan.
import sys, json, pickle, numpy as np
sys.path.insert(0, 'operators/final')
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
def fig(cases, out, h=100, H=600, run='work/final_out'):
    f, ax = plt.subplots(len(cases), 2, figsize=(16, 8*len(cases)), squeeze=False)
    for q, (w, im, y, x) in enumerate(cases):
        a = np.load(f'data/{w}/{im}.npy', mmap_mode='r'); t = np.load(f'data/{w}/{im}_target.npz')
        r = pickle.load(open(f'{run}/{w}.pkl', 'rb')); mc = np.asarray(r[im]['mc']).reshape(-1, 3); mc = mc[mc[:, 2] >= r[im]['mc_threshold']]
        for k, hh, st in ((0, h, 1), (1, H, 4)):
            y0, x0 = max(0, y-hh), max(0, x-hh); c = np.asarray(a[y0:y+hh:st, x0:x+hh:st]).astype(float)
            ax[q, k].imshow(c, cmap='gray', vmin=np.percentile(c, 1), vmax=np.percentile(c, 99.95), interpolation='nearest')
            pm = t['mc_mask'][y0:y+hh:st, x0:x+hh:st]
            if pm.any() and k == 0: ax[q, k].contour(pm, [0.5], colors='c', linewidths=0.5)
            s = (mc[:, 0] >= y0) & (mc[:, 0] < y+hh) & (mc[:, 1] >= x0) & (mc[:, 1] < x+hh)
            ax[q, k].scatter((mc[s, 1]-x0)/st, (mc[s, 0]-y0)/st, s=60, facecolors='none', edgecolors='r', linewidths=0.6)
            ax[q, k].set_title(f'{w} {im} ({y},{x}) y0={y0} x0={x0} step {st}'); ax[q, k].axis('off')
    plt.tight_layout(); plt.savefig(out, dpi=55); plt.close()
if __name__ == '__main__':
    v = sys.argv[1:]; cases = []
    while len(v) > 1: cases.append((v[0], v[1], int(v[2]), int(v[3]))); v = v[4:]
    fig(cases, v[0])
