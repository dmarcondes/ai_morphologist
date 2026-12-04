"""E3 item 6c: where does the lab's '+0.8 misses at 138 answers on no box' come from? Misses at 138 answers on no
box, on the organiser outputs, with lab.py's coarse grid (8..3 by 1, then 2.5..-2.5 by 0.2, linear interpolation)
and with a fine grid (0.01) and the exact step reading."""
import os, importlib.util
import numpy as np
sp = importlib.util.spec_from_file_location('e3lib', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'E3_repro_lib.py'))
L = importlib.util.module_from_spec(sp); sp.loader.exec_module(L)
LABGRID = np.concatenate([np.linspace(8, 3, 6), np.linspace(2.5, -2.5, 26)])
FINE = np.round(np.arange(8.0, -4.0 - 1e-9, -0.01), 4)


def totals(rnd, grid):
    T = np.zeros((len(grid), 2))
    for f in L.FIDS:
        m, t = L.organiser(rnd, f); b, c = L.target(f); a, _ = L.greedy(m, b); s = m[:, 2]
        for j, g in enumerate(grid):
            k = s >= g; tk = np.zeros(len(b), bool); tk[a[k & (a >= 0)]] = True
            T[j] += [(~tk).sum(), (k & (a < 0)).sum()]
    return T


out = {}
for rnd in ['round_3', 'round_2']:
    Tl = totals(rnd, LABGRID); Tf = totals(rnd, FINE)
    il = float(np.interp(138, Tl[:, 1], Tl[:, 0])); jf = float(np.interp(138, Tf[:, 1], Tf[:, 0])); st = float(Tf[np.nonzero(Tf[:, 1] <= 138)[0][-1], 0])
    k = np.searchsorted(-LABGRID, 0.0)
    print('%s: lab grid points around 138: %s ; misses at 138: lab-grid interp %.2f, fine interp %.2f, exact step %.0f' % (
        rnd, ', '.join('t=%.1f fa=%d miss=%d' % (LABGRID[j], Tl[j, 1], Tl[j, 0]) for j in range(k - 2, k + 3)), il, jf, st))
    out[rnd] = (il, jf, st)
print('difference r3 - r2: lab grid %+.2f ; fine grid %+.2f ; step %+.0f' % tuple(out['round_3'][i] - out['round_2'][i] for i in range(3)))
