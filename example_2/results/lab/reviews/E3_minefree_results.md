# E3: why the morning answers on the mine-free composites rose from 79 (round 2) to 123 (round 3)

Scripts (all read-only on the lab, run with `python3 -B`, at most 3 processes; logs in /tmp/revE3/minefree/):
`reviews/E3_minefree_repro.py` (repro.log), `E3_minefree_ladder.py minefree fewmine` (ladder_*.log),
`E3_minefree_frames.py` (frames.log), `E3_minefree_mix.py` (mix.log), `E3_minefree_check.py` (check.log).
Every number below is printed in one of those logs.

## 1. Reproduction

- **Round 2**: the stored harness run `work/r2/runs/final_r2/minefree.npz` (round-2 operator, 2026-11-28 17:20),
  scored with `work/lib/evalmines.count` at its threshold: **149 = 79 / 33 / 37**. Ladder step 0 (staging
  round-2 inference, `cfg_ladder_inf_0`, on `base_minefree`) gives the same answers in all 217 frames (0 differ).
  I did not re-run `operators/round2` from images; the stored run and step 0 agree exactly, so I did not need to.
- **Round 3**: `operators/final/model.py` `infer` on `work/r3/cache/fin2_minefree.pkl` with the delivered `PARAMS`:
  **146 = 123 / 2 / 21**. It matches the end-to-end harness run `work/r2/runs/final_r3/minefree.npz` row for row
  (0 of 217 frames differ). The staging run of `cfg_final5` (ladder step 10) gives the same counts. Its answers
  differ in 11 frames, but only in score, by at most 0.0007: the file's constants are rounded.
- `fin2_minefree` and `base_minefree` differ in one frame only (f0057). On a mine-free composite the visible image
  rarely gives the 3 objects that registration needs, so registration almost never shifts.

## 2. Ladder of FINAL_REPORT §7 on the composites

Steps 0-7 use the base statistics and steps 8-10 the registered ones. The configurations are the lab's
(`cfg_ladder_inf_0..6`, `g_base`, `final3`, `final4`, `final5`), with the same logic as `work/r3/final/ladder_instr.py`.
I used the existing caches; no cache was built.

**Mine-free** (answers on no box at threshold; morning split by the repaired layout: unboxed mine / covered box /
no mine / unregistered):

| step | total | morning | noon | afternoon | morning split | morning frames with an answer | Δ morning |
|---|---|---|---|---|---|---|---|
| 0 round 2 | 149 | 79 | 33 | 37 | 42/2/30/5 | 34 | |
| 1 R3 unit/priors | 171 | 91 | 40 | 40 | 50/2/32/7 | 43 | +12 |
| 2 tail shape | 246 | 133 | 64 | 49 | 59/2/61/11 | 49 | +42 |
| 3 object posterior | 385 | 260 | 56 | 69 | 70/4/155/31 | 44 | +127 |
| 4 R8 visible placement | 384 | 262 | 55 | 67 | 69/4/158/31 | 44 | +2 |
| 5 R6 laws, old gate | 383 | 261 | 55 | 67 | 69/4/159/29 | 44 | −1 |
| 6 test at 5% | 388 | 267 | 55 | 66 | 69/4/162/32 | 44 | +6 |
| 7 exponential prior | 153 | 130 | 3 | 20 | 45/2/73/10 | 22 | −137 |
| 8 registration | 144 | 122 | 2 | 20 | 44/2/66/10 | 22 | −8 |
| 9 pattern probability | 144 | 121 | 2 | 21 | 42/2/67/10 | 22 | −1 |
| 10 R8 removed (= final) | 146 | 123 | 2 | 21 | 42/2/67/12 | 22 | +2 |

Paired sd of the total no-box change against the step before: +22 ± 7.2 (step 1), +75 ± 12.4 (2), +139 ± 62.3 (3),
−235 ± 68.9 (7), −9 ± 4.8 (8); the other steps are within ±5.

**Few-mine** (194 frames; AP missed / AT missed / no box; per session):

| step | total | morning | noon | afternoon |
|---|---|---|---|---|
| 0 round 2 | 28/23/102 | 4/14/56 | 15/0/22 | 9/9/24 |
| 1 | 26/24/109 | 4/16/61 | 13/0/25 | 9/8/23 |
| 2 | 23/20/167 | 3/13/89 | 12/0/45 | 8/7/33 |
| 3 | 26/20/173 | 3/15/111 | 15/0/31 | 8/5/31 |
| 4 | 26/21/173 | 3/16/110 | 15/0/31 | 8/5/32 |
| 5 | 26/21/169 | 3/16/104 | 15/0/30 | 8/5/35 |
| 6 | 26/20/168 | 3/15/102 | 15/0/32 | 8/5/34 |
| 7 exponential prior | 32/30/97 | 4/18/69 | 17/1/11 | 11/11/17 |
| 8 | 32/31/99 | 4/19/73 | 17/1/12 | 11/11/14 |
| 9 | 32/31/98 | 4/19/72 | 17/1/11 | 11/11/15 |
| 10 final | 32/31/99 | 4/19/73 | 17/1/11 | 11/11/15 |

Step 0 and step 10 equal the harness rows (`tests_final_r2.md`, `tests_final_r3.md`).

## 3. The 123 morning answers of the final operator

- **Layout split** (`labels.point_labels`, 'r3'): **42 on a mine without a box, 2 on or near a covered box, 67 on no
  mine, 12 unregistered** (frames f0009, f0010, f0075). Round 2 morning: 42 / 2 / 30 / 5. All 42 of the round-3
  answers on unboxed mines are in the morning (noon 0, afternoon 0). Round 2 had 9 at noon and 6 in the afternoon.
- **Scores** (posterior log-odds), all 123: quantiles 0/10/25/50/75/90/100% = 0.03 / 0.6 / 1.45 / 4.73 / 7.94 /
  11.66 / 46.21. Round 2's 79: median 1.74, 90% 7.36.

  | | n | median | share ≥ 2 | share ≥ 5 | bins [0,1) [1,2) [2,5) [5,10) [10,20) ≥20 | frames |
  |---|---|---|---|---|---|---|
  | on unboxed mine | 42 | 6.28 | 0.83 | 0.69 | 3, 4, 6, 15, 11, 3 | 18 |
  | covered box | 2 | 14.07 | 1.00 | 1.00 | 0, 0, 0, 0, 2, 0 | 2 |
  | on no mine | 67 | 2.85 | 0.60 | 0.33 | 15, 12, 18, 19, 3, 0 | 10 |
  | unregistered | 12 | 5.22 | 0.58 | 0.50 | 5, 0, 1, 3, 3, 0 | 3 |

  Round 2, on no mine: n 30, median 1.07, share ≥ 2 0.27. On unboxed mine: n 42, median 2.60.
- **Frames**: 22 of 75 morning frames carry answers (round 2: 34). The 5 largest carry 82 of the 123: f0058 25
  (7 unboxed / 18 no mine), f0059 20, f0021 15, f0057 13, f0072 9. Then f0010 has 8, all unregistered. Compared
  with round 2, 10 morning frames gain (+63) and 16 lose (−19). The 5 largest gains (f0058, f0059, f0021, f0057,
  f0072) add up to +51 of the net +44.

## Why the morning rose

1. **The extra answers are not on mines.** Answers on unboxed mines stay at 42 → 42. Answers on no mine go from
   30 → 67 and unregistered ones from 5 → 12. None of the net +44 is on a mine.
2. **Ladder.** Two steps raise the morning: tail shape (+42) and the object posterior (+127). The exponential prior
   then takes back 137. It wipes out noon (55 → 3) and the afternoon (66 → 20) but only half of the morning
   (267 → 130). Registration, the pattern probability and the founder placement move it by −8, −1 and +2.
3. **Mechanism: a frame-level fit that sees mines makes everything in the frame more likely.** Each frame fits its own
   number of mines, mu. With the exponential prior (mode zero), mu falls to 0 in a frame that looks empty. In the
   morning composites it does not, because they still hold the unboxed mines: 4 sites in view per registered frame
   (median), against 2 at noon and 2 in the afternoon.
   - Fitted mu is > 5 in 13% of morning composites, 0% at noon and 4% in the afternoon.
   - The 10 morning frames with mu > 5 carry 106 of the 123 answers: 32 on unboxed mines, 65 on no mine, 8
     unregistered. In round 2 the same frames carried 44 answers (26 / 15 / 2).
   - In those frames the composite fits more mines than the dev frame does: f0058 mu 39.9 vs 12.8, f0059 31.6 vs
     14.4, f0021 25.3 vs 16.3. The composite also has more objects (median 708 → 784 per morning frame).
   - 66 of the 67 answers on no mine are in frames that also carry an answer on an unboxed mine. In round 2 it was
     18 of 30, and 12 were in frames without one.
   - They are mostly not at the seams of the cover patches: median 63 px from the nearest covered box edge, 3 of 67
     within 6 px, 15 within one AT size.
4. **The dev frames do not show it.** Round 3 gives 64 morning answers on no box on the dev frames, round 2 67. The
   excess appears only once the boxed mines are covered and the unboxed ones remain.
5. **Few-mine composites show the same pattern.** The morning ends 4/19/73, against round 2's 4/14/56. Step 7 cuts
   noon no-box from 32 to 11, but the morning only from 102 to 69, and it raises AP/AT missed from 26/20 to 32/30.

So the 79 → 123 morning rise is not round 3 finding more of the unboxed morning mines. It is round 3 answering on
no-mine objects in the ~10 morning composites where the frame's mixture, prompted by the real unboxed mines, fits
a large number of mines.
