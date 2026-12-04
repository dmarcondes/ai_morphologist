"""Compare two directories of outputs image by image: answer regions (centroid, score) and calcification answers.

    python3 compare_runs.py <out_a> <out_b>

Prints the images whose answer differs and, at the end, whether the two runs are identical (same label images, same
region scores to 1e-9, same mc rows to 1e-9)."""
import sys, os, glob
import numpy as np


def main():
    a, b = sys.argv[1], sys.argv[2]; ndiff = 0; n = 0
    for fa in sorted(glob.glob(os.path.join(a, 'w*', '*.npz'))):
        rel = os.path.relpath(fa, a); fb = os.path.join(b, rel); n += 1
        if not os.path.exists(fb): print('missing in b:', rel); ndiff += 1; continue
        za, zb = np.load(fa), np.load(fb); why = []
        if za['region_scores'].shape != zb['region_scores'].shape or not np.allclose(za['region_scores'], zb['region_scores'], atol=1e-9):
            why.append(f"scores {np.round(za['region_scores'], 2)} -> {np.round(zb['region_scores'], 2)}")
        elif not np.array_equal(za['region_labels'], zb['region_labels']): why.append('labels')
        if za['mc'].shape != zb['mc'].shape or not np.allclose(za['mc'], zb['mc'], atol=1e-9):
            why.append(f"mc {za['mc'].shape[0]} rows, {int((za['mc'][:, 2] >= za['mc_threshold']).sum()) if len(za['mc']) else 0} answers -> "
                       f"{zb['mc'].shape[0]} rows, {int((zb['mc'][:, 2] >= zb['mc_threshold']).sum()) if len(zb['mc']) else 0} answers")
        if why: ndiff += 1; print(rel, '; '.join(why))
    print(f'{n} images compared, {ndiff} differ', '-> IDENTICAL' if ndiff == 0 else '')


if __name__ == '__main__':
    main()
