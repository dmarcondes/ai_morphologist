# E2 repro: independent evaluation, reproduction and determinism of operators/final (round 2)

All scripts are in `reviews/` and are run from the lab root with `python3 -I`. Scratch outputs are in `/tmp/revE2/`. Nothing in the lab was modified: `-B` and `PYTHONDONTWRITEBYTECODE=1` were used, and the mtimes of `operators/final/__pycache__` did not change.

## 1. Independent evaluator (`E2_repro_eval.py`, `E2_repro_bands.py`)

I wrote the evaluator from PROBLEM.md alone. An answer is a row with score >= threshold. A target box is the rectangle [y0,y1]x[x0,x1] on inclusive pixel indices, and a point finds it if the Euclidean distance from the point to that rectangle is at most 2. Matching is one-to-one. In the greedy variants the answers are taken in decreasing score, and each takes one free target it can find. PROBLEM.md does not say which target an answer takes when it could find several, so I ran these variants:

| variant (`E2_repro_eval.py`) | AP missed | AT missed | false | frames differing from `errors_by_frame.csv` |
|---|---|---|---|---|
| G_near: takes the nearest box by distance, ties broken by box centre (primary) | 91 | 62 | 138 | 0 / 217 |
| G_cent: takes the nearest box centre | 91 | 62 | 138 | 0 |
| G_first: takes the first listed box | 91 | 62 | 138 | 0 |
| MBM: maximum bipartite matching (scipy) | 91 | 62 | 138 | 0 |
| G_tol0: tolerance 0, point must be inside the box | 91 | 62 | 138 | 0 |
| G_half: boxes as pixel areas, +-0.5 px | 91 | 62 | 138 | 0 |

- All variants give 1748 answer points, 399 AP and 1364 AT. This equals `summary.json` (91 / 62 / 138). Every column of `errors_by_frame.csv` (ap_missed, at_missed, false_mines, answer_points, mines_ap, mines_at) matches on all 217 frames.
- **The matching rule makes no difference here.** No answer point can find more than one target, and no target can be found by more than one answer point (`E2_repro_bands.py`). Greedy and bipartite matching therefore cannot differ.
- **The 2 px tolerance never matters.** No answer point lies in the 0–2 px band outside a box (`E2_repro_bands.py`). Distances of points to the nearest box:

| distance to nearest box (px) | answer points (score >= 0) | all rows |
|---|---|---|
| 0 (inside) | 1610 | 2009 |
| (0,1] | 0 | 137 |
| (1,2] | 0 | 150 |
| (2,3] | 1 | 220 |
| (3,4] | 2 | 249 |
| (4,5] | 0 | 319 |
| (5,10] | 0 | 2280 |
| >10 | 135 | 157038 |

  The 1610 answers inside a box each find a distinct box: 1610 = 1763 − 91 − 62. The 138 false answers are all more than 2 px from every box: 3 lie at 2–4 px and 135 beyond 10 px. At other thresholds the band can matter, because 287 rows lie in it.
- **The lab's evaluator uses a different tolerance shape.** `work/lib/evalmines.py` uses a square tolerance (|dy|<=2 and |dx|<=2, so up to 2.83 px at the corners) rather than the Euclidean 2 px of PROBLEM.md. On these outputs it gives exactly the same triples at every threshold in the sweep below (`E2_repro_compare.py`), so the difference is harmless here.

## 2. Organiser run vs the lab's own runs (`E2_repro_compare.py`)

The lab's per-frame predictions are in `work/r2/runs/<run>/dev.npz`: key `<fid>` holds an (n,3) array [y, x, L] and `<fid>_thr` = 0. `full.pkl` holds `{fid: {y, x, L, ...}}`. They were written by `work/r2/pipe/final_run.py`, which calls `model.detect` directly rather than `operator.run`.

- **final_r2:** the full row lists are bit-identical (`np.array_equal`) to the organiser's `outputs/*.npz` on 217/217 frames. The answers and thresholds are also identical on 217/217, and the full.pkl [y,x,L] rows are identical on 217/217.
- **stage1:** same result, 217/217 on every check. `dev.npz` in stage1 and final_r2 is byte-identical (`cmp`). `full.pkl` differs only in non-row fields (e.g. `seconds`).
- The lab's `report.txt` triple (91/62/138; morning 21/44/67, noon 48/3/18, afternoon 22/15/53) agrees with mine.
- I could not reproduce the organiser's operator hash `946be32…`, because the hashing scheme is not stated. For reference, sha256 of operator.py is 2c38694…, of model.py is ac65c28…, and of their concatenation is f4584c8…. Because the outputs are bit-identical, the code that ran is functionally the code in `operators/final/`.

## 3. Determinism (`E2_repro_determinism.sh` → `E2_repro_runone.py`; `/tmp/revE2/determinism*.jsonl`)

Each frame ran in a fresh `python3 -I -B` process with OMP/OPENBLAS/MKL/NUMEXPR/NUMBA_NUM_THREADS=1, calling `operator.run(unit)` with unit = {'id':'unit', 'images':{rgb,lwir}, 'meta': frame.json}. Ten frames were used: morning f0005, f0040, f0070; noon f0100, f0130; afternoon f0164, f0191, f0196, f0200, f0217. Sessions by id are morning f0001–f0075, noon f0076–f0158, afternoon f0159–f0217.

| frame | session | rows | bit-identical to organiser (values, dtype, bytes) | time s (sequential) | CPU s | peak RSS MB | organiser time s / MB |
|---|---|---|---|---|---|---|---|
| f0005 | morning | 568 | yes | 2.00 | 2.00 | 327.7 | 3.1 / 328 |
| f0040 | morning | 745 | yes | 2.06 | 2.06 | 327.8 | 2.2 / 329 |
| f0070 | morning | 886 | yes | 2.06 | 2.06 | 327.9 | 2.6 / 329 |
| f0100 | noon | 729 | yes | 2.05 | 2.05 | 327.7 | 2.4 / 329 |
| f0130 | noon | 832 | yes | 2.05 | 2.05 | 327.7 | 3.6 / 329 |
| f0164 | afternoon | 844 | yes | 2.03 | 2.03 | 328.0 | 2.7 / 329 |
| f0191 | afternoon | 877 | yes | 2.95 | 2.95 | 327.6 | 3.3 / 328 |
| f0196 | afternoon | 968 | yes | 2.09 | 2.08 | 327.8 | 2.4 / 328 |
| f0200 | afternoon | 783 | yes | 3.79 | 3.79 | 327.8 | 2.5 / 329 |
| f0217 | afternoon | 603 | yes | 2.30 | 2.30 | 327.8 | 2.0 / 329 |

- The threshold was identical (0.0) on all 10 frames.
- A second pass ran in reverse order, 5 processes in parallel, each with a random PYTHONHASHSEED. It was also bit-identical on 10/10, with times of 2.3–4.3 s.
- Time includes the module import. Peak memory is about 328 MB, roughly 1/12 of the 4 GB limit, and the slowest frame took 3.8 s against the 60 s limit.

## 4. Per-session triple and threshold sweep (`E2_repro_eval.py`, organiser outputs)

Per session, at the operator's threshold of 0:

| session | frames | AP missed / AP | AT missed / AT | false / answers |
|---|---|---|---|---|
| morning | 75 | 21 / 47 | 44 / 579 | 67 / 628 |
| noon | 83 | 48 / 223 | 3 / 483 | 18 / 673 |
| afternoon | 59 | 22 / 129 | 15 / 302 | 53 / 447 |
| all | 217 | 91 / 399 | 62 / 1364 | 138 / 1748 |

Threshold sweep on the log-odds score, over all frames. The lab's square-tolerance evaluator gives the same values at every threshold (`E2_repro_compare.py`):

| threshold | AP missed | AT missed | false | answers |
|---|---|---|---|---|
| −2 | 32 | 37 | 935 | 2629 |
| −1 | 60 | 49 | 322 | 1976 |
| −0.5 | 77 | 53 | 212 | 1845 |
| 0 (operator's) | 91 | 62 | 138 | 1748 |
| 0.5 | 113 | 77 | 92 | 1665 |
| 1 | 130 | 94 | 63 | 1602 |
| 2 | 157 | 129 | 35 | 1512 |

No threshold comes close to zero on all three counts. The sweep trades misses against false answers monotonically.

## 5. No use of meta / id / data files (code reading; `E2_repro_noleak.py`, `/tmp/revE2/noleak.json`)

- **Static check.** `operator.run` reads only `unit['images']['rgb']` and `['lwir']`, and returns `model.PARAMS['threshold']` (0.0). `model.py` imports only numpy, scipy.fft and scipy.ndimage. Grep finds no open, load, os, sys, json, pickle, glob, `__file__`, random or seed in model.py, and no use of meta or id in either file. The only file access in operator.py is loading model.py by path.
- **Dynamic check on f0196.** An audit hook was installed after the images were loaded, and the operator was run three ways: with the true unit, with id='f0005' and meta changed to May/noon, and with a unit whose 'meta'/'id' raise on access. All three outputs are identical to each other and to the organiser's. No file under `data/` was opened. The only lab files opened were `operators/final/__pycache__/{model,operator}.cpython-314.pyc` and, by my script, the organiser output used for comparison.

## Bottom line

The organiser's 91 / 62 / 138 reproduces exactly, frame by frame, with an evaluator written independently from PROBLEM.md. It is robust to the open matching details (greedy vs bipartite, the 2 px tolerance, pixel-edge convention), because no answer is ambiguous or in the band. The organiser's outputs are bit-identical to the lab's own final_r2 and stage1 runs and to fresh single-thread runs. The operator uses only the two images.
