# k14_list.py : K14, before any change. The answers (score >= mc_threshold) of the delivered run (work/final_out) within
# 1 mm of the array border or of the image field (detect.field): image, place, score, on paint (stroke within 4 px),
# which border. -> work/r2/k14_list.txt and sheets work/r2/fig/k14_border_*.png (left: 96 px crop; right: context x8).
import sys, json, pickle, numpy as np
sys.path.insert(0, 'operators/final')
from detect import field
from scipy import ndimage as ndi
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
out = open('work/r2/k14_list.txt', 'w')
def P(*a):
    print(*a); print(*a, file=out); out.flush()
IM = ['CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior']
rows = []
for i in range(1, 39):
    w = 'w%02d' % i; r = pickle.load(open(f'work/final_out/{w}.pkl', 'rb'))
    for im in IM:
        mc = np.asarray(r[im]['mc']).reshape(-1, 3); mc = mc[mc[:, 2] >= r[im]['mc_threshold']]
        if not len(mc): continue
        a = np.load(f'data/{w}/{im}.npy', mmap_mode='r'); px = json.load(open(f'data/{w}/{im}.json'))['pixel_size_mm']
        r0, r1, c0, c1 = field(np.asarray(a))
        d = np.c_[mc[:, 0]-r0, r1-1-mc[:, 0], mc[:, 1]-c0, c1-1-mc[:, 1]]*px
        k = np.nonzero(d.min(1) <= 1.0)[0]
        if not len(k): continue
        pm = ndi.binary_dilation(np.load(f'data/{w}/{im}_target.npz')['mc_mask'], iterations=4)
        for j in k:
            y, x = int(round(mc[j, 0])), int(round(mc[j, 1]))
            rows.append((w, im, y, x, mc[j, 2], bool(pm[y, x]), 'top bottom left right'.split()[int(np.argmin(d[j]))], d[j].min(), (r0, r1, c0, c1), a.shape))
P(f'{len(rows)} answers within 1 mm of the image field border; on paint {sum(r[5] for r in rows)}')
for r in rows: P(f'{r[0]} {r[1]:10s} ({r[2]:4d},{r[3]:4d}) score {r[4]:5.1f} paint {int(r[5])} border {r[6]:6s} d {r[7]:.2f} mm field {r[8]} shape {r[9]}')
for s in range(0, len(rows), 16):
    fig, ax = plt.subplots(4, 8, figsize=(32, 16))
    for q, r in enumerate(rows[s:s+16]):
        a = np.load(f'data/{r[0]}/{r[1]}.npy', mmap_mode='r'); y, x = r[2], r[3]
        y0, x0 = max(0, y-48), max(0, x-48); c = np.asarray(a[y0:y+48, x0:x+48]).astype(float)
        ax.flat[2*q].imshow(c, cmap='gray', vmin=np.percentile(c, 1), vmax=c.max(), interpolation='nearest')
        ax.flat[2*q].plot([x-x0], [y-y0], 'r+', ms=20, mew=0.5)
        ax.flat[2*q].set_title(f'{r[0]} {r[1]} ({y},{x}) s={r[4]:.1f} p={int(r[5])} {r[6]}', fontsize=11)
        Y0, X0 = max(0, y-400), max(0, x-400); C = np.asarray(a[Y0:y+400:8, X0:x+400:8]).astype(float)
        ax.flat[2*q+1].imshow(C, cmap='gray', vmin=np.percentile(C, 1), vmax=np.percentile(C, 99.8))
        ax.flat[2*q+1].plot([(x-X0)/8], [(y-Y0)/8], 'r+', ms=20, mew=0.8)
    for q in ax.flat: q.axis('off')
    plt.tight_layout(); plt.savefig(f'work/r2/fig/k14_border_{s//16}.png', dpi=40); plt.close()
