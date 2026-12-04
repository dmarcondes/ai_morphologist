"""False points of organiser_run (answer points that found no box), labels, and contact sheets. Writes only into this directory."""
import numpy as np, sys, os, csv, json
R = '/lab_writer'
sys.path.insert(0, os.path.join(R, 'writer/scripts/lib'))
from common import FRAMES, load, targets, match, DATA
from labels import label, sites
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
OUT = os.path.dirname(os.path.abspath(__file__)); RUN = os.path.join(R, 'organiser_run/outputs')
reg = {r['frame']: int(float(r['registered'])) for r in csv.DictReader(open(os.path.join(R, 'writer/work/layout_export/frames.csv')))}
rows = []
for f in FRAMES:
    o = np.load(os.path.join(RUN, f + '.npz')); b, c = targets(f); m = o['mines']
    ans = m[m[:, 2] >= float(o['threshold'])]; found, used, _ = match(b, ans)
    sess = json.load(open(os.path.join(DATA, f, 'frame.json')))['time_of_day']
    for p in ans[~used]:
        y, x, s = float(p[0]), float(p[1]), float(p[2]); lab = int(label(f, b, y, x)[0])
        bd = min(y, x, 511 - y, 639 - x); sy = sx = sz = sd = ''
        if lab == 2:
            for (a1, a2, a3) in sites().get(f, []):
                if np.hypot(a1 - y, a2 - x) <= max(6.0, a3): sy, sx, sz, sd = a1, a2, a3, float(np.hypot(a1 - y, a2 - x)); break
        rows.append(dict(frame=f, session=sess, y=y, x=x, score=s, label=lab, border_dist=bd, registered=reg.get(f, ''),
                         site_y=sy, site_x=sx, site_half=sz, site_dist=sd))
with open(os.path.join(OUT, 'false_points.csv'), 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
L = []
def pr(s): print(s); L.append(s)
pr('false points: %d (labels: %s)' % (len(rows), sorted(set(r['label'] for r in rows))))
pr('label 2: %d / label 0: %d' % (sum(r['label'] == 2 for r in rows), sum(r['label'] == 0 for r in rows)))
pr('label 0 in registered frames: %d / in unregistered frames: %d' % (sum(r['label'] == 0 and r['registered'] == 1 for r in rows), sum(r['label'] == 0 and r['registered'] != 1 for r in rows)))
pr('label 0 in registered frames and > 8 px from border: %d' % sum(r['label'] == 0 and r['registered'] == 1 and r['border_dist'] > 8 for r in rows))
for ss in sorted(set(r['session'] for r in rows)):
    q = [r for r in rows if r['session'] == ss]
    pr('session %s: %d false points (label 2: %d, label 0 registered: %d, label 0 unregistered: %d)' % (ss, len(q), sum(r['label'] == 2 for r in q),
       sum(r['label'] == 0 and r['registered'] == 1 for r in q), sum(r['label'] == 0 and r['registered'] != 1 for r in q)))

sets = [('site', [r for r in rows if r['label'] == 2]),
        ('nosite', [r for r in rows if r['label'] == 0 and r['registered'] == 1 and r['border_dist'] > 8]),
        ('unreg', [r for r in rows if r['label'] == 0 and r['registered'] != 1])]
cache = {}
def get(f):
    if f not in cache: cache.clear(); cache[f] = load(f)
    return cache[f]
idx = []; h = 32
for name, items in sets:
    items = sorted(items, key=lambda r: (r['session'], r['frame'], -r['score']))
    for k in range(0, len(items), 12):
        chunk = items[k:k + 12]; fn = '%s_%02d.png' % (name, k // 12)
        fig, ax = plt.subplots(3, 8, figsize=(16, 6.5), squeeze=False)
        for a in ax.ravel(): a.axis('off')
        for i, r in enumerate(chunk):
            u = get(r['frame']); y, x = int(round(r['y'])), int(round(r['x']))
            for j, im in enumerate((u['rgb'], u['lwir'])):
                pad = np.pad(im, ((h, h), (h, h), (0, 0)), constant_values=128); cr = pad[y:y + 2 * h, x:x + 2 * h]
                cr = np.repeat(np.repeat(cr, 4, 0), 4, 1); a = ax[i // 4, 2 * (i % 4) + j]; a.imshow(cr, interpolation='nearest')
                T = lambda v, c0: (v - c0 + h) * 4 + 1.5   # image coord -> magnified crop coord (pixel centre)
                cy, cx = T(r['y'], y), T(r['x'], x)
                for d0, d1 in ((10, 22),):
                    a.plot([cx - d1, cx - d0], [cy, cy], 'w-', lw=1.2); a.plot([cx + d0, cx + d1], [cy, cy], 'w-', lw=1.2)
                    a.plot([cx, cx], [cy - d1, cy - d0], 'w-', lw=1.2); a.plot([cx, cx], [cy + d0, cy + d1], 'w-', lw=1.2)
                for b in u['boxes']:
                    a.add_patch(plt.Rectangle(((b[1] - x + h) * 4 - .5, (b[0] - y + h) * 4 - .5), (b[3] - b[1] + 1) * 4, (b[2] - b[0] + 1) * 4, fill=False, ec='white', lw=.6))
                if r['label'] == 2:
                    a.add_patch(plt.Circle((T(r['site_x'], x), T(r['site_y'], y)), max(6.0, r['site_half']) * 4, fill=False, ec='cyan', lw=1))
                a.set_xlim(-.5, 8 * h - .5); a.set_ylim(8 * h - .5, -.5)
            ax[i // 4, 2 * (i % 4)].set_title('%s (%d,%d) %.2f %s' % (r['frame'], y, x, r['score'], r['session']), fontsize=8, loc='left')
        plt.tight_layout(); plt.savefig(os.path.join(OUT, fn), dpi=90); plt.close(fig)
        idx.append((fn, chunk))
with open(os.path.join(OUT, 'INDEX.md'), 'w') as fh:
    fh.write('# Contact sheets of false points (organiser_run)\n\nLeft crop rgb, right crop lwir, 64x64 px x4; white ticks = answer point; cyan circle = projected unboxed site (radius max(6, expected half-size)); white rectangles = target boxes.\n\n## Counts\n\n')
    for s in L: fh.write('- ' + s + '\n')
    fh.write('\n## Files\n\n')
    for fn, chunk in idx:
        fh.write('### %s\n\n' % fn)
        for r in chunk: fh.write('- %s (y=%.1f, x=%.1f) score %.3f\n' % (r['frame'], r['y'], r['x'], r['score']))
        fh.write('\n')
print([fn for fn, _ in idx])
