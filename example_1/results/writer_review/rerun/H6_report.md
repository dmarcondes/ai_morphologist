# H6: the four estimated constants of `writer/operator/` against the lab's saved outputs and re-runs

Root `/lab_writer`. All work is in `writer_review/rerun/H6/`. Paths below are relative to the root
unless they start with `run/`, which means `writer_review/rerun/H6/run/`.

## Summary

| constant | traced to (saved output) | saved output = code? | re-run | re-run = code? |
|---|---|---|---|---|
| B_PRIOR (24 numbers) | `lab/work/r2/k21_front_x1.txt:18-29` | yes, all 24 equal | `k21_front.py x1` | yes, all 24 equal (section C and json byte-identical to the lab's) |
| G_SHAPE (120 entries) | `lab/work/r2/k21_shape_x1.txt:9-14` | yes, all 120 equal, same lengths | `k21_shape.py x1` | yes. Stdout and `k21_G_x1.json` byte-identical to the lab's |
| Q_NEW = 1.5/65 | `lab/work/r2/k10_new_b3.txt:7,9,16,18,25,26,28` (+ `k22_qnew.txt:1`) | yes (counts 0 of 30 + 1 of 34) | `k10_new.py b3`, `k22_qnew.py` | the counts it uses are equal. Other rows of the k10 output differ |
| SD_S = 3.9 | `lab/work/time14.txt:15` (3.91) | yes (3.91, printed to 2 decimals; code 3.9) | `time14.py` | yes. Output byte-identical to the lab's |

Other saved outputs give different values for B_PRIOR and G_SHAPE: `_b3` files, and `k6_prior_b.json` / `k21_G.json` with no tag. The code equals the `_x1` files only.

## Setup common to step B

- Marker: `writer_review/rerun/H6/.marker_start`, touched before any work.
- Working directory for every re-run: `run/`. It has the same layout as `lab/` because all the scripts use paths relative to `lab/` as cwd:
  - `run/operators/r2/*.py`: copied from `lab/operators/r2/*.py`. `run/operators/final/*.py`: copied from `lab/operators/final/*.py`.
    Both lab directories are writable, so the operators' `CACHE = os.access(dir, W_OK)` would be True there. They were therefore copied, and
    no lab operator directory was put on `sys.path`. No `__pycache__` or numba cache appeared in `run/` either.
  - `run/work/scripts/`: copies of `objlib.py k21_front.py k21_shape.py k10_new.py k22_qnew.py time14.py time11.py tv8.py` from `lab/work/scripts/`.
    `run/work/lab/`: copies of `evalreg.py geom.py` from `lab/work/lab/`.
  - Every copy was checked with md5sum against its lab original (`run/md5_lab.txt`, `md5sum -c`: 0 failures).
  - `run/work/r2/` is a real directory, so every output path of the scripts (`work/r2/...`) resolves inside `writer_review/rerun/H6/run/`.
    **No line of any script was changed**: the output redirection is entirely through the cwd.
  - Read-only lab inputs, as symlinks: `run/work/r2/gr_x1 -> lab/work/r2/gr_x1` (grain cache, 38 pkl),
    `run/work/r2/gr_b3 -> lab/work/r2/gr_b3`, `run/work/r2/k10_reg_b3.pkl -> lab/work/r2/k10_reg_b3.pkl`,
    `run/work/gr7 -> lab/work/gr7` (152 npz), `run/work/gr7_SA_KsigD.pkl -> lab/work/gr7_SA_KsigD.pkl`,
    `run/work/grp7_KsigD.pkl -> lab/work/grp7_KsigD.pkl`.
  - `run/data -> data/` (the root dataset, not `lab/data`). For all 304 `.json` and `_target.npz` files, the md5 sums of `lab/data` and `data/` are
    identical. The scripts run here read only those two kinds of file from `data/`.
- Environment for every run: `PYTHONDONTWRITEBYTECODE=1 NUMBA_NUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1`,
  `python -B` (Python 3.14.4). At most 3 processes ran at once.
- Files written by the scripts inside `run/work/r2/`: `k21_G_x1.json`, `k6_prior_b_x1.json`, `k10_new_b3.npy`, and `targets_cache.pkl`.
  `targets_cache.pkl` is written by `evalreg.py` when it is imported through `time11.py`. Logs (stdout `.txt`, stderr + `/usr/bin/time -v` `.err`) are in `run/logs/`.
- Comparison script: `writer_review/rerun/H6/scripts/compare.py`. It reads the B_PRIOR and G_SHAPE literals of `writer/operator/particles.py` with `ast`, without importing the module.
  Outputs: `writer_review/rerun/H6/stepA_compare.txt` and `stepB_compare.txt`.

## 1. B_PRIOR (`writer/operator/particles.py:22-25`, comment "k21_front.py x1")

**Source.** `lab/work/scripts/k21_front.py`, section C (lines 54-63). Per cell, over the 76 prior images with N >= 30 grains above T0 = 4:
b0 = exp(median ln b), and tau = sqrt(max(sd^2 - samp^2, 0)), where sd = 1.4826 MAD of ln b and samp = sqrt(mean 1.44^2/N). The result is printed and dumped to
`work/r2/k6_prior_b_<tag>.json`. `lab/work/scripts/r2_tables.py` writes the literal into `operators/r2/particles.py` from that json (`%.3f`).

**Data used (from the script text).** The grain cache `work/r2/gr_<tag>/<w>.pkl` for all 38 women, 4 images each. `mc_mask` (paint) is read from
`data/<w>/<im>_target.npz` (line 20), but the section-C rows (line 28) use all grains of the cell, paint or not. Section C uses priors only (`IMI >= 2`).
Section E calls `particles.objects` (operator code). Section E does not enter B_PRIOR.

**Saved outputs and comparison (Step A).**
- `lab/work/r2/k21_front_x1.txt` lines 18-29, e.g. line 18 `(0, T8): b median 0.519 | ... | tau 0.020`. All 24 numbers are equal to the code. Max |diff| 0.000.
- `lab/work/r2/k6_prior_b_x1.json` (full precision): all 24 are equal at 3 decimals. Max |diff| 0.000447, which is the rounding.
- `lab/work/r2/k21_front_b3.txt` lines 18-29, and the identical `k6_prior_b_b3.json` and `k6_prior_b.json` (no tag): **all 24 numbers differ**. Max |diff| 0.146 (tau (3,0)).
  Code vs b3, (b0, tau):
  (0,0) 0.519/0.522, 0.020/0.000 | (0,1) 0.639/0.644, 0.030/0.028 | (0,2) 0.748/0.759, 0.050/0.049 |
  (1,0) 0.630/0.659, 0.071/0.032 | (1,1) 0.821/0.849, 0.044/0.038 | (1,2) 1.063/1.092, 0.062/0.061 |
  (2,0) 0.756/0.819, 0.000/0.094 | (2,1) 0.946/1.000, 0.000/0.109 | (2,2) 1.238/1.288, 0.066/0.078 |
  (3,0) 1.047/0.961, 0.000/0.146 | (3,1) 1.039/1.135, 0.140/0.177 | (3,2) 1.372/1.432, 0.106/0.144.
- `lab/work/STATE.md` lines 591-593 say that B_PRIOR and G_SHAPE were re-estimated on the cache gr_x1 (front end with T^x) and written by r2_tables.py.
  The b0/tau listed there equal the code.

**Re-run (Step B).** Command (cwd `run/`, environment as above):
`/usr/bin/time -v python -B work/scripts/k21_front.py x1 > logs/k21_front_x1.txt 2> logs/k21_front_x1.err`
Exit 0, 1:51 wall. Input: `lab/work/r2/gr_x1` (read-only), `data/*_target.npz`, operator `run/operators/r2` (copy of `lab/operators/r2`).
- Section C, lines 18-29, and the test lines 30-32: identical to `lab/work/r2/k21_front_x1.txt`. `run/work/r2/k6_prior_b_x1.json` is byte-identical (`cmp`) to
  `lab/work/r2/k6_prior_b_x1.json`. All 24 B_PRIOR numbers are equal to the code (max |diff| 0.000 against the printed values).
- Sections A, B and D are identical. **Section E (lines 52-60) differs** from the lab's saved file. The re-run gives (s = -3: 94.17 / 96.17 / 92.84) and
  (s = ln 7: 1.97 / 3.54 / 3.19); the saved file gives (85.57 / 87.61 / 84.79) and (1.60 / 3.32 / 3.02). All 9 rows differ.
  Section E uses `particles.objects` of the operator in `operators/r2`. The lab's `operators/r2/particles.py` has mtime 2026-11-21 23:05:25.05,
  which is later than `k21_front_x1.txt` (23:05:18.16), and its source changed after that run. Section E does not enter B_PRIOR.

## 2. G_SHAPE (`writer/operator/particles.py:30-40`, comment "k21_shape.py x1")

**Source.** `lab/work/scripts/k21_shape.py`. Per cell (octaves 0-1 x 3 lengths), it pools x = (T - T0)/b over the 76 prior images. Only tissue grains count:
grains >= 8 px (dilation) from paint `mc_mask` and with `body == 0`. b is the image's shrunk scale `particles.tail_fit(v, cell)` with
`particles.SHRINK = True`, so **the result depends on the B_PRIOR in the operator imported from `operators/r2`**. The table is ln G at steps of 0.5 up to the last x with >= 20 grains.
The script prints the literal and dumps `work/r2/k21_G_<tag>.json` (4 decimals).

**Saved outputs and comparison (Step A).**
- `lab/work/r2/k21_shape_x1.txt` lines 9-14 (literal `G_SHAPE = {...}`): 120 of 120 entries are equal, and the 6 table lengths are equal (23, 23, 22, 15, 19, 18). Max |diff| 0.000.
- `lab/work/r2/k21_G_x1.json`: all equal at 3 decimals. Max |diff| 0.0005, which is the rounding.
- `lab/work/r2/k21_shape_b3.txt` lines 9-14, and the identical `k21_G_b3.json` and `k21_G.json` (no tag): **differ**.
  - Table lengths differ in 5 of 6 cells: code/b3 (0,0) 23/24, (0,2) 22/23, (1,0) 15/18, (1,1) 19/20, (1,2) 18/19. (0,1) is 23/23.
  - 111 of the 120 common entries differ at 3 decimals. Max |diff| 0.448, at (1,0) x = 7.0: code -6.479, b3 -6.031.
  - The full list of differing entries is in `writer_review/rerun/H6/stepA_compare.txt`. Entries equal at 3 decimals: x = 0 in all six cells,
    (0,1) x = 1.0, (0,2) x = 0.5, (1,1) x = 0.5. Every other common entry differs.
- File times: `k6_prior_b_x1.json` 23:05:18.149, `k21_shape_x1.txt`/`k21_G_x1.json` 23:05:24.933, `operators/r2/particles.py` 23:05:25.052.
  The script text does not show which B_PRIOR was in `operators/r2/particles.py` when `k21_shape.py x1` ran.

**Re-run (Step B).** Command (cwd `run/`):
`/usr/bin/time -v python -B work/scripts/k21_shape.py x1 > logs/k21_shape_x1.txt 2> logs/k21_shape_x1.err`
Exit 0, 0:25 wall. Input: `lab/work/r2/gr_x1` (read-only), `data/*_target.npz`, operator `run/operators/r2`. That copy holds B_PRIOR = the x1 values = the code's.
- `run/logs/k21_shape_x1.txt` is byte-identical (`diff`) to `lab/work/r2/k21_shape_x1.txt`. `run/work/r2/k21_G_x1.json` is byte-identical (`cmp`) to
  `lab/work/r2/k21_G_x1.json`. All 120 entries and all 6 lengths are equal to the code (max |diff| 0.000).

## 3. Q_NEW = 1.5/65 (`writer/operator/temporal.py:199`)

**Source.** `lab/work/scripts/k10_new.py`, run as `b3`, output in `lab/work/r2/k10_new_b3.txt`. `lab/work/scripts/k22_qnew.py` hard-codes `k, n = 1, 64`
(line 5) and states in its header that the counts come from `k10_new_b3.txt`. `lab/reports/FINAL_REPORT.md:258` gives 0 of 30 forward + 1 of 34 reversed.

**Data used (from the script text).** Registered pairs from `work/r2/k10_reg_b3.pkl`. Objects come from `objlib.load('b3', w)`: grain cache gr_b3, `particles.objects`
and `temporal` from `operators/r2`, with `region_mask` and `mc_mask` read from `data/<w>/<im>_target.npz`. Both are used, for the "in target region"
split and the paint column. All 38 women. Both directions: forward = recent body new, reversed = prior body gone.

**Saved output and comparison (Step A).** Rows with area >= 1 mm^2 and NFA_reg in (0, 0.01] in `lab/work/r2/k10_new_b3.txt`:
- NEW, lines 7 and 9: forward outside target regions 0/14 + 0/18 = **0/32**, reversed 1/15 + 0/19 = **1/34**.
- NEW' (one body is not two), lines 16 and 18: forward outside 1/14 + 1/18 = 2/32, reversed 1/15 + 0/19 = 1/34.
  The two forward NEW' bodies are lines 25-26: w18 MLO recent (2352,1946) 3.16 mm^2, NFA_reg 5.4e-08, and w18 CC recent (1974,1781) 2.94 mm^2, NFA_reg 8.4e-04.
  Both have paint 1 and target region 0. The reversed one is line 28: w10 CC prior (751,2891) 2.09 mm^2, NFA_reg 9.8e-05.
- FINAL_REPORT's 0 of 30 = NEW' 2/32 minus these two w18 bodies. 30 + 34 = 64 and k = 1, which gives (1 + 1/2)/(64 + 1) = 0.0230769 = `1.5/65` in the code. Equal.
- `lab/work/r2/k22_qnew.txt:1`: `Q_NEW = (1 + 1/2)/(64 + 1) = 0.0231`. Equal.
- The other saved output, `lab/work/r2/k10_new_x1.txt` lines 7, 9, 16 and 18, gives NEW forward outside 0/17 + 0/20 = 0/37 and reversed 1/19 + 0/21 = 1/40.
  NEW' forward outside is 1/17 + 1/20 = 2/37 (the same two w18 bodies, lines 26 and 29), and NEW' reversed is 1/40 (w10 CC prior, line 31).
  FINAL_REPORT:258 cites "0 of 37 and 1 of 40" and states the constant was not re-estimated. The code uses the b3 counts.

**Re-run (Step B).** Commands (cwd `run/`):
`/usr/bin/time -v python -B work/scripts/k10_new.py b3 > logs/k10_new_b3.txt 2> logs/k10_new_b3.err` (exit 0, 1:00 wall)
`python -B work/scripts/k22_qnew.py > logs/k22_qnew.txt 2> logs/k22_qnew.err` (exit 0)
- `k22_qnew`: output byte-identical to `lab/work/r2/k22_qnew.txt`. It has no data input.
- `k10_new b3`: the rows used for Q_NEW (lines 7-10 and 16-19, area >= 1 mm^2) are **identical** to the saved file: 0/14, 0/18, 1/15, 0/19, and NEW' 1/14, 1/18.
  So the re-run gives the same 0/32 (NEW') or 2/32 (NEW') and 1/34, and Q_NEW = 1.5/65.
- **Other parts differ** from `lab/work/r2/k10_new_b3.txt`:
  - line 1: 422 registered-pair answers vs 453.
  - Rows for area < 1 mm^2 (lines 3-6, 12-15). For example, line 3 gives 4/37 | 8/27 | 14/50 vs 8/42 | 10/31 | 16/53, and line 5 gives 2/9 vs 2/10 forward outside.
    FINAL_REPORT:260 quotes "2 of 10 forward and 2 of 12 reversed at 0.3-1 mm^2, 8 of 42 and 16 of 53 under 0.3 mm^2". The re-run gives 2 of 9 and 2 of 12, and 4 of 37 and 14 of 50.
  - In the body list, the S values differ for many bodies (e.g. w18 MLO recent (2005,2211) S 19.2 vs 26.6). The list has 44 vs 45 lines (w01 CC prior (2549,2787) is absent in the re-run).
  - `k10_new.py` scores objects with the current `operators/r2` code. The lab's `k10_new_b3.txt` has mtime 2026-11-21 20:52:25. The lab's `operators/r2/particles.py`
    (23:05:25), `temporal.py` (21:07:43) and `detect.py` (22:54:54) all have later mtimes.

## 4. SD_S = 3.9 (`writer/operator/temporal.py:38`)

**Source.** `lab/work/scripts/time14.py` writes `lab/work/time14.txt`. It uses pairs of individually significant particles (S >= ln 12) in triples, matched one-to-one
by `temporal.constellation` with NFA_match <= 1, in both directions. It prints 1.4826 MAD about the median of S_recent - S_prior.

**Data used (from the script text).** `time14.py` imports `time11.py` (sys.path `work/lab`, `work/scripts`, `operators/final`). `time11.py` imports `tv8.py` and
`evalreg.py`, and loads the round-1 caches `work/gr7/<w>_<im>.npz`, `work/gr7_SA_KsigD.pkl` and `work/grp7_KsigD.pkl`. `temporal.constellation`
comes from `operators/final`. `region_mask` is read from `data/<w>/<v>_recent_target.npz` (line 30), and is used only to split the printed rows. The "all" row
includes the pairs inside target regions. All 38 women.

**Saved output and comparison (Step A).** `lab/work/time14.txt:15`: `all: pairs 87 | ... | 1.4826 MAD about the median 3.91`. The code has 3.9.
The same file gives 3.80 inside target regions (58 pairs, line 16) and 4.68 elsewhere (29 pairs, line 17). A different estimate is in `lab/work/time13.txt:1`:
`SD_S = sqrt(3) x that = 11.90 | operator uses SD_S = 3.9`. FINAL_REPORT:252 cites it.

**Re-run (Step B).** Command (cwd `run/`):
`/usr/bin/time -v python -B work/scripts/time14.py > logs/time14.txt 2> logs/time14.err` (exit 0, 0:33 wall)
Inputs read: `lab/work/gr7/` (152 npz), `lab/work/gr7_SA_KsigD.pkl`, `lab/work/grp7_KsigD.pkl` (via symlinks, read-only), `data/` json/targets, and the
operator `run/operators/final`, a copy of the current `lab/operators/final`. That copy has mtimes 2026-11-21 23:17 to 2026-11-22 01:11, which is later than
`time14.txt` (2026-11-21 14:45). `constellation()` and TOL_T/RHO are textually identical in `lab/operators/final/temporal.py` and `lab/operators/round1/temporal.py`.
- `run/logs/time14.txt` is byte-identical (`diff`) to `lab/work/time14.txt`. It gives 3.91 (87 pairs) and is equal to the code's 3.9 at the code's precision.
- The re-run reuses the lab's cached round-1 pipeline outputs (gr7, SA, grp7). The particle scores in those caches were not recomputed.

## Not done
- The upstream caches used as inputs were not regenerated: grain caches gr_x1 and gr_b3, `k10_reg_b3.pkl`, and gr7/SA/grp7. The re-runs start from them.
- `r2_tables.py` was not run. The literals were compared directly instead.
- No re-run of `k21_front.py b3`, `k21_shape.py b3` or `k10_new.py x1`.
- Which B_PRIOR was in `lab/operators/r2/particles.py` at the moment `k21_shape.py x1` originally ran is not established. The re-run with the x1 B_PRIOR reproduces the saved output exactly.
- Early in the task two temporary md5 lists were written to `/tmp` (outside `writer_review/`) and deleted immediately after use.

## Write check
`find writer lab data organiser_run -newer writer_review/rerun/H6/.marker_start` returned 0 entries for each of the four directories after all runs.
No `__pycache__` was created in `lab/operators/r2/` (its directory mtime is still 2026-11-21 23:26:40).
