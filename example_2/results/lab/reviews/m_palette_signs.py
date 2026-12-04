"""Reviewer M, palette step 3: the lab's work/scripts/thermal_signs.py recomputed (same code, same random positions)
with (a) the lab scalar and (b) scalar = t (arc-length position on the re-fitted palette curve of the session,
/tmp/revM/curve_*.npy from reviews/m_palette_fit.py). Output: /tmp/revM/thermal_signs_lab.txt, thermal_signs_t.txt
usage: python3 reviews/m_palette_signs.py"""
import os
for k in ['OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS']: os.environ[k] = '1'
import numpy as np, glob, json, sys, importlib.util
sys.path.insert(0, 'reviews'); import m_palette_fit as pf
m = pf.fm
curves = {k: np.load('/tmp/revM/curve_%s.npy' % k) for k in 'MNF'}
rows = {'lab': [], 't': []}; rng = np.random.default_rng(0)
def stat(T, cy, cx, rb):                       # verbatim from work/scripts/thermal_signs.py
    H, W = T.shape; R = int(np.ceil(2 * rb)) + 1
    y0, y1, x0, x1 = int(cy) - R, int(cy) + R + 1, int(cx) - R, int(cx) + R + 1
    if y0 < 0 or x0 < 0 or y1 > H or x1 > W: return None
    P = T[y0:y1, x0:x1]; yy, xx = np.mgrid[y0:y1, x0:x1]; rr = np.hypot(yy - cy, xx - cx)
    d = P[rr <= max(0.8 * rb, 1)]; a = P[(rr > 1.3 * rb) & (rr <= 2 * rb)]
    return d.mean() - a.mean(), np.percentile(d, 90) - np.median(a), np.percentile(d, 10) - np.median(a)
for d in sorted(glob.glob('data/f*')):
    lw = np.load(d + '/lwir.npy'); i = int(d[-4:])
    Ts = {'lab': m.thermal_scalar(lw), 't': pf.t_image(lw, curves[pf.session_of(i)])}
    t = np.load(d + '/frame_target.npz', allow_pickle=True); tod = json.load(open(d + '/frame.json'))['time_of_day']
    for b, c in zip(t['boxes'], t['classes']):
        rb = np.sqrt((b[2] - b[0] + 1) * (b[3] - b[1] + 1)) / 2
        s = {k: stat(T, (b[0] + b[2]) / 2, (b[1] + b[3]) / 2, rb) for k, T in Ts.items()}
        if s['lab'] is None: continue
        ref = {k: [] for k in Ts}
        for _ in range(60):
            py, px = rng.integers(60, 452), rng.integers(60, 580)
            for k, T in Ts.items():
                q = stat(T, py, px, rb)
                if q is not None: ref[k].append(q)
        for k in Ts:
            r = np.array(ref[k]); med = np.median(r, 0); sc = 1.4826 * np.median(np.abs(r - med), 0) + 1e-6
            rows[k].append((tod, str(c), rb) + tuple((np.array(s[k]) - med) / sc))
for k in rows:
    out = ['z of thermal contrast at targets (disc-annulus, hottest decile, coldest decile), frame-normalised. scalar = %s' % k,
           'session    class       n   | mean contrast: %warm(z>2) %cold(z<-2) %none | hot part z>3: %  | cold part z<-3: % | median z']
    for tod in ['morning', 'noon', 'afternoon']:
        for c in ['at_plastic', 'at_metal', 'ap_plastic', 'ap_metal']:
            r = np.array([x[3:] for x in rows[k] if x[0] == tod and x[1] == c])
            if len(r) == 0: continue
            z = r[:, 0]; out.append('%-10s %-10s %4d | %5.0f %5.0f %5.0f | %5.0f | %5.0f | %5.1f' % (tod, c, len(r), 100 * (z > 2).mean(), 100 * (z < -2).mean(), 100 * (np.abs(z) <= 2).mean(), 100 * (r[:, 1] > 3).mean(), 100 * (r[:, 2] < -3).mean(), np.median(z)))
    open('/tmp/revM/thermal_signs_%s.txt' % k, 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
np.save('/tmp/revM/thermal_signs_rows.npy', np.array([rows['lab'], rows['t']], dtype=object), allow_pickle=True)
