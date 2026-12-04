"""Reviewer E1: compare regenerated outputs in the lab copy (/tmp/revE_tables/work/tables) with the lab's originals.
Text files: identical or unified diff. cands_final3.pkl: array-by-array comparison. Also compares the objects of
error_table.py (model.detect) with the saved final run work/runs/final_r1d/pred.npz (operator.run)."""
import sys, os, pickle, difflib, numpy as np
C = '/tmp/revE_tables/work/tables'; O = '/lab/work/tables'
files = sys.argv[1:] or ['data_facts.txt', 'thermal_signs.txt', 'final_r1d_sweep.txt', 'errors_final3.tsv', 'targets_final3.tsv',
                         'recall_tables3.txt', 'calibration3.txt', 'error_catalogue_final3.tsv', 'error_catalogue_final_counts3.txt',
                         'reg_offset.txt', 'ring_check.txt', 'minefree.txt']
for f in files:
    if f.endswith('.pkl'): continue
    if not os.path.exists(os.path.join(C, f)): print('MISSING (not regenerated):', f); continue
    a = open(os.path.join(C, f)).read().splitlines(); b = open(os.path.join(O, f)).read().splitlines()
    if a == b: print('IDENTICAL', f, '(%d lines)' % len(a))
    else:
        d = list(difflib.unified_diff(b, a, 'lab/' + f, 'regen/' + f, lineterm='', n=0))
        print('DIFFERS', f, '(%d diff lines)' % len(d)); print('\n'.join(d[:80]))
pk = os.path.join(C, 'cands_final3.pkl')
if os.path.exists(pk):
    A = pickle.load(open(pk, 'rb')); B = pickle.load(open(os.path.join(O, 'cands_final3.pkl'), 'rb'))
    bad = []
    for f in sorted(B):
        for k in B[f]:
            x, y = np.asarray(A[f][k]), np.asarray(B[f][k])
            if x.shape != y.shape or not np.allclose(x, y, rtol=0, atol=1e-9, equal_nan=True): bad.append((f, k, x.shape, y.shape))
    print('cands_final3.pkl: frames %d/%d, arrays differing: %d %s' % (len(A), len(B), len(bad), bad[:10]))
    P = np.load('/lab/work/runs/final_r1d/pred.npz')
    diff = [f for f in sorted(A) if not (A[f]['ob'][:, :3].shape == P[f].shape and np.allclose(A[f]['ob'][:, :3], P[f]))]
    print('objects of error_table (model.detect) vs work/runs/final_r1d/pred.npz (operator.run): frames differing %d %s' % (len(diff), diff[:10]))
