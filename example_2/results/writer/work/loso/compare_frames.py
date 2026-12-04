"""Per-frame held-out errors: delivered operator with the fold overrides (lab_heldout_<S>/errors.csv) against the lab's
staged held-out run lab/work/r3/runs/loso_final5/full.pkl (written by loso.py:23), counted with the lab's lab.errors.
  python3 -B compare_frames.py"""
import os, sys, csv, pickle, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, 'code')); import lab
R = pickle.load(open(os.path.join(lab.ROOT, 'work/r3/runs/loso_final5/full.pkl'), 'rb')); E = lab.errors(R)
for si, S in enumerate(lab.SE):
    f = os.path.join(HERE, 'lab_heldout_%s' % S, 'errors.csv')
    if not os.path.exists(f): continue
    D = {r['frame']: (int(r['ap_missed']), int(r['at_missed']), int(r['false'])) for r in csv.DictReader(open(f)) if r['tod'] == S}
    m = lab.SIDX == si; tl = E[m].sum(0); td = np.sum([D[x] for x in D], 0)
    print('%s: lab staged run (loso_final5) %d/%d/%d | delivered operator %d/%d/%d | frames %d' % ((S,) + tuple(tl) + tuple(td) + (len(D),)))
    for i, x in enumerate(lab.FIDS):
        if m[i] and tuple(E[i]) != D[x]: print('   %s staged %s delivered %s' % (x, tuple(E[i]), D[x]))
