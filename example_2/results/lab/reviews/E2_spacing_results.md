# E2 spacing: what the spacing law (§4.9) does on dev, fewmine and minefree

Scripts:
- `reviews/E2_spacing_run.py`. Runs `operators/final/model.py` `detect(rgb, lwir, PARAMS, return_all=True)` with the delivered PARAMS. The inputs are the 217 dev frames and the composites regenerated with `work/r2/tests/testsets.py make()`: 194 fewmine and 217 minefree frames. The composites are not cached as images (`work/r2/runs/final_r2/*.npz` holds only operator outputs), so they were regenerated. It ran with 3 processes and took 2755 s. Per-frame raw output is in `/tmp/revE2/spacing/raw/<set>/<fid>.npz`.
- `reviews/E2_spacing_analyse.py`. Makes every table below. Per-frame tables are in `/tmp/revE2/spacing/frames_<set>.tsv`, per-answer tables in `answers_<set>.tsv`, and the full summary in `summary.md`.

Definitions:
- **SENSOR**: objects with `L_sensor >= 0`, scored by `L_sensor`. This is the answer without the law.
- **FINAL**: objects with final score `>= 0`. This is the delivered answer.
- Each set is matched separately with `work/lib/evalmines.match` (box + 2 px, one-to-one, highest score first; this is the PROBLEM.md rule).
- **Admitted**: `L_sensor < 0 <= final`, classified by the FINAL matching. **Removed**: `final < 0 <= L_sensor`, classified by the SENSOR matching.
- Answers that hit no box are classified with `layout_tools.classify_points`, tolerance 0.5 AT, the same logic as `work/r2/layout/account.py` and `work/r2/pipe/composites_split.py`:
  - unboxed mine: a site that has no box in the original frame;
  - no mine: either no site, or a covered box (composites);
  - off-box on a boxed site;
  - unregistered frame.

## 0. Reproduction checks (all exact)

- Outputs: the rows (y, x, score) of all 628 frames are identical to `work/r2/runs/final_r2/{dev,fewmine,minefree}.npz`. So the regenerated composites are the lab's.
- dev: 91 / 62 / 138 (AP missed, AT missed, answers on no box). Without the law: 118 / 107 / 101, which is the report's "C1 sensors only". The law applies in 176 frames, admits 151 objects and removes 42 (`work/r2/tables/facts_c1c5_c10_P.txt`: 176, 151, 42). The 138 split into 62 unboxed, 65 no site, 9 unregistered and 2 off-box (report: 62/65/9/2).
- fewmine: 28 / 23 / 102. The 102 split into 45 on an unboxed mine, 52 on no mine and 5 unregistered. The lab's "57 on no mine" is 52 + 5 unregistered.
- minefree: 149 answers in 79 frames. 48 are on an unboxed mine, 88 on no mine and 13 unregistered. The lab's "101 on no mine" is 88 + 13 unregistered.

## 1. How often the law applies (`E2_spacing_analyse.py`)

The anchors column gives the median and range of anchors in frames where the law applies.

| set | session | frames | law applies (share) | anchors | >= 4 anchors but cv >= 0.5 | < 4 anchors |
|---|---|---|---|---|---|---|
| dev | morning | 75 | 65 (0.87) | 8 (4-14) | 6 | 4 |
| dev | noon | 83 | 68 (0.82) | 9 (4-14) | 2 | 13 |
| dev | afternoon | 59 | 43 (0.73) | 7 (4-15) | 4 | 12 |
| dev | all | 217 | **176 (0.81)** | 8 (4-15) | 12 | 29 |
| fewmine | morning | 71 | 13 (0.18) | 4 (4-7) | 4 | 54 |
| fewmine | noon | 72 | 3 (0.04) | 4 (4-5) | 6 | 63 |
| fewmine | afternoon | 51 | 6 (0.12) | 4 (4-5) | 2 | 43 |
| fewmine | all | 194 | **22 (0.11)** | 4 (4-7) | 12 | 160 |
| minefree | morning | 75 | 4 (0.05) | 8.5 (5-11) | 0 | 71 |
| minefree | noon | 83 | 0 | - | 0 | 83 |
| minefree | afternoon | 59 | 0 | - | 1 | 58 |
| minefree | all | 217 | **4 (0.02)** | 8.5 (5-11) | 1 | 212 |

## 2. Answers on no box, with the law (FINAL) and without it (SENSOR)

Each cell is SENSOR / FINAL. The figure in brackets after the no-box count is per frame.

| set | session | answers | hits | no box (per frame) | unboxed mine | no mine | off-box | unreg | AP+AT missed |
|---|---|---|---|---|---|---|---|---|---|
| dev | morning | 569 / 628 | 520 / 561 | 49 (0.65) / 67 (0.89) | 27 / 37 | 18 / 26 | 1 / 1 | 3 / 3 | 21+85 / 21+44 |
| dev | noon | 655 / 673 | 632 / 655 | 23 (0.28) / 18 (0.22) | 6 / 5 | 16 / 12 | 0 / 0 | 1 / 1 | 70+4 / 48+3 |
| dev | afternoon | 415 / 447 | 386 / 394 | 29 (0.49) / 53 (0.90) | 7 / 20 | 16 / 27 | 1 / 1 | 5 / 5 | 27+18 / 22+15 |
| dev | all | 1639 / 1748 | 1538 / 1610 | **101 (0.47) / 138 (0.64)** | 40 / 62 | 50 / 65 | 2 / 2 | 9 / 9 | 118+107 / 91+62 |
| fewmine | morning | 182 / 180 | 124 / 124 | 58 (0.82) / 56 (0.79) | 32 / 33 | 24 / 21 | 0 / 0 | 2 / 2 | 4+14 / 4+14 |
| fewmine | noon | 150 / 149 | 127 / 127 | 23 (0.32) / 22 (0.31) | 6 / 6 | 17 / 16 | 0 / 0 | 0 / 0 | 15+0 / 15+0 |
| fewmine | afternoon | 111 / 108 | 84 / 84 | 27 (0.53) / 24 (0.47) | 8 / 6 | 16 / 15 | 0 / 0 | 3 / 3 | 9+9 / 9+9 |
| fewmine | all | 443 / 437 | 335 / 335 | **108 (0.56) / 102 (0.53)** | 46 / 45 | 57 / 52 | 0 / 0 | 5 / 5 | 28+23 / 28+23 |
| minefree | morning | 83 / 79 | 0 | 83 (1.11) / 79 (1.05) | 33 / 33 | 45 / 41 | 0 | 5 / 5 | - |
| minefree | noon | 33 / 33 | 0 | 33 (0.40) / 33 (0.40) | 9 / 9 | 22 / 22 | 0 | 2 / 2 | - |
| minefree | afternoon | 37 / 37 | 0 | 37 (0.63) / 37 (0.63) | 6 / 6 | 25 / 25 | 0 | 6 / 6 | - |
| minefree | all | 153 / 149 | 0 | **153 (0.71) / 149 (0.69)** | 48 / 48 | 92 / 88 | 0 | 13 / 13 | - |

## 3. Answers admitted and removed by the law

Both blocks are split by where the answer falls: hit box / unboxed mine / no mine / off-box / unregistered.

| set | session | admitted | admitted split | removed | removed split | net change in no-box answers |
|---|---|---|---|---|---|---|
| dev | morning | 74 | 45 / 13 / 16 / 0 / 0 | 15 | 4 / 3 / 8 / 0 / 0 | +18 |
| dev | noon | 34 | 27 / 3 / 4 / 0 / 0 | 16 | 4 / 4 / 8 / 0 / 0 | -5 |
| dev | afternoon | 43 | 14 / 15 / 14 / 0 / 0 | 11 | 6 / 2 / 3 / 0 / 0 | +24 |
| dev | all | **151** | **86 / 31 / 34 / 0 / 0** | **42** | **14 / 9 / 19 / 0 / 0** | **+37** |
| fewmine | all | 9 | 1 / 4 / 4 / 0 / 0 | 15 | 1 / 5 / 9 / 0 / 0 | -6 |
| minefree | all | 4 | 0 / 1 / 3 / 0 / 0 | 8 | 0 / 1 / 7 / 0 / 0 | -4 |

- fewmine by session: morning 6 admitted and 8 removed, noon 0 and 1, afternoon 3 and 6.
- minefree: everything happens in the morning.
- dev, net effect of the law: 72 more boxes are found (225 missed become 153) and 37 more answers fall on no box. Of those 37, 22 are on unboxed mines and 15 on no mine. The equal-cost sum drops from 326 to 291.
- The gain is concentrated at noon: AP misses go from 70 to 48, and the noon no-box count falls by 5.
- In the morning and afternoon the law adds 42 answers on no box: 23 on unboxed mines and 19 on no mine.

## 4. Minefree specifics (`E2_spacing_analyse.py`)

- **Of the 149 answers, 4 exist because of the spacing law.** One falls on an unboxed mine and 3 on no site. The law also removes 8 sensor answers (1 unboxed, 7 no site). The other 145 answers are already sensor answers (`L_sensor >= 0`).
- So the rise of minefree from 81 (round 1) to 149 does not come from the spacing law. Without the law there would be 153.
- **The law applies in 4 of 217 minefree frames**, all morning. Values are anchors / cv / final answers / admitted / removed:

| frame | anchors | cv | final answers | admitted | removed |
|---|---|---|---|---|---|
| f0021 | 7 | 0.37 | 5 | +0 | -2 |
| f0057 | 5 | 0.11 | 6 | +1 | -0 |
| f0058 | 11 | 0.46 | 9 | +1 | -3 |
| f0059 | 10 | 0.34 | 9 | +2 | -3 |

- One more frame has at least 4 anchors but cv of 0.5 or more, so the law is blocked there.
- In those 4 frames the false sensor answers were regular enough (cv 0.11-0.46) to pass the test. The cv < 0.5 rule does not reject them, but the law's net effect there is -4.
- **Sensor-only false answers per minefree frame: 0.705 (153 / 217).**
  - By session: 1.11 morning, 0.40 noon, 0.63 afternoon.
  - Histogram of answers per frame (answers: frames): 0: 138, 1: 43, 2: 22, 3: 9, 5: 1, 6: 1, 7: 1, 10: 1, 11: 1.
  - With the law the mean is 0.687.
- **Gamma prior on the number of mine candidates.** The EM update is `lam = (R + shape - 1) / (1 + rate) = (R + 4.39) / 1.117`, which is at least 3.93 even when R = 0.
  - On minefree, the MAP lam has min 4.80, median 5.96 and max 42.45. The summed posterior R over candidates (from `Lc`) has median 2.27 and min 0.97.
  - For comparison, dev has lam median 34.9 (min 6.55) and fewmine lam median 13.2 (min 4.95).
  - So every minefree frame is fitted as if it held about 5 or more mine candidates. That is about 1.5 mines at 3.4 candidates per mine, against 0 truly boxed.
  - The 174 frames with lam < 8 give 0.28 sensor answers per frame. The 43 frames with lam >= 8 give 2.44 per frame, which is 105 of the 153.
  - This is a correlation, not an isolated effect of the prior: frames with answers have a large R by construction. Measuring the prior's effect would need a rerun with another `mines_shape` / `mines_rate`, which was not done.

## 5. Reading

- The spacing law is a dev-frame mechanism. It applies in 81% of dev frames and is the source of all the dev gain from 326 to 291. It adds 37 answers on no box on dev, 15 of them on no mine.
- It almost never applies on the composites: 11% of fewmine frames, 2% of minefree frames. Removing all but 1-3 boxes leaves fewer than 4 sensor anchors in 160 of 194 fewmine frames.
- So the fewmine and minefree tests say almost nothing about the law. They neither confirm nor refute §4.9: on them the operator is essentially the sensor stage.
- The minefree false answers (149, of which 101 are on no mine or in unregistered frames) are a sensor and mixture effect. Only 4 come from the law.
