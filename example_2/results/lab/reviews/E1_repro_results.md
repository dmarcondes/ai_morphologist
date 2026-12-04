# E1 reproduction results (evidence referee)

Scripts (all in `reviews/`): `E1_repro_compare.py` (tasks 1, 2, 5; output `/tmp/revE_repro/compare.json`),
`E1_repro_margins.py` (tolerance / threshold margins), `E1_repro_runone.py` + `E1_repro_runall.sh` (tasks 3, 4; output
`/tmp/revE_repro/runs.jsonl`, `time.log`, `out_*.npz`), `E1_repro_lw128diag.py` (diagnosis of the constant-lwir case).
All Python run with `-I`; the operator was loaded by path with importlib, and `operators/final` was never put on sys.path.

## 1. Organiser outputs vs the lab's run `work/runs/final_r1d`

`final_r1d/pred.npz` holds 434 keys: `fNNNN` ((n,3) array [y,x,score]) and `fNNNN_thr`. `summary.txt` is the lab's
per-session and per-frame error table.

| check (217 frames) | result |
|---|---|
| threshold | 0.0 in both, on every frame |
| answer points (score >= thr): same count, positions and scores to 1e-6 | 217/217 identical (1,531 points in both) |
| full outputs (all rows, including those below the threshold): same shape and values to 1e-6 | 217/217 identical |
| bit-exact equality (`np.array_equal`) of full outputs | 217/217 |

No frame differs.

## 2. Independent evaluation (my evaluator, written from PROBLEM.md)

The evaluator uses the Euclidean point-to-rectangle distance (<= 2 px), a one-to-one match, points served in decreasing
score, and the nearest box centre among the free targets a point can find. Sessions taken from `frame.json` `time_of_day`
agree with the id ranges on all 217 frames (f0001-75 morning, f0076-158 noon, f0159-217 afternoon).

| session | frames | AP missed | AT missed | false alarms | (sum) |
|---|---|---|---|---|---|
| morning | 75 | 23 / 47 | 91 / 579 | 24 | 138 |
| noon | 83 | 82 / 223 | 9 / 483 | 7 | 98 |
| afternoon | 59 | 44 / 129 | 28 / 302 | 14 | 86 |
| **all** | **217** | **149 / 399** | **128 / 1,364** | **45** | **322** |

| evaluation variant | totals (AP / AT / FA) | frames that differ from mine |
|---|---|---|
| mine, greedy, Euclidean tol 2 | 149 / 128 / 45 | - |
| mine, greedy, box enlarged by 0.5 px (pixel-extent reading of "inclusive") | 149 / 128 / 45 | 0 |
| maximum-cardinality bipartite matching (scipy) | 149 / 128 / 45 | 0 |
| lab `work/lib/evalmines.py` (square tolerance) | 149 / 128 / 45 | 0 |
| organiser `errors_by_frame.csv` | 149 / 128 / 45 | 0 |
| organiser `summary.json` | 149 / 128 / 45, 1,531 answer points, no crashes | - |
| FINAL_REPORT.md §5.1 table | identical to the session table above, cell by cell | - |

The per-frame counts of AP and AT mines and of answer points also match the organiser CSV on every frame. Organiser CSV:
crash=False and answered=True on every frame.

The counts do not depend on how the rules are read here, because the answers sit far from the decision boundaries
(`E1_repro_margins.py`). Of the 1,531 answer points, 1,486 are strictly inside a box and none lies in the 0-2 px band
around a box, so the Euclidean and square tolerances cannot differ. None can find more than one box, so greedy order and
tie-breaks do not matter. The 45 unmatched points are all more than 3 px from every box (one lies within 5 px). The
lowest answer score is 0.0072, and 29 kept rows and 43 dropped rows have |score| < 0.5, so the count is somewhat
sensitive to the threshold but not to numerical noise at 1e-6.

## 3. Determinism, time, memory (fresh process per frame, OMP/OPENBLAS/MKL/NUMBA_NUM_THREADS=1)

| frame | session | rows | answers | equal to organiser (1e-6) | bit-exact | run() s | wall s (process) | peak RSS MB (getrusage) |
|---|---|---|---|---|---|---|---|---|
| f0005 | morning | 546 | 4 | yes | yes | 3.00 | 3.36 | 329 |
| f0030 | morning | 573 | 10 | yes | yes | 3.13 | 3.36 | 329 |
| f0070 | morning | 818 | 8 | yes | yes | 2.45 | 2.68 | 329 |
| f0100 | noon | 624 | 9 | yes | yes | 3.16 | 3.41 | 329 |
| f0141 | noon | 605 | 10 | yes | yes | 2.82 | 3.07 | 329 |
| f0160 | afternoon | 567 | 6 | yes | yes | 2.74 | 3.10 | 329 |
| f0190 | afternoon | 944 | 9 | yes | yes | 5.83 | 6.23 | 329 |
| f0215 | afternoon | 692 | 5 | yes | yes | 4.32 | 4.71 | 328 |
| f0019 | morning | 589 | 9 | yes | yes | 4.86 | 5.36 | 329 |

Every output is bit-identical to the organiser's. Time is 2.5-5.8 s per frame and peak memory about 330 MB, far inside
the 1 min / 4 GB limits and consistent with the organiser's figures (longest 4.6 s, 330 MB). Note: FINAL_REPORT §5.1 says
"1.6-1.9 s per frame", which is lower than both this run and the lab's own `final_r1d/summary.txt` (1.7-5.4 s). The
discrepancy is minor and the timings probably depend on machine load.

## 4. Degenerate inputs (one run each, same settings)

| input | crash | rows | answers >= thr | max score | run() s | peak MB | remark |
|---|---|---|---|---|---|---|---|
| rgb and lwir all zeros | no | 30 | 0 | -2.95 | 4.46 | 330 | silent, as the report says |
| uniform white noise uint8 (both, seed 12345) | no | 638 | 0 | -3.37 | 4.87 | 329 | silent, as the report says |
| f0019, lwir -> grey (each channel = channel mean) | no | 636 | 8 | 22.9 | 5.76 | 333 | vs real: 9 answers; errors AP 1 / AT 1 / FA 0 (real: 1 / 0 / 0) |
| f0019, lwir all 128 | no | 588 | **15** | **4.6e6** | 5.18 | 331 | **failure: errors AP 1 / AT 9 / FA 15 (all 15 answers false, every AT lost)** |

The constant-lwir case is a robustness defect. With a flat thermal image the thermal statistic `Th` is made of tied
values. In `BandLaw.__init__` (`operators/final/model.py`), the tail-fit scale `max((v[k0]-v[k1])/log(k1/k0), 1e-6)`
collapses to 8.9e-4 (band 1) and to the 1e-6 floor (band 3). The thermal evidence `(z - v[k0])/scale` then reaches about
1e6 nats at spurious peaks, which lie along the lines y=186 and x=230 and look like boundary or FFT artefacts. Those
peaks outrank the real mines and absorb them in `objects()`. This is confirmed with `E1_repro_lw128diag.py`. A frozen,
saturated or near-uniform thermal frame on the test would therefore produce confident false alarms and suppress true
detections, instead of falling back to visible-only evidence. The all-zero frame escapes because the visible statistic is
also flat.

## 5. Data access and truncation

- `operators/final/operator.py` imports `os, sys, importlib.util, numpy`, and its only file access is loading `model.py`
  by path from its own directory. `model.py` imports only `numpy`, `scipy.fft` and `scipy.ndimage`. A grep for
  `open(`, `np.load`, `fromfile`, `loadtxt`, `pickle`, `json`, `glob`, `listdir`, `os.`, `environ`, `data/`,
  `frame_target`, `boxes`, `classes`, `target`, `subprocess` and `socket` finds nothing else. The operator also does not
  use `unit['meta']` or `unit['id']`.
- Truncation `[:5000]`: `model.objects()` creates objects in decreasing posterior order (`np.argsort(-lo)`), and the
  `isfinite` filter keeps that order. All 217 organiser outputs are sorted by score descending (verified) and finite.
  At most 975 rows are returned per frame (minimum 514), and at most 14 rows per frame are above the threshold. The
  truncation keeps the top 5,000 scores, so it can drop an above-threshold point only if more than 5,000 objects scored
  >= 0. That never comes close to happening on the dev frames. On the constant-lwir input it is also far away (15).
