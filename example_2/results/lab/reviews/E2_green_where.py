"""E2 green: where are the extra false answers of vis_green (A)? python3 -I reviews/E2_green_where.py (lab root)
Per session totals for every variant; per-frame delta of false answers vs clipping share (Spearman);
distance of each false answer to the nearest pixel changed by the clip in A, for A, orig, D and random points.
Writes /tmp/revE2/green/where_*.tsv."""
import os, sys, json, importlib.util
import numpy as np
from scipy import ndimage as ndi
from scipy.stats import spearmanr
ROOT = os.getcwd(); OUT = '/tmp/revE2/green/out'
def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m; spec.loader.exec_module(m); return m
ev = _load('e2g_eval', os.path.join(ROOT, 'reviews/E2_green_eval.py'))
rn = _load('e2g_run', os.path.join(ROOT, 'reviews/E2_green_run.py'))
VS = ['orig', 'A', 'B', 'C', 'D']   # E was run on 50 frames only (bitwise equal to orig there)
sess = lambda f: 'morning' if int(f[1:]) <= 75 else ('noon' if int(f[1:]) <= 158 else 'afternoon')
fids = sorted(d for d in os.listdir(os.path.join(ROOT, 'data')) if d.startswith('f'))
fids = [f for f in fids if all(os.path.exists(os.path.join(OUT, v, f + '.npy')) for v in VS)]
tot = {}; per = []; dist = {v: [] for v in ['A', 'orig', 'D', 'C', 'rand']}; rng = np.random.default_rng(0)
for fid in fids:
    t = np.load(os.path.join(ROOT, 'data', fid, 'frame_target.npz'), allow_pickle=True)
    b = np.asarray(t['boxes'], float).reshape(-1, 4); cl = [str(c) for c in t['classes']]
    cs = json.load(open(os.path.join(OUT, 'clipstats', fid + '.json')))
    rgb = np.load(os.path.join(ROOT, 'data', fid, 'rgb.npy')); y = rn.green_float(rgb)
    clipm = ((y < -0.5) | (y >= 255.5)).any(-1)
    dt = ndi.distance_transform_edt(~clipm) if clipm.any() else np.full(clipm.shape, np.inf)
    row = dict(fid=fid, session=sess(fid), any_clip=cs['any_clip'])
    for v in VS:
        o = np.load(os.path.join(OUT, v, fid + '.npy')); e = ev.frame_errors(o, b, cl)
        k = (sess(fid), v); tot[k] = tot.get(k, np.zeros(4, int)) + np.array(e)
        row[v + '_fa'] = e[2]; row[v + '_apm'] = e[0]; row[v + '_atm'] = e[1]
        if v in dist:
            a = o[o[:, 2] >= 0]; asg = ev.match(a[:, :2], a[:, 2], b); fp = a[asg < 0]
            yi = np.clip(np.round(fp[:, 0]).astype(int), 0, 511); xi = np.clip(np.round(fp[:, 1]).astype(int), 0, 639)
            dist[v] += list(dt[yi, xi])
    ry = rng.integers(0, 512, 20); rx = rng.integers(0, 640, 20); dist['rand'] += list(dt[ry, rx])
    per.append(row)
keys = list(per[0])
with open('/tmp/revE2/green/where_perframe.tsv', 'w') as f:
    f.write('\t'.join(keys) + '\n')
    for r in per: f.write('\t'.join(str(r[k]) for k in keys) + '\n')
print('frames', len(fids))
for s in ['morning', 'noon', 'afternoon']:
    print(s, ' '.join('%s=%s' % (v, '/'.join(map(str, tot[(s, v)][:3]))) for v in VS if (s, v) in tot))
clip = np.array([r['any_clip'] for r in per])
for a_, b_ in [('A', 'orig'), ('A', 'B'), ('C', 'B'), ('D', 'B'), ('A', 'D')]:
    d = np.array([r[a_ + '_fa'] - r[b_ + '_fa'] for r in per])
    print('dFA %s-%s: sum %+d, frames up %d down %d; spearman vs clip share rho=%.2f p=%.2g' % (
        a_, b_, d.sum(), (d > 0).sum(), (d < 0).sum(), *spearmanr(d, clip)))
for s in ['morning', 'noon', 'afternoon']:
    c = clip[[r['session'] == s for r in per]]; print('clip share %s: median %.3f, max %.3f' % (s, np.median(c), c.max()))
with open('/tmp/revE2/green/where_dist.tsv', 'w') as f:
    for v, d in dist.items():
        d = np.array(d); f.write(v + '\t' + '\t'.join('%.1f' % x for x in d) + '\n')
        print('false answers %-4s n=%4d  share within 3/6/10 px of a clipped pixel: %.2f %.2f %.2f' % (
            v, len(d), (d <= 3).mean(), (d <= 6).mean(), (d <= 10).mean()))
