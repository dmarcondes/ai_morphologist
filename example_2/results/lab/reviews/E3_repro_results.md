# E3 repro: reproducing the delivered operator's counts

Every number below was printed by the script named next to it. All scripts are in `reviews/` and were run from `/tmp/revE3/repro` with `python3 -B -I`. Their outputs are in `/tmp/revE3/repro/*.txt`. Nothing under work/, operators/, data/, reports/ or organiser_runs/ was modified: `E3_repro_determinism.py` hashes operators/final before and after the runs (unchanged, no `__pycache__`), and `lab.py cmp` was run from a byte-identical copy in /tmp.

## Discrepancies first

1. **The report's "+0.8 ± 10.0 misses at equal answers on no box" has the wrong sign.** The cause is a coarse grid, not the operators. `lab.py` interpolates linearly on a grid with 0.2 steps near 0. On that grid, round 3 at 138 answers on no box gives 153.85 misses and round 2 gives 153.09, so the difference is +0.76. On a 0.01 grid it is −1.50 (151.50 vs 153.00). Read exactly as a step function it is −1 (152 vs 153), and that is what the report itself says in §6.2: "90 / 62 (round 2: 91 / 62)". (`E3_repro_boot_grid.py`, `E3_repro_boot.py`.) Both values are well inside one sd, so the verdict "indistinguishable" stands.
2. **`final5` is not bit-identical to the delivered operator.** It has the same (y,x) rows in all 217 frames, but scores differ by up to 0.0338. Because of near-ties in the tail, only 25 of 217 frames have the rows in the same order. No row crosses the threshold, and the answer sets and the counts are identical in every frame. `final_r3` is bit-identical. (`E3_repro_identity.py`)
3. **Run time.** The report says 1.8 s per frame (at most 2.1 s, 0.37 GB) when run alone. The organiser's logs show a median of 3.0 s and a maximum of 4.6 s (f0092), with peak memory 363 MB. My runs on the shared, heavily loaded machine took 6.1–9.7 s for run() and 362 MB. All of these are far below the 60 s / 4 GB limits. (`E3_repro_logs.py`, `E3_repro_determinism.py`)
4. **Operator hash not checked.** I could not reproduce the organiser's operator hash `f7348fdd…` with any obvious hashing scheme. The outputs are bit-identical (item 7), so this only matters for provenance.

No other discrepancy was found. Every count in items 2–5 matches the organiser and the report exactly.

## 1. Bit-identity (`E3_repro_identity.py`)
- `work/r3/runs/final_r3/dev.npz` holds only 73 frames (every third frame, f0001…f0217): 73/73 are bit-identical to `organiser_runs/round_3/outputs`, thresholds included.
- `final_r3/full.pkl` (columns y, x, L) holds 217 frames: 217/217 are bit-identical.
- `final5/dev.npz` and `final5/full.pkl`: 0/217 are bit-identical. Details:
  - 217/217 frames have identical (y,x) sets.
  - Maximum |score difference| is 0.0338.
  - 0 rows cross the threshold, and 0 frames have a different answer set.
  - 25 frames have the same row order; 0 frames differ in the order of their answer rows.
  - All thresholds are 0.0.
- Round 2: the organiser outputs are bit-identical to `work/r2/runs/final_r2/full.pkl` and `dev.npz` (217/217). This is the round-2 run that `lab.py cmp r2:final_r2` uses.

## 2. Own evaluator (`E3_repro_lib.py`, `E3_repro_eval.py`)
I wrote the evaluator from PROBLEM.md alone. A point finds a box if it is within 2 px Euclidean of the inclusive box. Matching is one-to-one.

All variants give **90 / 61 / 142** with 1754 answer points, equal to `summary.json`. Every one of the 217 frames matches `errors_by_frame.csv` on all six columns (ap_missed, at_missed, false_mines, answer_points, mines_ap, mines_at). The variants are:
- greedy by score, ties to the nearest centre;
- greedy by score, ties to the nearest box edge;
- greedy with the square ±2 tolerance;
- maximum bipartite matching, preferring AP boxes;
- maximum bipartite matching, preferring AT boxes;
- maximum matching with the square tolerance.

Greedy and maximum matching differ in 0 frames. `work/lib/evalmines.py` (loaded by path, for comparison only) also gives 90/61/142 and differs from my evaluator in 0 frames.

**Does the tolerance reading matter?** No:
- Among answer points at the threshold, 0 point-box pairs are findable under the square ±2 but not under Euclidean 2 px. Over all output rows at any score there are 33 such pairs (33 in round 2 as well).
- Without the 2 px margin (inside the box only) the count is still 90/61/142, and with 1 px it is 90/61/142. Every answer point that finds a box lies inside it.
- At all 8 thresholds of §6.2, evalmines, the square reading and maximum matching give the same triples as my greedy.

## 3. Sessions, recall, empty frames (`E3_repro_eval.py`)
- `frame.json` `time_of_day` agrees with the id ranges in all 217 frames: morning 75, noon 83, afternoon 59, all January.
- Final per session: morning **19/42/64**, noon **50/2/29**, afternoon **21/17/49**. This matches the report.
- Recall by class matches the report (0.98 / 0.83 / 0.81 / 0.69):

  | class | found / boxes | recall |
  |---|---|---|
  | AT plastic | 1151/1180 | 0.975 |
  | AT metal | 152/184 | 0.826 |
  | AP plastic | 224/276 | 0.812 |
  | AP metal | 85/123 | 0.691 |

- Frames with no answer at the threshold: 3, all afternoon, as in the report.

  | frame | boxes | rows in output | max score |
  |---|---|---|---|
  | f0164 | 2 (both ap_metal) | 711 | −0.587 |
  | f0191 | 2 (both at_plastic) | 742 | −7.719 |
  | f0195 | 3 (all at_plastic) | 705 | −9.079 |

- No frame is without boxes.

## 4. Threshold table §6.2 (`E3_repro_eval.py`)
Columns are AP missed / AT missed / on no box / sum. Every row matches the report exactly:

| log-odds | AP | AT | no box | sum |
|---|---|---|---|---|
| +3 | 163 | 138 | 22 | 323 |
| +2 | 141 | 116 | 34 | 291 |
| +1.5 | 129 | 100 | 52 | 281 |
| +1 | 119 | 90 | 70 | 279 |
| +0.5 | 107 | 75 | 93 | 275 |
| 0 | 90 | 61 | 142 | 293 |
| −0.5 | 66 | 53 | 229 | 348 |
| −1 | 54 | 46 | 360 | 460 |

**Account file** `work/r3/tables/account_final_r3_answers.tsv`:
- It has 142 rows, and my evaluator finds 142 false answers at threshold 0.
- The two sets are exactly the same by (frame, y, x): 0 rows only in the account, 0 only in mine, 0 duplicates. The largest score difference on matched rows is 0.0005 (rounding in the TSV).
- Categories:
  - mine without box: 72 in total (a_unboxed_lt5 26, a_unboxed_ge5 38, a_probable 8);
  - no site (b_no_site): 66;
  - unregistered (c_unregistered): 4.

  This gives **72/66/4**, as in the report.
- By session: morning 64, noon 29, afternoon 49.
- I did not check the category splits at the other thresholds: the file only covers threshold 0.

## 5. Round 2 (`E3_repro_eval.py`)
- All evaluator variants and evalmines give **91 / 62 / 138** with 1748 answer points. 0 frames differ from `round_2/errors_by_frame.csv`.
- Per session: 21/44/67, 48/3/18, 22/15/53. Recall by class: 0.974, 0.832, 0.819, 0.667. Both match the report.
- Round 2 has no frame without an answer.
- `ERRORS_VS_round_2.csv`: 0 mismatching entries, including the `changed` flag.
- Round 3 vs round 2:
  - 103 frames change their triple (AP in 21 frames, AT in 15, no box in 87).
  - Net change: AP −1, AT −1, no box +4. Sum of absolute per-frame changes: AP 25, AT 17, no box 96.
  - By session (sum of the three): morning −7, noon +12, afternoon −3.

## 6. Bootstrap
**The lab's own command** (`E3_repro_labcmp.py`): `lab.py cmp r2:final_r2 final_r3`, run from a byte-identical copy with output sent to /tmp. Its output is identical to `work/r3/tables/cmp_r2_final_r2__final_r3.txt`:

| difference | value ± sd |
|---|---|
| sum at the threshold | **+2 ± 12.8** |
| AP | −1 ± 6.3 |
| AT | −1 ± 4.7 |
| no box | +4 ± 11.1 |
| morning / noon / afternoon | −7 ± 9.4 / +12 ± 7.3 / −3 ± 5.4 |
| misses at 138 answers on no box | **+0.8 ± 10.0** (share of draws below 0: 0.53) |

**Independent reproduction** (`E3_repro_boot.py`): from the organiser outputs, with my evaluator, paired blocks of 10 consecutive frames within each session (8/9/6 blocks).
- Point differences: +2; AP −1, AT −1, no box +4; by session −7 / +12 / −3.
- sd over three seeds: sum **12.9–13.0**; AP 6.3–6.4; AT 4.6–4.7; no box 11.1–11.3; sessions 9.3–9.4 / 7.1–7.3 / 5.4.
- Misses at 138 answers on no box: point difference **−1.5** (interpolated on a 0.01 grid) or **−1** (step reading), sd **10.6–10.7**, share of draws below 0 0.47–0.50.
- A frame-level (not block) bootstrap gives sd 13.0.
- The matched-point sign discrepancy is explained under Discrepancies (1).

## 7. Determinism and no-leak (`E3_repro_determinism.py`, `E3_repro_runone.py`)
- Frames: f0010, f0040, f0070, f0100, f0130, f0164, f0180, f0210.
- Each frame ran in 3 fresh processes (true meta twice, poisoned meta once), with OMP, OPENBLAS, MKL and NUMBA threads set to 1, at most 3 at a time. The operator was loaded by path, and its directory was never on sys.path.
- The poisoned meta is an empty dict subclass whose `__getitem__`, `get`, `keys`, `items`, `values`, `__iter__`, `__contains__`, `__len__`, `copy`, `pop`, `setdefault` and `__eq__` all raise and record the access.
- **All 24 runs are bit-identical to the organiser's outputs**, rows and threshold. f0164 is still empty.
- The only access recorded is `unit['images']`: meta was never touched and `unit['id']` was never read. This holds even though operator.py catches exceptions, because a caught exception would have produced an empty answer, and none did.
- Cost: run() took median 7.18 s and at most 9.66 s; import took at most 0.83 s; peak RSS was 361–362 MB. The machine was loaded by about 12 other reviewer processes at the time.
- Static grep of operators/final:
  - imports are numpy, scipy.fft and scipy.ndimage (model.py), plus os, sys and importlib.util (operator.py);
  - the only file access is loading model.py by path through `__file__`;
  - no open, load, save, pickle, json, network, subprocess or environ;
  - `meta` appears only in a docstring ("unit['meta'] is not used"), and `unit` is used only for `unit['images']`.

## 8. Organiser logs (`E3_repro_logs.py`)
- Round 3: 217 JSON logs, 0 crashes, no other flags.
  - Time: maximum 4.6 s (f0092), median 3.0 s.
  - CPU: maximum 4.7 s; CPU/wall at most 1.08, consistent with a single thread.
  - Peak memory: maximum 363 MB (f0015), median 362 MB.
  - All 217 `.log` files are empty: no Traceback, Error or Warning.
- Round 2: 0 crashes; time maximum 3.7 s, median 2.9 s; memory maximum 329 MB.
