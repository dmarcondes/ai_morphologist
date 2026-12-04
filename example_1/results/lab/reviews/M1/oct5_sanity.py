# Reviewer M, round 1. oct5_sanity.py: compares the grains of octaves 0-3 of two oct5_one.py outputs (same images):
#   python3 oct5_sanity.py A.pkl B.pkl [--cache]   (--cache: also compare A with /tmp/reviewM/cache tables)
# match key = (y, x, oct); reports matched / only-A / only-B and the max |diff| of W, T8, T15, T30 (and other columns) on
# matched grains, plus the crop origin geo['off'] and the breast grid shape.
import sys, pickle
import numpy as np
COLS4 = ['y', 'x', 'oct', 'W', 'dyn', 'T8', 'T15', 'T30', 'dskin', 'gray', 'cg', 'barea', 'bext', 'leak']


def cmp(oa, ob, ca, cb, tag):
    ka = {(round(r[ca['y']], 2), round(r[ca['x']], 2), int(r[ca['oct']])): i for i, r in enumerate(oa) if r[ca['oct']] <= 3}
    kb = {(round(r[cb['y']], 2), round(r[cb['x']], 2), int(r[cb['oct']])): i for i, r in enumerate(ob) if r[cb['oct']] <= 3}
    com = sorted(set(ka) & set(kb)); ia = np.array([ka[k] for k in com], int); ib = np.array([kb[k] for k in com], int)
    d = {c: float(np.abs(oa[ia, ca[c]]-ob[ib, cb[c]]).max()) if len(com) else 0.0 for c in COLS4}
    same = np.all([oa[ia, ca[c]] == ob[ib, cb[c]] for c in ('W', 'T8', 'T15', 'T30')], axis=0) if len(com) else np.zeros(0, bool)
    na = len(set(ka)-set(kb)); nb = len(set(kb)-set(ka))
    per = {k: (sum(1 for q in ka if q[2] == k), sum(1 for q in kb if q[2] == k), sum(1 for q in com if q[2] == k)) for k in range(4)}
    print(f'  {tag}: oct<=3 grains A {len(ka)} B {len(kb)} matched {len(com)} (W,T8,T15,T30 identical: {int(same.sum())}) '
          f'only A {na} only B {nb}; per octave (A, B, matched) {per}')
    print('    max |diff| on matched:', ' '.join(f'{c}={v:.3g}' for c, v in d.items() if v > 0) or 'none')
    if na or nb:
        sa = [oa[ka[k], ca['W']] for k in set(ka)-set(kb)]; sb = [ob[kb[k], cb['W']] for k in set(kb)-set(ka)]
        print(f'    unmatched W max: A {max(sa) if sa else "-"}  B {max(sb) if sb else "-"}')


A = pickle.load(open(sys.argv[1], 'rb')); B = pickle.load(open(sys.argv[2], 'rb'))
for key in A:
    a, b = A[key], B[key]; ca = {c: i for i, c in enumerate(a['COLS'])}; cb = {c: i for i, c in enumerate(b['COLS'])}
    print(key, 'off A', a['geo']['off'], 'off B', b['geo']['off'], 'grid A', a['geo']['d'].shape, 'grid B', b['geo']['d'].shape,
          'grains A', len(a['o']), 'B', len(b['o']), f"time A {a['time']:.0f}s B {b['time']:.0f}s",
          'oct4 grains B', int((b['o'][:, cb['oct']] == 4).sum()) if len(b['o']) else 0)
    cmp(a['o'], b['o'], ca, cb, 'A vs B')
    if '--cache' in sys.argv:
        c = pickle.load(open(f'/tmp/reviewM/cache/{key[0]}_{key[1]}.pkl', 'rb'))
        print('   cache: equal to A' if np.array_equal(c['o'], a['o']) else '   cache: DIFFERS from A')
