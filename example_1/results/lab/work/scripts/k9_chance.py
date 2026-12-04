# k9_chance.py [opdir=work/r2/op_F] [grtag=x1] : the two frame rules of round 1 (temporal.stable, temporal.old), which the final operator still
# applies where the two exams do not register, measured under their null: the recent groups of a woman against the PRIOR OF ANOTHER WOMAN
# (same view; 37 unrelated priors per group). A rule that says "this group was already there" of an unrelated exam is wrong every time.
#  per single-image candidate group (operator.analyse 'regions') of every recent image:
#    old: j == k (all members matched one-to-one under one shift), NFA_match <= eps, not increased; stable: a prior region within TOL_T scoring as much.
#  -> rates with the other women's priors (chance) and with the woman's own prior, by k and by eps. No target is used.
import sys, json, pickle, math, importlib.util, numpy as np
OPDIR = sys.argv[1] if len(sys.argv) > 1 else 'work/r2/op_F'; GRTAG = sys.argv[2] if len(sys.argv) > 2 else 'x1'
sys.path.insert(0, OPDIR); sp = importlib.util.spec_from_file_location('r2_operator', f'{OPDIR}/operator.py'); op = importlib.util.module_from_spec(sp); sp.loader.exec_module(op)
import temporal
WOMEN = ['w%02d' % i for i in range(1, 39)]; res = {}; PX = {}
for w in WOMEN:
    G = pickle.load(open(f'work/r2/gr_{GRTAG}/{w}.pkl', 'rb'))
    for im in ('CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior'):
        px = json.load(open(f'data/{w}/{im}.json'))['pixel_size_mm']; op.grains = lambda a, px=0.07: G[im]
        res[(w, im)] = op.analyse(np.load(f'data/{w}/{im}.npy', mmap_mode='r'), px); PX[(w, im)] = px
pri = {}
for w in WOMEN:
    for v in ('CC', 'MLO'):
        r = res[(w, f'{v}_prior')]; pp = PX[(w, f'{v}_prior')]; fp = temporal.frame(r['geo'], pp)
        if fp is None or not len(r['o']): pri[(w, v)] = None; continue
        sel = r['alive'] & (r['S'] >= op.S_GROUP); G_, cell = temporal.breast_points(r['geo'])
        pri[(w, v)] = dict(fp=fp, Q=temporal.points(r['geo'], pp, r['o'][sel][:, :2]), SQ=r['S'][sel], G=G_, cell=cell, regs=r['regions'])
rows = []          # (own, k, j == k, nfa, increased, stable, score)
for w in WOMEN:
    for v in ('CC', 'MLO'):
        r = res[(w, f'{v}_recent')]; px = PX[(w, f'{v}_recent')]; fr = temporal.frame(r['geo'], px)
        if fr is None: continue
        for g in r['regions']:
            P = temporal.points(r['geo'], px, r['o'][g['mem']][:, :2]); SP = r['S'][g['mem']]; k = len(P)
            for u in WOMEN:
                q = pri[(u, v)]
                if q is None: continue
                j, nfa, dS = temporal.constellation(P, SP, q['Q'], q['SQ'], q['G'], q['cell'])
                rows.append((u == w, k, j == k, nfa, dS*math.sqrt(k)/temporal.SD_S >= temporal.Z_INC, temporal.stable(g, fr, q['regs'], q['fp']), g['score']))
T = np.array(rows, float); own = T[:, 0] > 0
print('single-image candidate groups of the 76 recent images: %d; tests against the own prior %d, against the priors of the 37 other women %d' % (own.sum(), own.sum(), (~own).sum()))
print("\nrule 'old' (all k members matched under one shift, NFA_match <= eps, not increased): share of the groups called old")
print('  eps | other women (chance) | own prior')
for eps in (1.0, 0.1, 0.01, 0.001):
    o = (T[:, 2] > 0) & (T[:, 3] <= eps) & (T[:, 4] == 0)
    print('  %5g | %.4f (%d of %d) | %.3f (%d of %d)' % (eps, o[~own].mean(), o[~own].sum(), (~own).sum(), o[own].mean(), o[own].sum(), own.sum()))
print('  by k at eps = 1: k | other women | own prior')
for k0, k1 in ((3, 3), (4, 4), (5, 6), (7, 10), (11, 99)):
    s = (T[:, 1] >= k0) & (T[:, 1] <= k1); o = (T[:, 2] > 0) & (T[:, 3] <= 1.0) & (T[:, 4] == 0)
    print('    %d-%d | %.4f (%d of %d) | %.3f (%d of %d)' % (k0, k1, o[s & ~own].mean(), o[s & ~own].sum(), (s & ~own).sum(), o[s & own].mean() if (s & own).any() else 0, o[s & own].sum(), (s & own).sum()))
print('  all members matched (j = k) whatever the NFA: other women %.4f | own %.3f;  of those, NFA_match <= 1: other %.3f | own %.3f' % (T[~own, 2].mean(), T[own, 2].mean(), (T[~own & (T[:, 2] > 0), 3] <= 1).mean(), (T[own & (T[:, 2] > 0), 3] <= 1).mean()))
print("\nrule 'stable' (a prior group within %g mm of the same place of the nipple frame scoring at least as much): other women %.4f (%d of %d) | own prior %.3f (%d of %d)" % (temporal.TOL_T, T[~own, 5].mean(), T[~own, 5].sum(), (~own).sum(), T[own, 5].mean(), T[own, 5].sum(), own.sum()))
for lo, hi in ((-9, 0.6), (0.6, 1.5), (1.5, 3), (3, 99)):
    s = (T[:, 6] >= lo) & (T[:, 6] < hi)
    print('    single-image score in [%g, %g): other women %.4f (n %d) | own %.3f (n %d)' % (lo, hi, T[s & ~own, 5].mean(), (s & ~own).sum(), T[s & own, 5].mean() if (s & own).any() else 0, (s & own).sum()))
