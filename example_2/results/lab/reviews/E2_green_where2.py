"""E2 green: the NEW false answers of a variant (false answers with no answer of orig within 3 px), per session, and
their distance to the nearest pixel changed by the clip (y < -0.5 or y >= 255.5 in the float vis_green map), with
the channel and side (lo/hi) of that nearest clipped pixel; and the per-session clip statistics.
python3 -I reviews/E2_green_where2.py [variant=A] (lab root) -> /tmp/revE2/green/where2_<variant>.tsv"""
import os, sys, json, importlib.util
import numpy as np
from scipy import ndimage as ndi
ROOT = os.getcwd(); OUT = '/tmp/revE2/green/out'
def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m; spec.loader.exec_module(m); return m
ev = _load('e2g_eval', os.path.join(ROOT, 'reviews/E2_green_eval.py'))
rn = _load('e2g_run', os.path.join(ROOT, 'reviews/E2_green_run.py'))
V = sys.argv[1] if len(sys.argv) > 1 else 'A'
sess = lambda f: 'morning' if int(f[1:]) <= 75 else ('noon' if int(f[1:]) <= 158 else 'afternoon')
fids = sorted(d for d in os.listdir(os.path.join(ROOT, 'data')) if d.startswith('f'))
rows = []; cst = {}
for fid in fids:
    t = np.load(os.path.join(ROOT, 'data', fid, 'frame_target.npz'), allow_pickle=True)
    b = np.asarray(t['boxes'], float).reshape(-1, 4)
    rgb = np.load(os.path.join(ROOT, 'data', fid, 'rgb.npy')); y = rn.green_float(rgb)
    lo = y < -0.5; hi = y >= 255.5; cm = (lo | hi).any(-1)
    cs = json.load(open(os.path.join(OUT, 'clipstats', fid + '.json')))
    cst.setdefault(sess(fid), []).append(np.r_[cs['any_clip'], cs['lo'], cs['hi'], cs['lev_A']])
    o = np.load(os.path.join(OUT, 'orig', fid + '.npy')); o = o[o[:, 2] >= 0]
    a = np.load(os.path.join(OUT, V, fid + '.npy')); a = a[a[:, 2] >= 0]
    asg = ev.match(a[:, :2], a[:, 2], b); fp = a[asg < 0]
    if len(fp) == 0: continue
    dmin = np.hypot(fp[:, 0][:, None] - o[:, 0][None], fp[:, 1][:, None] - o[:, 1][None]).min(1) if len(o) else np.full(len(fp), np.inf)
    if cm.any():
        dt, (iy, ix) = ndi.distance_transform_edt(~cm, return_indices=True)
    for p, dm in zip(fp, dmin):
        if dm <= 3: continue
        yi, xi = int(round(p[0])), int(round(p[1]))
        if cm.any():
            d = dt[yi, xi]; ny, nx = iy[yi, xi], ix[yi, xi]
            side = ''.join('RGB'[c] + ('-' if lo[ny, nx, c] else '+') for c in range(3) if lo[ny, nx, c] or hi[ny, nx, c])
            n15 = int(cm[max(yi - 15, 0):yi + 16, max(xi - 15, 0):xi + 16].sum())
        else: d, side, n15 = np.inf, '', 0
        rows.append((fid, sess(fid), round(p[0]), round(p[1]), round(p[2], 2), round(float(d), 1), side, n15,
                     *[int(v) for v in rgb[yi, xi]]))
with open('/tmp/revE2/green/where2_%s.tsv' % V, 'w') as f:
    f.write('fid\tsession\ty\tx\tscore\tdist_clip\tclip_side\tn_clipped_31x31\tR\tG\tB\n')
    for r in rows: f.write('\t'.join(map(str, r)) + '\n')
print(V, 'new false answers (no orig answer within 3 px):', len(rows))
for s in ['morning', 'noon', 'afternoon']:
    R = [r for r in rows if r[1] == s]; d = np.array([r[5] for r in R]) if R else np.zeros(0)
    c = np.array(cst[s])
    print(' %-9s n=%3d within 0/3/10 px of clipped: %d/%d/%d | frames %d, clip share median %.4f max %.4f, lo RGB %s hi RGB %s' % (
        s, len(R), (d <= 0).sum(), (d <= 3).sum(), (d <= 10).sum(), len(c), np.median(c[:, 0]), c[:, 0].max(),
        np.round(c[:, 1:4].mean(0), 4), np.round(c[:, 4:7].mean(0), 4)))
    sides = {}
    for r in R:
        if r[5] <= 3: sides[r[6]] = sides.get(r[6], 0) + 1
    print('   nearest clipped channel (answers within 3 px):', sides)
