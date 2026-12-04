"""Reviewer M round 2: the posterior per session, and P(box | physical mine, posterior). Lab's own run and labels
(work/r2/runs/final_r2/full.pkl, labels.pkl: 2 boxed target, 1 unboxed physical mine, 0 no mine, <0/3 unknown)."""
import pickle, numpy as np
D = pickle.load(open('work/r2/runs/final_r2/full.pkl', 'rb')); lab = pickle.load(open('work/r2/runs/final_r2/labels.pkl', 'rb'))
def session(f): n = int(f[1:]); return 'morning' if n <= 75 else ('noon' if n <= 158 else 'afternoon')
out = []
bins = [(-3, -1.5), (-1.5, -0.5), (-0.5, 0.5), (0.5, 1.5), (1.5, 3), (3, 5), (5, 99)]
for which, key in [('final log-odds L', 'L'), ('sensor log-odds', 'L_sensor')]:
    out.append('%s: per bin  n | mean posterior | share mines (boxed or not) | share boxed | P(box | mine)' % which)
    for s in ['morning', 'noon', 'afternoon', 'all']:
        L = np.concatenate([D[f][key] for f in sorted(D) if s in (session(f), 'all')]); l = np.concatenate([lab[f] for f in sorted(D) if s in (session(f), 'all')])
        ok = (l >= 0) & (l <= 2); row = []
        for lo, hi in bins:
            m = ok & (L >= lo) & (L < hi); n = max(m.sum(), 1); p = 1 / (1 + np.exp(-np.clip(L[m], -50, 50)))
            mines = ((l[m] == 1) | (l[m] == 2)).sum(); row.append('%4d %.2f %.2f %.2f %.2f' % (m.sum(), p.mean() if m.any() else 0, mines / n, (l[m] == 2).sum() / n, (l[m] == 2).sum() / max(mines, 1)))
        out.append('  %-9s ' % s + ' | '.join(row))
    out.append('  bins of log-odds: ' + ' '.join('[%g,%g)' % b for b in bins))
# threshold that minimises misses + false answers against boxes, two sessions -> third
import sys; sys.path.insert(0, 'reviews'); import m2_lib as ml
P = {f: np.column_stack([D[f]['y'], D[f]['x'], D[f]['L']]) for f in D}
ths = np.arange(-1, 2.01, 0.25)
tab = {s: np.array([ml.score({f: p for f, p in P.items() if session(f) == s}, t)[0] for t in ths]) for s in ['morning', 'noon', 'afternoon']}
out.append('equal-cost count along the threshold, per session (thresholds %s)' % ths.tolist())
for s in tab: out.append('  %-9s %s  best at %+.2f' % (s, tab[s].sum(1).tolist(), ths[np.argmin(tab[s].sum(1))]))
tot = np.zeros(3, int)
for s in tab:
    oth = sum(tab[o].sum(1) for o in tab if o != s); t = np.argmin(oth); tot += tab[s][t]; out.append('  held out %-9s threshold from the other two %+.2f -> %s' % (s, ths[t], tab[s][t].tolist()))
out.append('  held-out total %s (%d) against %s at threshold 0' % (tot.tolist(), tot.sum(), sum(tab[s][4] for s in tab).tolist()))
open('/tmp/revM2/reliab.txt', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
