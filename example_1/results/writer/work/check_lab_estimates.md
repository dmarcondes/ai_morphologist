# Check: the four lab-estimated constants of writer/operator, re-estimated from the lab's scripts

Root `/lab_writer`. Reproduce with `bash writer/scripts/lab_estimates.sh`. It wipes `writer/work/lab_estimates/`, copies the lab scripts, applies the path edits with sed, runs them, and writes `compare.txt`, `run.log`, `runtimes.txt` and `changed_lines.diff` there.
Run on 2026-11-22: Python 3.14.4, numba 0.64.0, numpy 2.3.5, scipy 1.16.3, single thread, `python3 -B`, `PYTHONDONTWRITEBYTECODE=1`, `NUMBA_CACHE_DIR=writer/work/lab_estimates/numba_cache`.
**Starting point:** the runs start from the lab's saved caches. These were read in place and **not regenerated**: grain cache `lab/work/r2/gr_x1/` (38 pkl), registrations `lab/work/r2/k10_reg_b3.pkl`, grain cache `lab/work/r2/gr_b3/`, and the round-1 caches `lab/work/gr7/` (152 npz), `lab/work/gr7_SA_KsigD.pkl` and `lab/work/grp7_KsigD.pkl`. The operator code is also imported in place, from `lab/operators/r2` (k21_*, k10) and `lab/operators/final` (time14). The dataset is read from `data/`, the root copy, never `lab/data`.
Write check: `find lab data organiser_run writer_review writer/operator -newer writer/work/lab_estimates/.marker_start` finds 0 files.

## 1. Result

| constant (writer/operator) | script, tag | reproduced? | max abs difference, code vs re-run |
|---|---|---|---|
| `B_PRIOR` particles.py:22-25 (24 numbers) | `k21_front.py x1`, section C | **yes**, 24/24 exactly equal to the printed 3-decimal values | 0.000 (printed). Against the full-precision json: 0.000447, which is the 3-decimal rounding |
| `G_SHAPE` particles.py:30-40 (120 entries, lengths 23/23/22/15/19/18) | `k21_shape.py x1` | **yes**, 120/120 exactly equal, all 6 lengths equal | 0.000 (printed literal). Against the 4-decimal json: 0.0005, which is the rounding |
| `Q_NEW = 1.5/65` temporal.py:199 | `k10_new.py b3` (+ `k22_qnew.py`) | **yes**, for the counts it uses: reversed 1/34, forward outside regions 0/32 (NEW) or 2/32 (NEW'), and 2/32 - 2 (w18) = 0/30. (1+1/2)/(64+1) == 1.5/65 | 0 |
| `SD_S = 3.9` temporal.py:38 | `time14.py` | **yes**: 87 pairs, 1.4826 MAD 3.91. Output byte-identical to `lab/work/time14.txt` | 0.01 (3.91 vs 3.9, code rounds to 1 decimal) |

Byte-identical to the lab's saved files: `k6_prior_b_x1.json`, `k21_G_x1.json`, `k21_shape_x1.txt`, `k22_qnew.txt`, `time14.txt`. Parts of the re-run that differ from the lab's files and do **not** enter the constants:
- `k21_front_x1.txt` section E (lines 52-60, calibration of the object score) differs in all 9 rows. Example: s = -3 gives 94.17/96.17/92.84 here and 85.57/87.61/84.79 in the lab file.
- `k10_new_b3.txt`: line 1 gives 422 answers here and 453 in the lab file. The rows for area < 1 mm² (lines 3-6, 12-15) differ, e.g. line 3 4/37 | 8/27 | 14/50 vs 8/42 | 10/31 | 16/53. Some S values in the body list differ, e.g. w18 MLO (2352,1946) S 23.9 vs 29.6.
- Both scripts score objects with the *current* `lab/operators/r2`. Its files are newer than the lab's outputs (`particles.py` 2026-11-21 23:05:25, `k10_new_b3.txt` 20:52), which matches what writer_review/rerun/H6_report.md found.

## 2. Origin, material, caveats

### B_PRIOR
- **Script:** `lab/work/scripts/k21_front.py x1`, section C (lines 54-63). Per cell: b0 = exp(median ln b), tau = sqrt(max(sd² - samp², 0)). The lab's output files are `lab/work/r2/k21_front_x1.txt:18-29` and `lab/work/r2/k6_prior_b_x1.json`. `lab/work/STATE.md:591-593` says it was re-estimated on gr_x1 and written into particles.py by `r2_tables.py`, and lists the same b0/tau.
- **Other tags in lab/work/r2/:** `k21_front_b3.txt:18-29`, `k6_prior_b_b3.json` and the untagged `k6_prior_b.json` (the two json files are identical) give **different values for all 24 numbers**. Max |diff| 0.146 at tau (3,0): code 0.000, b3 0.146. Largest b0 difference: (3,1) 1.039 vs 1.135. Not compared: the `k6_prior_b_loo/` directory.
- **Material:** grain cache gr_x1, the 76 **prior** images (CC_prior + MLO_prior of all 38 women, none excluded). Per cell (octaves 0-3 x lengths T8/T15/T30), only images with N >= 30 grains above T0 = 4 count. **All grains of the cell are used, paint included.** Images per cell (k21_front_x1.txt:18-29): 76 for octaves 0-1, 70 for (2,T8), **10 for (3,T8)**, 70 for (3,T15), 74 for (3,T30).
- **Lab caveats:** `lab/reports/FINAL_REPORT.md:168` says ln b has spread 0.04-0.13 between images, of which 0.02-0.11 is sampling. That applies to octaves 0-1. tau = 0 in three cells: (2,T8), (2,T15), (3,T8). k21_front_x1.txt:6 says that in round 2 only octaves 0-1 give scores.

### G_SHAPE
- **Script:** `lab/work/scripts/k21_shape.py x1`. The lab's output files are `lab/work/r2/k21_shape_x1.txt:9-14` (the literal) and `lab/work/r2/k21_G_x1.json`. Source in STATE.md: `lab/work/STATE.md:591-592`.
- **Other tags:** `k21_shape_b3.txt:9-14`, `k21_G_b3.json` and the untagged `k21_G.json` **differ**. Table lengths differ in 5 of 6 cells (code/b3: 23/24, 23/23, 22/23, 15/18, 19/20, 18/19). Only 9 of the 120 common entries are equal. Max |diff| 0.448 at (1,T8) x = 7.0: code -6.479, b3 -6.031.
- **Material:** gr_x1, the 76 **prior** images (all 38 women). Only **tissue grains** count: grains >= 8 px from paint (`mc_mask`, dilated) with body == 0, above T0 = 4, octaves 0-1. Pooled grains per cell (k21_shape_x1.txt:2-7): 102139, 270291, 368994, 16276, 54463, 90585. The tables run to the last x with >= 20 grains.
- **Dependency:** x = (T - T0)/b, where b is the image's shrunk scale. That scale uses the B_PRIOR imported from `lab/operators/r2/particles.py`, which holds the x1 values, equal to the writer's. So G_SHAPE is conditional on B_PRIOR.
- **Lab caveat:** `FINAL_REPORT.md:176` describes the definition, tabulated until 20 grains remain and continued with its last slope.

### Q_NEW = 1.5/65
- **Script:** `lab/work/scripts/k10_new.py b3`. The lab's output is `lab/work/r2/k10_new_b3.txt`. The counts are in lines 7 and 9 (NEW, area 1-3 and >= 3 mm², NFA_reg <= 0.01: forward outside regions 0/14 + 0/18, reversed 1/15 + 0/19) and lines 16 and 18 (NEW': 1/14 + 1/18 forward outside, 1/15 + 0/19 reversed). The two forward NEW' bodies are lines 25-26. The reversed body is line 28 (w10 CC prior). `lab/work/scripts/k22_qnew.py:1-2,5` hard-codes k, n = 1, 64. `lab/work/r2/k22_qnew.txt:1` gives `Q_NEW = (1 + 1/2)/(64 + 1) = 0.0231`.
- **Other tags:** `lab/work/r2/k10_new_x1.txt` (final cache) **differs**. Its lines 7/9/16/18 give forward outside 0/37 (NEW) or 2/37 (NEW'), and reversed 1/40. The same three bodies appear at lines 26, 29 and 31. Counted the same way this would be 0/35 + 1/40, i.e. (1.5)/(75+1) instead of 1.5/65. That is my arithmetic: the lab did not re-estimate (FINAL_REPORT.md:258).
- **Material (from the run):** `k10_reg_b3.pkl` holds 76 (woman, view) pairs. 32 have NFA_reg <= 1 and **12 pairs from 9 women** have NFA_reg <= 0.01: w03 MLO, w09 CC, w10 CC, w12 CC, w17 CC+MLO, w18 CC+MLO, w25 MLO, w30 MLO, w38 CC+MLO. The count uses bodies >= 1 mm² at NFA_reg <= 0.01, in both directions:
  - forward: 36 recent bodies, of which 4 are in target regions and 32 outside, from w09, w10, w17, w18, w25 and w38;
  - reversed: 34 prior bodies, none in a region (prior images carry no target regions in data/), from w10, w17, w18, w25 and w38.
  - Every one of these bodies except one prior body lies on paint (`paint` = 1).
  - The two w18 bodies left out are painted, outside the target region, and "free" only under the one-to-one clause: w18 MLO recent (2352,1946) 3.16 mm² and w18 CC recent (1974,1781) 2.94 mm².
- **Lab caveats:**
  - `FINAL_REPORT.md:258`: "forward outside target regions 0 of 30 (of 32 bodies, two more are called new: the painted pieces of w18's ring outside its outline, truly new and not counted), and reversed ... 1 of 34". It also says "measured ... on material without targets", and "on the final cache the counts are 0 of 37 and 1 of 40 ... the constant was not re-estimated". *My remark:* the forward bodies come mostly from women with targets (w09, w17, w18, w25). They lie outside the regions, but not in women without targets.
  - `lab/work/STATE.md:302`: 0/32 and 1/34. `STATE.md:325-327`: "reversed 1/34 with the one-to-one clause, forward outside target regions 0/30 not counting the w18 ring, which is truly new". The rule was motivated by w18 (`STATE.md:329`).
  - `FINAL_REPORT.md:262` and `STATE.md:735`: 90 % Clopper-Pearson interval 0.0008-0.072. "The estimate of Q_NEW decides this answer" (w18). "A rate estimated from one event in 64 cannot do better."
  - `lab/reports/RESPONSE_2.md:58-59`: under the rule as built it is 2 of 37, or 0 of 35 without the w18 pieces. "counted as the installed rule counts (ring pieces tested, not new): 1.5/67 ... clause (iii) was drawn from w18's own rings".
  - `RESPONSE_2.md:152`: "Where a level did come from the woman it decides (Q_NEW's counting ...) I say so".

### SD_S = 3.9
- **Script:** `lab/work/scripts/time14.py`, which imports time11 → tv8 and evalreg. The lab's output is `lab/work/time14.txt:15`: "all: pairs 87 | ... 1.4826 MAD about the median 3.91". It has no tags. **A different value sits in the same folder:** `lab/work/time13.txt:1` gives "SD_S = sqrt(3) x that = 11.90 | operator uses SD_S = 3.9", from 33 triples. That is 11.9 vs 3.9, a factor of about 3.
- **Material:** the round-1 cached pipeline (gr7 objects, SA_KsigD scores), all 38 women, both views, both directions. Particles with S >= ln 12 form triples within 8 mm, and all three must be matched one-to-one by `temporal.constellation` (from `lab/operators/final`) with NFA_match <= 1.
  - 87 (recent, prior) particle pairs from **14 image pairs of 10 women**: w03, w09, w14, w15, w17, w18, w19, w25, w30, w35. Only w30 and w35 have no targets.
  - **58 pairs lie inside target regions** (time14.txt:16, MAD 3.80) and 29 elsewhere (time14.txt:17, MAD 4.68).
  - **One to one (verified by run, `time14_onetoone.txt`): 43 of 87**, of which 17 are inside regions. 29 pairs share a recent particle and 36 share a prior particle. The MAD on the 43 one-to-one pairs is **4.72**.
  - The median of the differences is +4.49 (time14.txt:15), not 0.
- **Lab caveats:**
  - `FINAL_REPORT.md:252`: "SD_S = 3.9, estimated on 87 matched pairs that are not one to one (43 are, by referee E's count; a second estimate on other material gave 11.9 [time13.txt], under which the test would never fire)".
  - `FINAL_REPORT.md:453`: "3.9 is from 87 matched pairs of which only 43 are one-to-one; another estimate gave 11.9".
  - `FINAL_REPORT.md:248` and `:314`: now used on unregistered pairs only (42 of 76).
  - `RESPONSE_1.md:46`: "spread estimated mostly inside targets (58 of 87 pairs ...)", centre about +4.
  - `RESPONSE_1.md:79`: "87 pairs are not one-to-one (43 are); 11.9 not reported. Accepted".
  - `RESPONSE_1.md:150`: time13 printed 11.9 about zero, and time14 measured 3.9 about the median.
  - `STATE.md:74-77`: time14.py is the source of SD_S.
  - These come from referees, not the lab: `REVIEW_E_1.md:191` ("without duplicates 4.3-4.7") and `REVIEW_M_1.md:39`.

## 3. Changed lines (only path literals; full diff in `writer/work/lab_estimates/changed_lines.diff`)
L = `/lab_writer/lab`, D = `/lab_writer/data`, O = `/lab_writer/writer/work/lab_estimates`, S = O/scripts (the copies).
- objlib.py:8 `'operators/r2'`→`'L/operators/r2'`. :16 gr cache → L. :18 `data/`→D (json). :30 `data/`→D (target npz)
- k21_front.py:9 `'work/scripts'`→S. :18 gr cache → L. :20 `data/`→D. :63 **output** `k6_prior_b_{tag}.json` → O
- k21_shape.py:7 →S. :12 gr cache → L. :14 `data/`→D. :28 **output** `k21_G_{tag}.json` → O
- k10_new.py:9 →S. :12 `k10_reg_{tag}.pkl` → L. :40 **output** `k10_new_{tag}.npy` → O
- time14.py:9 `'work/lab'`, `'work/scripts'`→S, `'operators/final'`→L/operators/final. :30 `data/`→D
- time11.py:15 same as time14:9. :21 `gr7_SA_KsigD.pkl` → L. :25 `gr7/` → L
- tv8.py:10 `'work/lab'`→S. :13 `grp7_{tag}.pkl` → L
- evalreg.py (from lab/work/lab):4 **output/cache** `targets_cache.pkl` → O (rebuilt from D, not taken from lab). :19 `data/`→D (two literals on the line)
- k22_qnew.py, geom.py: unchanged copies.
Stdout and stderr are redirected by the shell to O. No other line was changed. The numba cache is redirected by environment variable; numba_cache stayed empty.

## 4. Run times (wall, /usr/bin/time, single thread, final clean run)
k21_front x1 1:22 | k21_shape x1 0:31 | k10_new b3 0:44 | k22_qnew 0:01 | time14 0:44 | time14_onetoone (extra check) 0:08. Total about 4 min.
A first run gave 1:32 / 0:13 / 0:49 / 0:01 / 0:25 with identical outputs.
