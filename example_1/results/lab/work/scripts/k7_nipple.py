# k7_nipple.py : K7. The nipple estimate of round 1 (temporal.nipple: deepest breast points) and the estimate by the
# most prominent bulge of the depth profile, on the 152 images -> work/r2/k7_nipple.txt, sheets work/r2/fig/k7_nipple_*.png
# (red x: round 1; green +: prominence). Masks: grain caches work/r2/gr_k14 (geo['d'] > 0, pitch 16 px).
import sys, json, pickle, numpy as np
sys.path.insert(0, 'operators/r2')
import temporal
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
out = open('work/r2/k7_nipple.txt', 'w')
def P(*a):
    print(*a); print(*a, file=out); out.flush()
IM = ['CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior']
tag = sys.argv[1] if len(sys.argv) > 1 else 'k14'
for s in range(0, 38, 10):
    fig, ax = plt.subplots(4, 10, figsize=(30, 16))
    for j, i in enumerate(range(s+1, min(s+11, 39))):
        w = 'w%02d' % i; G = pickle.load(open(f'work/r2/gr_{tag}/{w}.pkl', 'rb'))
        for k, im in enumerate(IM):
            o, geo = G[im]; M = geo['d'] > 0; q = geo['q']
            n0, side = temporal.nipple_deepest(M, q); n1, side1, prom, info = temporal.nipple(M, q, full=True)
            a = np.load(f'data/{w}/{im}.npy', mmap_mode='r'); off = geo['off']; px = q/16
            c = np.asarray(a[::16, ::16]).astype(float)
            ax[k, j].imshow(c, cmap='gray', vmin=0, vmax=np.percentile(c, 99.5))
            for n, st in ((n0, 'rx'), (n1, 'g+')):
                ax[k, j].plot([(n[1]/px+off[1])/16], [(n[0]/px+off[0])/16], st, ms=14, mew=1.5)
            ax[k, j].set_title(f'{w} {im} p={prom:.0f}', fontsize=9); ax[k, j].axis('off')
            P(f'{w} {im:10s} side {side:2d} deepest ({n0[0]:6.1f},{n0[1]:6.1f}) prominent ({n1[0]:6.1f},{n1[1]:6.1f}) prominence {prom:5.1f} mm  moved {np.hypot(*(n0-n1)):5.1f} mm  {info}')
    plt.tight_layout(); plt.savefig(f'work/r2/fig/k7_nipple_{s//10}.png', dpi=45); plt.close()
