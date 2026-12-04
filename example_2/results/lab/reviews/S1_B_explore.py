"""Reviewer S1 part B: quick distributions to choose levels (eta_b, ExG, colour rules). Reads /tmp/S1/B_raw.pkl."""
import pickle, numpy as np
d = pickle.load(open('/tmp/S1/B_raw.pkl', 'rb')); F = d['frames']; T = d['targets']
for s in ('morning', 'noon', 'afternoon'):
    e = np.array([f['eta_b'] for f in F if f['ses'] == s]); el = np.array([f['eta_L'] for f in F if f['ses'] == s])
    print(s, 'eta_b hist', np.histogram(e, bins=np.arange(0.30, 0.86, 0.04))[0], 'min %.3f max %.3f' % (e.min(), e.max()),
          '| eta_L min %.3f max %.3f' % (el.min(), el.max()))
print('bins', np.round(np.arange(0.30, 0.86, 0.04), 2))
q = np.array([f['exg_q'] for f in F]); print('ExG q50/90/99/99.9 per session medians')
for s in ('morning', 'noon', 'afternoon'):
    m = np.array([f['ses'] == s for f in F]); print(s, np.round(np.median(q[m], 0), 3), 'max q99.9 %.3f' % q[m, 3].max())
for lev in (0.04, 0.06, 0.08, 0.10, 0.12, 0.15):
    n = np.array([f['green'][lev][0] for f in F])
    print('ExG>%.2f frames with >=50 / 200 / 1000 px: %d %d %d ; top' % (lev, (n >= 50).sum(), (n >= 200).sum(), (n >= 1000).sum()),
          sorted(zip(n, [f['fid'] for f in F]))[-6:])
lb = np.array([t['lab_body'] for t in T if t['r'] >= 4]); lg = np.array([t['lab_grd'] for t in T if t['r'] >= 4])
cl = np.array([t['cls'] for t in T if t['r'] >= 4]); dd = lb - lg
print('ground Lab median', np.round(np.median(lg, 0), 1), 'q10', np.round(np.percentile(lg, 10, 0), 1), 'q90', np.round(np.percentile(lg, 90, 0), 1))
for c in sorted(set(cl)):
    m = cl == c; print(c, m.sum(), 'dLab q10/50/90', np.round(np.percentile(dd[m], [10, 50, 90], 0), 1).tolist(),
                       'body Lab q50', np.round(np.median(lb[m], 0), 1))
for nm, k in (('dL', 0), ('da', 1), ('db', 2)):
    print(nm, np.histogram(dd[:, k], bins=[-80, -30, -20, -10, -5, -3, 0, 3, 5, 10, 20, 30, 80])[0])

# --- green pixel inspection (appended)
import sys
from skimage.color import rgb2lab
from PIL import Image
for fid in sys.argv[1:]:
    rgb = np.load(f'/lab/data/{fid}/rgb.npy').astype(np.float32)
    R, G, B = rgb[..., 0], rgb[..., 1], rgb[..., 2]; exg = (2 * G - R - B) / (R + G + B + 1)
    lab = rgb2lab(rgb / 255)
    for lev in (0.1, 0.15, 0.2, 0.3):
        m = exg > lev
        if m.sum(): print(fid, lev, m.sum(), 'RGB med', np.median(rgb[m], 0), 'Lab med', np.round(np.median(lab[m], 0), 1))
    ov = rgb.copy(); ov[exg > 0.15] = [255, 0, 255]
    Image.fromarray(np.concatenate([rgb, ov], 1).astype(np.uint8)).save(f'/tmp/S1/B_exg_{fid}.png')

# --- strict green: ExG>lev and G is the largest channel by >=6 and R+G+B>=120 (appended)
import glob
rows = []
for i in range(1, 218):
    fid = 'f%04d' % i
    rgb = np.load(f'/lab/data/{fid}/rgb.npy').astype(np.float32)
    R, G, B = rgb[..., 0], rgb[..., 1], rgb[..., 2]; S = R + G + B; exg = (2 * G - R - B) / (S + 1)
    base = (G >= R + 6) & (G >= B + 6) & (S >= 120)
    rows.append([i] + [int((base & (exg > l)).sum()) for l in (0.04, 0.06, 0.08, 0.10, 0.15)])
rows = np.array(rows)
print('strict-green pixel counts per frame, levels 0.04 .06 .08 .10 .15: frames with >=200 px', (rows[:, 1:] >= 200).sum(0),
      '>=1000', (rows[:, 1:] >= 1000).sum(0))
for s, (a, b) in (('morning', (1, 75)), ('noon', (76, 158)), ('afternoon', (159, 217))):
    m = (rows[:, 0] >= a) & (rows[:, 0] <= b); print(s, 'median counts', np.median(rows[m, 1:], 0), 'max', rows[m, 1:].max(0))
top = rows[np.argsort(-rows[:, 3])][:12]; print(top)

# --- overlays of strict green ExG>0.08 (magenta) with boxes (appended)
from PIL import ImageDraw
for fid in ('f0169', 'f0081', 'f0087', 'f0001'):
    rgb = np.load(f'/lab/data/{fid}/rgb.npy'); f = rgb.astype(np.float32)
    R, G, B = f[..., 0], f[..., 1], f[..., 2]; S = R + G + B; exg = (2 * G - R - B) / (S + 1)
    m = (G >= R + 6) & (G >= B + 6) & (S >= 120) & (exg > 0.08)
    ov = rgb.copy(); ov[m] = [255, 0, 255]
    im = Image.fromarray(np.concatenate([rgb, ov], 1)); dr = ImageDraw.Draw(im)
    for (y0, x0, y1, x1) in np.load(f'/lab/data/{fid}/frame_target.npz')['boxes']:
        dr.rectangle([x0 + 640 - 2, y0 - 2, x1 + 642, y1 + 2], outline=(0, 255, 0))
    im.save(f'/tmp/S1/B_green_{fid}.png'); print(fid, m.sum())

# --- scatter of body-minus-ground Lab (appended)
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
fig, ax = plt.subplots(1, 3, figsize=(18, 6)); col = dict(ap_plastic='y', ap_metal='orange', at_plastic='k', at_metal='c')
for c in col:
    m = cl == c
    ax[0].scatter(dd[m, 1], dd[m, 2], s=4, c=col[c], label=c); ax[1].scatter(dd[m, 1], dd[m, 0], s=4, c=col[c])
    ax[2].scatter(lb[m, 1], lb[m, 2], s=4, c=col[c])
ax[0].set_xlabel('da'); ax[0].set_ylabel('db'); ax[1].set_xlabel('da'); ax[1].set_ylabel('dL'); ax[2].set_xlabel('a body'); ax[2].set_ylabel('b body')
for a in ax: a.grid()
ax[0].legend(); fig.savefig('/tmp/S1/B_lab_scatter.png', dpi=70)
