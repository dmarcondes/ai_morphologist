"""Figure: fitted outlines on 12 crops (3 squares, 3 rectangles, 3 border mines, 3 clutter answers).
python3 work/r2/stats/outline_fig.py RUN OUT.png   (targets/layouts for choosing the examples only)"""
import os
for k in ['OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS']: os.environ[k] = '1'
import sys, pickle, numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
sys.path.insert(0, 'work/r2/pipe'); sys.path.insert(0, 'work/r2/stats'); sys.path.insert(0, 'work/r2/layout'); sys.path.insert(0, 'work/lib')
import m3, outline as OL, layout_tools as lt, evalmines
P = dict(m3.P3)
run, png = sys.argv[1], sys.argv[2]
FR = pickle.load(open('work/r2/runs/%s/fit.pkl' % run, 'rb')); res = FR['res']; lab = FR['lab']
REF = pickle.load(open('work/r2/runs/c4_P/fit.pkl', 'rb'))['res']

def tgt(f):
    t = np.load('data/%s/frame_target.npz' % f, allow_pickle=True); return t['boxes'], t['classes']

def found(R, f, i):
    b, c = tgt(f); pr = np.column_stack([R[f]['y'], R[f]['x'], R[f]['L']]); return bool(evalmines.count(pr, 0.0, b, c)['taken'][i])

ex = []   # (kind, frame, box index or None, y, x)
def pick_site(site, k, kind):
    got = 0
    for f in sorted(res):
        if not lt.registered(f): continue
        bs = lt.box_sites(f); b, _ = tgt(f)
        for i in np.nonzero(bs == site)[0]:
            if found(REF, f, i): continue          # cases the reference misses
            ex.append((kind + ' ' + lt.site_label(site), f, i)); got += 1; break
        if got >= k: return
pick_site(201, 1, 'square'); pick_site(109, 1, 'square'); pick_site(301, 1, 'square')
pick_site(112, 2, 'rect'); pick_site(204, 1, 'rect')
nb = 0
for f in sorted(res):
    b, _ = tgt(f)
    for i in range(len(b)):
        if ((b[i, 0] <= 1) | (b[i, 1] <= 1) | (b[i, 2] >= 510) | (b[i, 3] >= 638)) and not found(REF, f, i) and nb < 3 and int(f[1:]) % 3 == nb % 3:
            ex.append(('border', f, i)); nb += 1
cl = []
for f in sorted(res):
    m = (res[f]['L'] >= 0) & (lab[f] == 0)
    for j in np.nonzero(m)[0]: cl.append((res[f]['L'][j], f, j))
cl.sort(reverse=True)
for L_, f, j in cl[:3]: ex.append(('clutter L=%.1f' % L_, f, -1 - j))

fig, axs = plt.subplots(3, 4, figsize=(16, 12.5))
for ax, (kind, f, i) in zip(axs.ravel(), ex):
    rgb = np.load('data/%s/rgb.npy' % f); R = res[f]
    if i >= 0:
        b, c = tgt(f); bb = b[i]; cy, cx = (bb[0] + bb[2]) / 2, (bb[1] + bb[3]) / 2
        d = np.hypot(R['y'] - cy, R['x'] - cx); j = int(np.argmin(d)); hs = max(bb[2] - bb[0], bb[3] - bb[1]) / 2
        if d[j] > max(hs, 4): j = None
        st = 'found' if found(res, f, i) else 'missed'
    else:
        j = -1 - i; bb = None; cy, cx = R['y'][j], R['x'][j]; hs = R['r'][j]; st = 'answer'
    if j is not None: y0, x0, r0 = R['y'][j], R['x'][j], R['r'][j]
    else: y0, x0, r0 = cy, cx, max(hs, 2)
    o = OL.outlines_for(rgb, np.array([y0]), np.array([x0]), np.array([r0]), P)
    h = int(max(3 * r0, 2.2 * hs, 14)); ya, yb = int(max(0, cy - h)), int(min(512, cy + h)); xa, xb = int(max(0, cx - h)), int(min(640, cx + h))
    ax.imshow(rgb[ya:yb, xa:xb], extent=(xa - .5, xb - .5, yb - .5, ya - .5), interpolation='nearest')
    cv = o['curves'][0]; ax.plot(cv[:, 1], cv[:, 0], 'r-', lw=1.3)
    t = np.linspace(0, 2 * np.pi, 100); ax.plot(x0 + r0 * np.cos(t), y0 + r0 * np.sin(t), 'c:', lw=1)
    if bb is not None: ax.plot([bb[1], bb[3], bb[3], bb[1], bb[1]], [bb[0], bb[0], bb[2], bb[2], bb[0]], 'y--', lw=1)
    ax.set_xlim(xa - .5, xb - .5); ax.set_ylim(yb - .5, ya - .5)
    Ls = '' if j is None else ' L=%.1f' % R['L'][j]
    ax.set_title('%s %s (%s)%s\nS=%.2f r=%.1f r_eq=%.1f el=%.2f vis=%.2f' % (kind, f, st, Ls, o['S'][0], r0, o['r_eq'][0], o['elong'][0], o['vis'][0]), fontsize=9)
    ax.set_xticks([]); ax.set_yticks([])
fig.suptitle('run %s: red = fitted outline (DP), cyan dotted = ring of the object radius r, yellow dashed = box' % run)
plt.tight_layout(); plt.savefig(png, dpi=80)
for e in ex: print(e)
