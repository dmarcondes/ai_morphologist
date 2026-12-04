"""Reviewer M r3, reply: what the scale term of the offset is worth. Same per-box shifts as reviews/m3_reg_analysis.py
(section 5). Within-frame scatter of the per-box shift about the frame's own mean shift, before and after removing
the session's slopes (dy on y, dx on x), and the share of variance the slopes explain.  -> /tmp/revM3/reply_scale.txt"""
import pickle, numpy as np
D = pickle.load(open('/tmp/revM3/reg/frames.pkl', 'rb')); SM = 10; out = []
def ses(f): n = int(f[1:]); return 'morning' if n <= 75 else ('noon' if n <= 158 else 'afternoon')
rows = []
for f in sorted(D):
    r = D[f]
    if r.get('tstar') is None or r.get('perbox') is None: continue
    good = []
    for pb in r['perbox']:
        if pb is None: continue
        i, j = pb['best'][0] + SM, pb['best'][1] + SM; q = r['q90'][pb['band'], i, j]
        if np.isfinite(q) and pb['bmax'] >= q and pb['bmax'] > 0: good.append(pb)
    if len(good) >= 6:
        for pb in good: rows.append((f, ses(f), pb['y'], pb['x'], pb['best'][0], pb['best'][1], abs(pb['best'][0]) >= 10 or abs(pb['best'][1]) >= 10 or np.hypot(*pb['best']) >= 9.5))
out.append('boxes %d in %d frames; per-box shifts at the search bound (|t| >= 9.5): %d' % (len(rows), len(set(x[0] for x in rows)), sum(x[6] for x in rows)))
for s in ['morning', 'noon', 'afternoon']:
    for nm, sub in (('all boxes', [x for x in rows if x[1] == s]), ('without shifts at the bound', [x for x in rows if x[1] == s and not x[6]])):
        Y = []; X = []; U = []; V = []
        for f in sorted(set(x[0] for x in sub)):
            rr = [x for x in sub if x[0] == f]
            if len(rr) < 4: continue
            y = np.array([x[2] for x in rr], float); x_ = np.array([x[3] for x in rr], float); dy = np.array([x[4] for x in rr], float); dx = np.array([x[5] for x in rr], float)
            Y.append(y - y.mean()); X.append(x_ - x_.mean()); U.append(dy - dy.mean()); V.append(dx - dx.mean())
        Y, X, U, V = map(np.concatenate, (Y, X, U, V)); by = (Y * U).sum() / (Y * Y).sum(); bx = (X * V).sum() / (X * X).sum()
        r0 = np.hypot(U, V); r1 = np.hypot(U - by * Y, V - bx * X)
        # robust slope (Theil-like: median of ratios over pairs is heavy; use Huber-ish by trimming residuals > 6 px)
        k = (np.abs(V - bx * X) < 6); bxr = (X[k] * V[k]).sum() / (X[k] * X[k]).sum(); k2 = (np.abs(U - by * Y) < 6); byr = (Y[k2] * U[k2]).sum() / (Y[k2] * Y[k2]).sum()
        out.append('%-9s %-28s n %4d | slope dy/y %+.2f%%  dx/x %+.2f%% (trimmed: %+.2f%%, %+.2f%%) | scatter about the frame mean: median %.2f -> %.2f px, rms %.2f -> %.2f | variance explained %.1f%% | sd of x within frame %.0f px'
                   % (s, nm, len(X), 100 * by, 100 * bx, 100 * byr, 100 * bxr, np.median(r0), np.median(r1), np.sqrt((r0 ** 2).mean()), np.sqrt((r1 ** 2).mean()), 100 * (1 - (r1 ** 2).sum() / (r0 ** 2).sum()), X.std()))
open('/tmp/revM3/reply_scale.txt', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
