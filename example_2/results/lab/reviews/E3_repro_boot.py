"""E3 item 6b: independent paired block bootstrap of round 3 - round 2 from the ORGANISER's outputs, with the own
greedy evaluator (reviews/E3_repro_lib.py). Blocks: ten consecutive frames within a session (last block shorter),
resampled with replacement within each session, both rounds on the same draws.
(a) at the operator's threshold: difference of AP, AT, no-box and their sum;
(b) misses (AP+AT) at 138 answers on no box: each round thresholded, inside every draw, to 138 answers on no box
    (linear interpolation along a fine threshold grid, as lab.py does on its coarser grid; and a step reading: the
    lowest grid threshold with at most 138 answers on no box).
Greedy matching by decreasing score is prefix-stable, so one pass per frame gives the counts at every threshold."""
import os, importlib.util
import numpy as np
sp = importlib.util.spec_from_file_location('e3lib', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'E3_repro_lib.py'))
L = importlib.util.module_from_spec(sp); sp.loader.exec_module(L)
FIDS = L.FIDS
S = np.array([L.SESS.index(L.session_by_id(f)) for f in FIDS])
GRID = np.round(np.arange(8.0, -4.0 - 1e-9, -0.01), 4)


def curves(rnd):
    """per frame, per grid threshold: AP missed, AT missed, no box"""
    M = np.zeros((217, len(GRID), 3))
    E0 = np.zeros((217, 3), int)
    for i, f in enumerate(FIDS):
        m, t = L.organiser(rnd, f); b, c = L.target(f); isap = np.array([x.startswith('ap') for x in c], bool)
        a, _ = L.greedy(m, b)                       # all rows, decreasing score
        s = m[:, 2]
        for j, g in enumerate(GRID):
            k = s >= g; tk = np.zeros(len(b), bool); tk[a[k & (a >= 0)]] = True
            M[i, j] = [(isap & ~tk).sum(), (~isap & ~tk).sum(), (k & (a < 0)).sum()]
        k = s >= t; tk = np.zeros(len(b), bool); tk[a[k & (a >= 0)]] = True
        E0[i] = [(isap & ~tk).sum(), (~isap & ~tk).sum(), (k & (a < 0)).sum()]
    return M, E0


def at138(tot, fa=138):
    """tot: (grid, 3) totals. returns (interpolated misses, step misses)"""
    fa_ = tot[:, 2]; mi = tot[:, 0] + tot[:, 1]          # fa_ non-decreasing as the grid descends
    interp = float(np.interp(fa, fa_, mi))
    ok = np.nonzero(fa_ <= fa)[0]; step = float(mi[ok[-1]])
    return interp, step


M3, E3 = curves('round_3'); M2, E2 = curves('round_2')
print('check at the operator threshold: round 3 %s, round 2 %s' % ('/'.join(map(str, E3.sum(0))), '/'.join(map(str, E2.sum(0)))))
for name, M in [('round 3', M3), ('round 2', M2)]:
    tot = M.sum(0); i0 = int(np.nonzero(GRID == 0)[0][0])
    ok = np.nonzero(tot[:, 2] <= 138)[0][-1]
    print('%s: grid t=0 -> %d/%d/%d ; at 138 answers on no box: misses interp %.1f, step %.0f (grid t=%.2f: %d/%d/%d)' % (
        (name,) + tuple(tot[i0].astype(int)) + at138(tot) + (GRID[ok],) + tuple(tot[ok].astype(int))))

blocks = []
for s in range(3):
    idx = np.nonzero(S == s)[0]; blocks.append([idx[j:j + 10] for j in range(0, len(idx), 10)])
print('blocks per session:', [len(b) for b in blocks], 'last block sizes:', [len(b[-1]) for b in blocks])
D = (E3 - E2).astype(float); D = np.column_stack([D.sum(1), D])
print('difference r3 - r2 at the threshold: sum %+d ; AP %+d AT %+d no box %+d ; by session %s' % (
    (int(D[:, 0].sum()),) + tuple(int(x) for x in D[:, 1:].sum(0)) + (' / '.join('%+d' % int(D[S == s, 0].sum()) for s in range(3)),)))
d138 = at138(M3.sum(0))[0] - at138(M2.sum(0))[0]; d138s = at138(M3.sum(0))[1] - at138(M2.sum(0))[1]
print('difference of misses at 138 answers on no box (point): interp %+.1f, step %+.0f' % (d138, d138s))
for seed, B in [(1, 10000), (2, 10000), (20261128, 2000)]:
    rng = np.random.default_rng(seed)
    out = np.zeros((B, 4)); ses = np.zeros((B, 3)); mi = np.zeros((B, 2))
    for b in range(B):
        w = np.zeros(217)
        for s in range(3):
            for k in rng.integers(0, len(blocks[s]), len(blocks[s])): w[blocks[s][k]] += 1
        x = w @ D; out[b] = x
        for s in range(3): ses[b, s] = (w * (S == s)) @ D[:, 0]
        a3 = at138(np.tensordot(w, M3, 1)); a2 = at138(np.tensordot(w, M2, 1))
        mi[b] = [a3[0] - a2[0], a3[1] - a2[1]]
    print('seed %d, B=%d: sd at threshold: sum %.1f ; AP %.1f AT %.1f no box %.1f ; by session %s ; misses at 138: interp sd %.1f (share < 0: %.2f), step sd %.1f' % (
        seed, B, *out.std(0), ' / '.join('%.1f' % x for x in ses.std(0)), mi[:, 0].std(), (mi[:, 0] < 0).mean(), mi[:, 1].std()))
# naive frame bootstrap for contrast (frames independent, within session)
rng = np.random.default_rng(3); B = 10000; out = np.zeros(B)
for b in range(B):
    out[b] = sum(D[rng.choice(np.nonzero(S == s)[0], (S == s).sum()), 0].sum() for s in range(3))
print('for contrast, frame-level (not block) bootstrap sd of the sum at the threshold: %.1f' % out.std())
