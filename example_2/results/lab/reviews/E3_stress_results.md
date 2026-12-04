# E3 stress: re-run of four §6.4 rows and the implant row "thermal, AT size"

Helper of reviewer E. Scripts: `reviews/E3_stress_run.py` (runner), `reviews/E3_stress_eval.py` (evaluator written from
PROBLEM.md + analysis of therm_q16), `reviews/E3_stress_implants.py` (implant scoring). Raw outputs in /tmp/revE3/stress/
(`out/*.pkl`, `out/run.log`, `eval.txt`, `implants.txt`). Every number below is printed in `eval.txt`, `implants.txt` or `out/run.log`.

## How
- **Operator.** `operators/final/operator.py`, loaded by path with importlib and called as `run(unit)` (`id = "unit"`), in 3
  single-threaded worker processes, with bytecode writing off. The md5 of `operator.py` and `model.py` did not change
  during the run, and no `__pycache__` was written in `operators/final/`.
- **Transforms.** I used verbatim copies of the lab's code in /tmp/revE3/stress/lab/: `work/r2/tests/testsets.py` with
  `palette_curves.npz` (md5 identical), `work/r3/tests/instruments.py`, `work/r2/layout/layout_tools.py` with `layouts.pkl`. Only the
  data and module paths were patched; the diff is three lines. I read the transforms to map each report row to its set:
  - row (1) is `therm_q16`: t is the arc length on the session palette, quantised to 16 equal levels and re-coloured with the
    colour at each level's centre;
  - row (2) is `vis_jpeg`: Pillow JPEG at quality 40;
  - row (3) is `cam_20_0`: a 20% warm blob, then plateau equalisation of 4096 bins with plateau 4 × the mean count,
    lin = 0, a detail filter, and 8-bit grey;
  - row (4) is `vis_green`: the affine recolouring towards green, then rounding and clipping;
  - the implant row is `imp_th_0` plus `imp_th_at_{+4,+8,+16,+32,-8,-16}`, random placement, with `--every 3` (73 frames).
- **Evaluator** (`E3_stress_eval.py`, written from PROBLEM.md):
  - an answer is a row with score ≥ threshold;
  - a box is reachable if the Euclidean distance from the point to the box rectangle is ≤ 2 px;
  - matching is one-to-one, with points served in decreasing score; a point takes the nearest reachable free box
    (by distance to the rectangle, then distance to the centre).
  - I also ran the lab's rule (`work/lib/evalmines.py`: Chebyshev ±2, nearest centre) as a variant. It gives the same counts
    in every row.
- **Compute.** The machine was shared, with load 12–34. The whole run took 4016 s wall, of which the implant sets took
  2789 → 4016 s, about 20 min.

## Results: no discrepancy

All counts are AP missed / AT missed / answers on no box, at the operator's threshold 0.

| row | set | report §6.4 | E3 re-run (PROBLEM rule) | lab rule | stored lab run | rows identical to stored |
|---|---|---|---|---|---|---|
| (1) thermal quantised to 16 levels | therm_q16 | 86/53/226 | **86 / 53 / 226** | 86 / 53 / 226 | 86 / 53 / 226 (`work/r2/runs/final_r3`) | 217 of 217 |
| (2) visible JPEG quality 40 | vis_jpeg | 128/125/137 | **128 / 125 / 137** | 128 / 125 / 137 | 128 / 125 / 137 | 217 of 217 |
| (3) camera 20%, plateau eq., lin 0 | cam_20_0 | 109/210/98 | **109 / 210 / 98** | 109 / 210 / 98 | 109 / 210 / 98 (`work/r3/runs/final_r3`) | 217 of 217 |
| (4) visible recoloured green, clipped | vis_green | 100/67/170 | **100 / 67 / 170** | 100 / 67 / 170 | 100 / 67 / 170 | 217 of 217 |

The answer rows of every frame are bit-identical to the lab's stored runs. There were no operator errors. The seconds per
frame (median / max) were 5.7 / 12.7, 6.8 / 16.5, 12.6 / 21.4 and 7.8 / 12.2. These are inflated by the machine load and
are all under the 1-minute limit.

The rows also agree with `work/r2/tables/tests_final_r3.md` and `work/r3/tables/harness_pairs_final_r3.txt`. I also scored
the stored dev run (not re-run) with my evaluator: 90 / 61 / 142, as in the report.

Per session (morning | noon | afternoon), from the re-runs:

| row | morning | noon | afternoon |
|---|---|---|---|
| (1) therm_q16 | 16 / 35 / 84 | 49 / 2 / 29 | 21 / 16 / 113 |
| (2) vis_jpeg | 25 / 81 / 52 | 73 / 14 / 35 | 30 / 30 / 50 |
| (3) cam_20_0 | 21 / 182 / 30 | 58 / 3 / 32 | 30 / 25 / 36 |
| (4) vis_green | 23 / 49 / 72 | 48 / 2 / 40 | 29 / 16 / 58 |
| dev (stored) | 19 / 42 / 64 | 50 / 2 / 29 | 21 / 17 / 49 |

Row (3) fits the report's "morning AT misses go from 42 to 124–190; noon and afternoon AT 2–3 and 21–25": this run gives
morning 182, noon 3, afternoon 25.

## Row (1): the extra answers on no box

- **The claim checks out.** 61 of the 226 answers on no box are in f0193, f0195 and f0196 (19 + 27 + 15). The round-2
  operator's stored `final_r2/therm_q16` run has 15 there (5 + 7 + 3) and 150 in total, as the report says.
- **Where the extra answers come from.**
  - On the unaltered frames the final operator makes 2 answers on no box in these three frames and 142 in total.
  - Against dev, q16 adds +84 answers on no box. 59 of them (61 − 2) are in the three frames; the other 214 frames add
    only +25 (165 against 140).
  - By session, all the growth is in the afternoon (113 against 49) and morning (84 against 64); noon is 29 against 29.
  - 31 frames gain answers on no box, 14 lose some and 172 are unchanged.
- **The three frames are among the highest-altitude ones.** Their layout AT sizes are 6.7, 6.7 and 5.9 px, against a median
  of 25.9 px over the 217 frames; they rank 5th, 4th and 2nd smallest. f0195 is not registered to the layout. Each has
  only 3–4 boxes. I did not check the report's "above 40 m", which is the lab's inference from box size; the drone height
  is not given.
- **The 61 are confident answers far from any box.**
  - Scores: median 3.36, q10 0.30, q90 9.34, max 18.46. 25 of the 61 score ≥ 5, against 17 of the 165 elsewhere.
  - Distance to the nearest box: median 272 px. All 61 are more than 3 AT sizes from a box and none is within 10 px.
  - None lies within 0.5 AT of an unboxed layout site. The 34 that fall in the registered frames are a median of 42.9 AT
    sizes from any site, which puts them outside the laid field, not on unannotated mines.
  - 44% lie in one region (y 250–380, x 190–370).
- **They are candidates that dev rejects.** 42 of the 61 have a candidate row within 3 px in the dev run (16 of 19, 17 of 27,
  9 of 15), with median dev scores of −5.0, −14.1 and −4.4.
  - So quantisation turns rejected candidates of the unaltered frame into confident answers. This fits the report's
    mechanism (plateaus of the display making compact thermal dots, with the visible-silence penalty cut from 6.4 to 2.9
    nats). I did not test the nats.
  - The same frames gain hits as well: f0195 goes from 0 answers in dev to 2 of its 3 boxes found.
- **Elsewhere q16 behaves like dev.**
  - In the other 214 frames, the q16 answers on no box have median score 0.99 and median box distance 50 px. Dev's are
    0.97 and 50.5 px.
  - 73 of 165 lie on an unboxed layout site, against 64 of 140 in dev.

## Implant row "thermal, AT size" (random placement, 73 frames, 292 discs per cell)

I re-ran it with the lab's instrument code on copies, and the run was practical (about 20 min wall). Scoring follows
`run_instruments.score_implants`: implants are appended as squares of half-side r and matched one-to-one with the boxes.
The half-detection contrast is interpolated linearly in log2 c, as in `half_contrast`.

| c | 0 | +4 | +8 | +16 | +32 | −8 | −16 |
|---|---|---|---|---|---|---|---|
| E3 share found (PROBLEM rule = lab rule) | 0.00 | 0.01 | 0.25 | 0.66 | 0.77 | 0.22 | 0.66 |
| report | – | 0.01 | 0.25 | 0.66 | 0.77 | 0.22 | 0.66 |
| found / 292 | 0 | 2 | 73 | 193 | 225 | 64 | 193 |
| real boxes AP / AT / no box | 30/25/43 | 29/26/47 | 26/27/114 | 27/21/260 | 26/18/306 | 28/25/103 | 27/23/252 |

- **Half-detection contrast:** warm 12.2 and cold 12.4 under both rules, as in the report.
- **Agreement with the stored runs:** the answer rows are identical to `work/r3/runs/final_r3/imp_th_*.npz` on 73 of 73
  frames for every c. The counts equal `work/r3/tables/instr_final_r3_implants.md`. The lab produced its runs through
  `model.detect`; my re-run used `operator.run`.
- **Per session** (morning / noon / afternoon), the shares match the stored table, e.g. +16: 0.78 / 0.61 / 0.59.

## Limits
- The dev row was not re-run; only the stored run was re-scored.
- The partial-cover row was not re-run.
- I did not try transforms other than the lab's, so this checks reproducibility, not whether the transforms are well
  chosen.
