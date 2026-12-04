"""Paired comparison of two runs of s10 on the training frames: for each kind of error separately, the difference B - A of the
totals and its standard error by a block bootstrap (blocks of 10 consecutive frames inside a session, 2000 resamples, fixed seed).
usage: s11_compare.py <run A> <run B>"""
import numpy as np, csv, sys
A, B = [list(csv.DictReader(open(d + '/errors.csv'))) for d in sys.argv[1:3]]
assert [r['frame'] for r in A] == [r['frame'] for r in B]
K = ['ap_missed', 'at_missed', 'false']; a = np.array([[int(r[k]) for k in K] for r in A]); b = np.array([[int(r[k]) for k in K] for r in B]); d = b - a
tod = np.array([r['tod'] for r in A]); blocks = []
for s in ('morning', 'noon', 'afternoon'):
    idx = np.nonzero(tod == s)[0]; blocks += [idx[i:i + 10] for i in range(0, len(idx), 10)]
rng = np.random.default_rng(0); nb = len(blocks); tot = np.zeros((2000, 3))
for i in range(2000):
    pick = rng.integers(0, nb, nb); tot[i] = sum(d[blocks[j]].sum(0) for j in pick)
se = tot.std(0)
print('A: %d | %d | %d    B: %d | %d | %d   (AP not found | AT not found | answer points that found no mine)' % (*a.sum(0), *b.sum(0)))
print('B - A: AP %+d +- %.1f | AT %+d +- %.1f | false %+d +- %.1f ; frames whose errors differ: %d' % (d.sum(0)[0], se[0], d.sum(0)[1], se[1], d.sum(0)[2], se[2], (d != 0).any(1).sum()))
