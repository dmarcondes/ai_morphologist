"""E3 copy of work/r3/r3_composites.py: output to /tmp/revE3/spacing/labcopy, 3 processes. Run: python3 reviews/E3_spacing_labcopy_r3_composites.py final5 fin2"""
"""R3 (referee E): the prior on the number of mines measured where it matters: composites without boxed mines and with
1-3 mines, with the prior at half and double weight and with a prior whose mode is zero; per session and per height
class; and whether the fit itself can say that a frame is empty (gain of log-likelihood of the object mixture over
'no mines', on mine-free composites against the dev frames).
  python3 work/r3/r3_composites.py CFG [STATCACHE] -> work/r3/tables/r3_composites_CFG.txt"""
import sys, os, pickle, numpy as np
sys.path.insert(0, '/lab/work/r3'); import lab, labels
_run = lab.run; lab.run = lambda *a, **k: _run(*a, **dict(k, nproc=3))   # E3 copy: at most 3 processes
name = sys.argv[1]; stat = sys.argv[2] if len(sys.argv) > 2 else 'base'
cfg = pickle.load(open(os.path.join(lab.ROOT, 'work/r3/cache/cfg_%s.pkl' % name), 'rb')); out = []
def pr(s): print(s); out.append(s)
T = lab.targets()
def atsize(f):
    B, cl = T[f]; at = np.array([c.startswith('at') for c in cl]); s = np.sqrt((B[:, 2] - B[:, 0]) * (B[:, 3] - B[:, 1])); return float(np.median(s[at])) if at.any() else float(np.median(s) / 0.5)
HIGH = {f: atsize(f) < 13 for f in lab.FIDS}
def scaled(g, w): return (1 + (g[0] - 1) * w, g[1] * w)
ms, mr = cfg.get('mines_shape', 6.16), cfg.get('mines_rate', 0.534); om = cfg.get('obj_mines', (6.16, 0.534))
VAR = [('prior as estimated (mean %.1f mines)' % (om[0] / om[1]), {}),
       ('prior at half weight', dict(mines_shape=scaled((ms, mr), .5)[0], mines_rate=scaled((ms, mr), .5)[1], obj_mines=scaled(om, .5))),
       ('prior at double weight', dict(mines_shape=scaled((ms, mr), 2)[0], mines_rate=scaled((ms, mr), 2)[1], obj_mines=scaled(om, 2))),
       ('prior with its mode at zero mines (exponential, same mean)', dict(mines_shape=1.0, mines_rate=mr / ms, obj_mines=(1.0, om[1] / om[0])))]
Cm = lab.load_cache(stat + '_minefree'); Cf = lab.load_cache(stat + '_fewmine')
pr('== composites without boxed mines (217 frames): answers per frame; then by session; frames above about 25 m (%d) and below; and split by the repaired layout' % sum(HIGH.values()))
gains = {}
for nm, ov in VAR:
    res = lab.run(Cm, dict(cfg, **ov), fids=sorted(Cm['T'])); fids, E = lab.errors_set(res, Cm); fa = E[:, 2]; ses = np.array([lab.SE.index(lab.session(f)) for f in fids]); hi = np.array([HIGH[f] for f in fids])
    c = np.zeros(4, int)
    for f in fids:
        r = res[f]; m = r['L'] >= 0
        if m.any():
            l = labels.point_labels(f, r['y'][m], r['x'][m], T[f][0], 'r3')[0]; c += [(l == 1).sum(), (l == 2).sum() + (l == 3).sum(), (l == 0).sum(), (l == -1).sum()]
    pr('  %-55s %d answers (%.2f per frame; frames with an answer %d) | morning %.2f noon %.2f afternoon %.2f | above 25 m %.2f, below %.2f | on a mine without box %d, on a covered box %d, on no mine %d, unregistered %d' % (
        nm, fa.sum(), fa.mean(), (fa > 0).sum(), fa[ses == 0].mean(), fa[ses == 1].mean(), fa[ses == 2].mean(), fa[hi].mean(), fa[~hi].mean(), *c))
    if not ov: gains['minefree'] = np.array([[res[f]['obj']['par']['gain'], res[f]['obj']['par']['top'], res[f]['obj']['par']['mu']] for f in fids]); sens = lab.errors_set(res, Cm, 'L_sensor')[1]; pr('     (before the spacing law: %d answers; law applied in %d frames)' % (sens[:, 2].sum(), sum(bool(res[f]['spacing'].get('applied')) for f in fids)))
pr('== composites with 1-3 boxes kept (%d frames): missed AP / AT, answers on no box; recall by boxes kept' % len(Cf['T']))
for nm, ov in VAR:
    res = lab.run(Cf, dict(cfg, **ov), fids=sorted(Cf['T'])); fids, E = lab.errors_set(res, Cf); rec = {}
    for f in fids:
        B, cl = Cf['boxes'][f]; r = res[f]; cnt = lab.evalmines.count(np.column_stack([r['y'], r['x'], r['L']]), 0.0, B, cl); k = len(B); rec.setdefault(k, [0, 0]); rec[k][0] += int(cnt['taken'].sum()); rec[k][1] += k
    pr('  %-55s %d / %d / %d | recall %s | frames without an answer %d' % (nm, *E.sum(0), ', '.join('%d: %.2f' % (k, v[0] / v[1]) for k, v in sorted(rec.items())), sum((res[f]['L'] >= 0).sum() == 0 for f in fids)))
pr('== can the frame say it is empty? gain of the object mixture over "no mines" (nats), and the sum of the three largest object log-odds')
res = lab.run(stat, cfg); gains['dev'] = np.array([[res[f]['obj']['par']['gain'], res[f]['obj']['par']['top'], res[f]['obj']['par']['mu']] for f in lab.FIDS])
for j, nm in ((0, 'gain'), (1, 'three largest log-odds'), (2, 'fitted expected number of mines')):
    a = gains['dev'][:, j]; b = gains['minefree'][:, j]; auc = (a[:, None] > b[None, :]).mean() + 0.5 * (a[:, None] == b[None, :]).mean()
    pr('  %-32s dev frames: quantiles 1/5/25/50%% %s | mine-free composites: 50/75/95/99%% %s | P(dev > mine-free) = %.3f' % (nm, np.round(np.percentile(a, [1, 5, 25, 50]), 1).tolist(), np.round(np.percentile(b, [50, 75, 95, 99]), 1).tolist(), auc))
open('/tmp/revE3/spacing/labcopy/r3_composites_%s.txt' % name, 'w').write('\n'.join(out) + '\n')
