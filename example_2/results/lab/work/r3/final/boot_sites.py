"""Paired bootstrap by physical mine (R1 a): the difference of missed boxes between two runs, resampling the sites of the
repaired layout within each session (boxes without a site, and frames not registered, form one pseudo-site per frame).
Answers on no box are not attributed to sites; they are resampled by frame blocks in lab.boot.
  python3 work/r3/final/boot_sites.py RUN_A RUN_B  (prefix r2: for round-2 runs) -> work/r3/tables/boot_sites_A__B.txt"""
import sys, numpy as np
ROOT = '/lab'; sys.path.insert(0, ROOT + '/work/r3'); import lab, labels
sys.path.insert(0, ROOT + '/work/lib'); import evalmines
def load(n): return lab.load(n[3:], True) if n.startswith('r2:') else lab.load(n)
A, B = sys.argv[1:3]; RA = load(A); RB = load(B); T = lab.targets(); lt = labels.layout('r3'); D = {}
for f in lab.FIDS:
    bs = np.asarray(lt.box_sites(f)) if lt.registered(f) else -np.ones(len(T[f][0]), int); s = lab.session(f)
    ta = evalmines.count(np.column_stack([RA[f]['y'], RA[f]['x'], RA[f]['L']]), 0.0, *T[f])['taken']; tb = evalmines.count(np.column_stack([RB[f]['y'], RB[f]['x'], RB[f]['L']]), 0.0, *T[f])['taken']
    for i in range(len(T[f][0])):
        key = (s, int(bs[i])) if bs[i] >= 0 else (s, f); D[key] = D.get(key, 0) + int(ta[i]) - int(tb[i])    # misses of B minus misses of A
rng = np.random.default_rng(20261128); out = []; tot = 0; var = 0
for s in lab.SE:
    v = np.array([d for k, d in D.items() if k[0] == s], float); bt = v[rng.integers(0, len(v), (4000, len(v)))].sum(1); tot += v.sum(); var += bt.var()
    out.append('%-9s %3d physical mines and pseudo-sites: difference of missed boxes %+d +- %.1f' % (s, len(v), v.sum(), bt.std()))
out.append('all: difference of missed boxes (%s minus %s) %+d +- %.1f (bootstrap over physical mines within session)' % (B, A, tot, np.sqrt(var)))
b = lab.boot(lab.errors(RA), lab.errors(RB)); out.append('for comparison, frame blocks: missed boxes %+d +- %.1f' % (b['D'][1] + b['D'][2], np.hypot(b['sd'][1], b['sd'][2])))
print('\n'.join(out)); open(ROOT + '/work/r3/tables/boot_sites_%s__%s.txt' % (A.replace(':', '_'), B.replace(':', '_')), 'w').write('\n'.join(out) + '\n')
