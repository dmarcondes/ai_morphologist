"""th2: per-session distribution of the two-pass shifts logged by thermal2.register (TH2_SHIFT_LOG).
usage: python3 work/r2/stats/th2_shift_summary.py LOG [LOG ...]   (keys -> frame ids by the same content hash)"""
import sys, hashlib, numpy as np
ROOT = '/lab'
def key(rgb): return hashlib.md5(np.ascontiguousarray(rgb[::7, ::7]).tobytes()).hexdigest()[:12]
K = {key(np.load(ROOT + '/data/f%04d/rgb.npy' % i)): i for i in range(1, 218)}
def sess(i): return 'morning' if i <= 75 else ('noon' if i <= 158 else 'afternoon')
def summary(path):
    rows = {}
    for ln in open(path):
        p = ln.split()
        if len(p) < 6 or p[0] not in K: continue
        rows[K[p[0]]] = (int(p[1]), int(p[2]), float(p[3]), float(p[4]), int(p[5]), int(p[6]), int(p[7]))
    out = ['%s: %d frames logged' % (path, len(rows))]
    for s in ['morning', 'noon', 'afternoon', 'all']:
        ids = [i for i in rows if s == 'all' or sess(i) == s]
        if not ids: continue
        R = np.array([rows[i] for i in ids], float); m = np.hypot(R[:, 0], R[:, 1]); app = m > 0
        few = (R[:, 4] < 3).sum(); raw = np.hypot(R[:, 5], R[:, 6])
        out.append('  %-9s n=%3d  places median %d (<3: %d frames)  shift applied in %d (%.0f%%); |t| of applied: median %.1f, quartiles %.1f-%.1f, max %.1f;'
                   ' median t (dy,dx) of applied %s; |t_raw| (argmax before the gate) median %.1f; gain/null95 median %.2f'
                   % (s, len(ids), np.median(R[:, 4]), few, app.sum(), 100 * app.mean(), np.median(m[app]) if app.any() else 0,
                      *(np.percentile(m[app], [25, 75]) if app.any() else (0, 0)), m.max(),
                      np.median(R[app][:, :2], 0).tolist() if app.any() else '-', np.median(raw), np.nanmedian(R[:, 2] / np.where(R[:, 3] > 0, R[:, 3], np.nan))))
    # frame-to-frame change of applied shifts (consecutive frames both shifted)
    ids = sorted(rows); ch = [np.hypot(rows[b][0] - rows[a][0], rows[b][1] - rows[a][1]) for a, b in zip(ids[:-1], ids[1:]) if b == a + 1 and sess(a) == sess(b) and rows[a][:2] != (0, 0) and rows[b][:2] != (0, 0)]
    if ch: out.append('  change of t between consecutive frames (both shifted): median %.1f, 90%% %.1f (n=%d)' % (np.median(ch), np.percentile(ch, 90), len(ch)))
    return '\n'.join(out), rows
if __name__ == '__main__':
    for p in sys.argv[1:]: print(summary(p)[0])
