"""E3 spacing, task 3 counts: reads /tmp/revE3/spacing/null.pkl (E3_spacing_null.py) and prints counts (not shares) of
sets with P1 > 0.5 and of sets passing the 5% test, for the operator's own anchors (dev, composites), and the dev
cross-table P1 > 0.5 vs 5% test.  python3 reviews/E3_spacing_nullcounts.py"""
import pickle, numpy as np
D = pickle.load(open('/tmp/revE3/spacing/null.pkl', 'rb')); R = D['R']
for c in ('fin3', 'fin2_minefree', 'fin2_fewmine'):
    q = [r for r in R if r[0] == c and r[2]]; p1 = np.array([r[3] for r in q]); t5 = np.array([r[4] for r in q], bool)
    print('%s: frames with a main group %d; P1 > 0.5 in %d; 5%% test passes in %d; both %d; P1 > 0.5 but test fails %d; test passes but P1 <= 0.5 %d; mean P1 %.3f; sum of P1 / 217 %.3f' % (
        c, len(q), (p1 > .5).sum(), t5.sum(), ((p1 > .5) & t5).sum(), ((p1 > .5) & ~t5).sum(), (t5 & (p1 <= .5)).sum(), p1.mean(), p1.sum() / 217))
allraw = [r for n, raw, pp in D['U'] for r in raw]; p = np.array([r[0] for r in allraw]); t = np.array([r[1] for r in allraw], bool)
print('uniform raw (17000 sets): P1 > 0.5 in %d (%.4f); 5%% test passes %d (%.4f); P1 at the cap (0.9975) in %d' % ((p > .5).sum(), (p > .5).mean(), t.sum(), t.mean(), (p > 0.997).sum()))
