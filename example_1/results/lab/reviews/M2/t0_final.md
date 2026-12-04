# How the final operator depends on the tail threshold T0 when its tables are re-estimated (Reviewer M, round 2)

Question: S = -ln N - ln G_cell((T - T0)/b) should not depend on T0 as long as T0 lies in the tail. Here T0 is moved from 4 to 4.5
and 5.0. The two tables that depend on T0 (B_PRIOR = b0, tau per cell; G_SHAPE) are re-estimated with copies of the lab's own
scripts on the final cache `work/r2/gr_x1`, and the 38 women are re-run from that cache. Nothing else was changed and nothing was
tuned. The lab was only read. Scratch files are in `/tmp/M2/t0/`, scripts in `reviews/M2/t0_*`.

## 0. Summary

| T0 | missed regions | false regions | women missed | false women | regions on priors | calcification answers (mc) |
|---|---|---|---|---|---|---|
| 4.0 (lab, reproduced) | 5 | 14 | 0 | 2 (w12, w13) | 30 | 1306 |
| 4.5 | 4 | 11 | 0 | 2 (w12, w13) | 27 | 1279 (1262 shared with T0 = 4) |
| 5.0 | 5 | 13 | 0 | 3 (w12, w13, w32) | 26 | 1290 (1240 shared with T0 = 4) |
| 6.0 | skipped: the lab's estimator cannot produce b0 for a scoring cell (see §5) | | | | | |
| < 4 | not done: the cache does not hold the front end that T0 < 4 needs (see §5) | | | | | |

- **Score changes, S(T0') - S(4), for objects that are answers (S >= ln 7) in either run:**
  - Objects without a body (the scores the model talks about):
    - T0 = 4.5: median -0.01, quartiles -0.24 / +0.09, 5–95 % -0.60 / +0.58, max |dS| 1.1.
    - T0 = 5.0: median -0.11, quartiles -0.36 / +0.13, 5–95 % -0.62 / +0.61, max |dS| 1.2.
  - Objects with a body: the median change is 0, because the body sharpness S_G does not depend on T0. Where a grain score sets the
    object's score, the change reaches -3.9 / +2.5 (4.5) and -4.9 / +3.2 (5.0). All of these are at S >= 11, where G is extrapolated.
  - Near the threshold (S in [ln 7, 4)) the 5–95 % range is about ±0.5 and max |dS| is 1.0–1.1.
- **Calibration (fine objects ≥ 8 px from paint with S ≥ ln 7, per image, recent images of the 19 women without target regions):**
  0.37 (T0 = 4) / 0.42 (4.5) / 0.42 (5.0), each ± 0.10. The bound is 0.86. The calibration holds at all three T0.
- **Regions:** 9 answer regions change at T0 = 4.5 and 11 at T0 = 5.0. Every change is either a marginal region (score ≤ 1.5) or a
  change of time-rule or registration state. The one target that changes is w08 CC_recent: found at 4.5 (score 4.21), missed at 4 and
  5. The cause is the registration NFA of the CC pair: 1.47 at T0 = 4, 0.84 at 4.5, 11.4 at 5.0, against EPS_GROUP = 1. This is the
  instability of the registration decision that the lab itself names in STATE.md (K21shape).

## 1. Sanity check: the unmodified operator reproduces the lab's result

- `/tmp/M2/t0/op_base` is a verbatim copy of `operators/final` (`diff -r` reports no difference). `operators/final` differs from
  `work/r2/op_F` only in docstrings and the `if __name__ == 'operator'` import guard in operator.py.
- `eval_base.txt` is identical to `work/r2/eval_FINAL.txt` line for line, except the timing line (1 s per woman from the cache here;
  the lab's 44 s was a from-scratch run): 5 missed / 14 false / 0 women missed / 2 false women ['w12','w13'] / 30 regions on priors.
  The same 14 false regions with the same scores; strokes 14/518, 324/536, 88/118, 148/158; 648 answers on paint, 658 away.
- The output pickles are identical to `work/r2/out_FINAL` for all 152 images: all 38826 mc rows and all 78 regions.
- (I first created `/tmp/M2/op_base` as instructed. Other helpers of Reviewer M were writing into `/tmp/M2/` and `reviews/M2/` at the
  same time, so I moved everything of this task into `/tmp/M2/t0/` and prefixed my scripts `t0_`.)

## 2. Where T0 and TB are defined and used (operators/final)

- `particles.py:19` `T0 = 4.0`. It is used in:
  - `tail_fit(v, t0=T0, cell)`: the default is **bound when the function is defined**. Patching `particles.T0` after import would
    therefore leave N and b at 4 while the excess uses T0'. The lab's `r2_run.py` override rewrites the source, so it would be correct
    too, but I edited the copies' files directly.
  - `score()`: `(v - T0)/b`.
  - The lab's estimators use it through `particles.T0` and through `tail_fit`'s default.
- `detect.py:15` `TB = 4.0`:
  - `detect.py:190`: the second-fibre correction (CROSS) of T_L is computed only for grains with W >= TB.
  - `detect.py:214`: bodies and seeds (columns G, body, sy, sx) are computed only for grains with W >= TB.
  - `particles.py:135`: `objects()` takes as candidates only grains with W >= TB.
  - TB was not changed: it is a front-end constant. For T0 >= 4 it is consistent, because T_L <= W, so every grain with T >= T0 has
    W >= TB and carries the CROSS-corrected T, its body and its seed.
- No other module refers to T0, TB or the per-cell fits.

## 3. Re-estimating the tables: scripts, verification at T0 = 4, and what was changed

These are copies of the lab's scripts. Each one starts with a comment that lists its changes against the original.
- `t0_k21_front.py` (copy of `work/scripts/k21_front.py`):
  - T0 is a parameter and must be one of the script's own grid T0S = (3, 3.5, 4, 4.5, 5, 6).
  - The per-image N and b used for the prior (section C: median b over the 76 priors with N >= 30, tau after removing sampling) are
    taken at T0 instead of at the grid index of 4.0. So are the counts of section A and the threshold of section D.
  - Imports come from the operator copy. The JSON goes to scratch.
  - Section E (object calibration, a diagnostic that needs the tables being estimated) is dropped. The calibration is
    `t0_k21_calib.py`.
- `t0_k21_shape.py` (copy of `k21_shape.py`): imports the copy's particles. So it uses the copy's T0 and the B_PRIOR just written into
  it, which is the lab's order (STATE.md, K15 build: k21_front → r2_tables prior → k21_shape → r2_tables shape). JSON to scratch.
- `t0_r2_tables.py` (copy of `r2_tables.py`): reads the scratch JSON and writes only into `/tmp/M2/t0/...`. The literal is formatted
  exactly as by the lab's script.
- `t0_k21_calib.py` (copy of `k21_calib.py`): imports from the operator copy.
- `t0_run.py` / `t0_eval.py` / `t0_evalreg.py` (copies of `r2_run.py` / `r2_eval.py` / `work/lab/evalreg.py`): the only changes are
  the output directory `/tmp/M2/t0/out_<tag>`, and the target cache is never written into the lab (it is read from
  `work/r2/targets_cache.pkl`).

**Verification at T0 = 4: all four checks reproduce the lab exactly.**
- `prior_T4.0.json` equals `work/r2/k6_prior_b_x1.json` exactly (all 12 cells, max |diff| 0.0).
- `G_T4.0.json` equals `work/r2/k21_G_x1.json` exactly (same lengths and values).
- Writing both tables with `t0_r2_tables.py` into a copy of `operators/final/particles.py` gives a text-identical file.
- `t0_k21_calib.py` on `op_base` reproduces `work/r2/k21_calib_x1.txt` line for line.

**One failure of the lab's procedure at T0 = 4.5 and 5.0:**
- `k21_front` writes no (b0, tau) for a cell with fewer than 10 prior images with N >= 30 above T0. At 4.5 this happens for cell
  (3, T8); at 5.0 for cells (2, T8) and (3, T8). The lab's `r2_tables.py` then stops with `KeyError`, so the variant cannot be built
  without a decision.
- My decision: `t0_r2_tables.py` keeps the lab's T0 = 4 value for such a cell only if the cell is in octave 2 or 3 (otherwise it
  asserts), and prints which cells.
- Why this changes no output: with COARSE = 'body', `objects()` sets S = -inf for octaves >= 2. B_PRIOR of those cells is only read so
  that `score()` can run.
- Check: on w01 and w23 (8 images), multiplying octave 2–3 b0 by 2 with tau 0.5 leaves `objects()` bit-identical.

**Diff of the operator copies against `operators/final`.** Only `particles.py` differs. These diffs are the whole change:
```
--- operators/final/particles.py   +++ /tmp/M2/t0/op_T4.5/particles.py
19c19   T0 = 4.0  ->  T0 = 4.5
B_PRIOR = {(0, 0): (0.487, 0.000), (0, 1): (0.589, 0.037), (0, 2): (0.703, 0.066),
           (1, 0): (0.615, 0.071), (1, 1): (0.794, 0.000), (1, 2): (1.029, 0.062),
           (2, 0): (0.795, 0.000), (2, 1): (0.949, 0.000), (2, 2): (1.185, 0.000),
           (3, 0): (1.047, 0.000), (3, 1): (1.158, 0.122), (3, 2): (1.407, 0.038)}   # ... (k21_front.py x1, T0 = 4.5 (reviews/M2/t0_k21_front.py))
G_SHAPE = {(0, 0): (0.000, -0.503, -1.013, -1.521, -2.024, -2.533, -3.030, -3.506, -3.916, -4.327, -4.713, -4.993, -5.297, -5.616, -5.911, -6.146,
                   -6.406, -6.558, -6.804, -6.954, -7.131, -7.346, -7.569),
           (0, 1): (0.000, -0.500, -1.009, -1.526, -2.053, -2.574, -3.078, -3.561, -4.044, -4.490, -4.894, -5.306, -5.638, -5.953, -6.205, -6.514,
                   -6.777, -7.074, -7.414, -7.787, -8.005, -8.284, -8.674),
           (0, 2): (0.000, -0.501, -1.012, -1.521, -2.035, -2.538, -3.025, -3.505, -3.968, -4.425, -4.858, -5.220, -5.589, -5.971, -6.387, -6.806,
                   -7.125, -7.485, -7.767, -8.217, -8.748, -9.153),
           (1, 0): (0.000, -0.529, -1.034, -1.525, -1.986, -2.457, -2.889, -3.282, -3.703, -4.069, -4.479, -5.045, -5.318, -5.695),
           (1, 1): (0.000, -0.509, -1.017, -1.514, -1.996, -2.477, -2.934, -3.352, -3.732, -4.205, -4.628, -4.969, -5.346, -5.788, -6.227, -6.550,
                   -6.761, -6.992),
           (1, 2): (0.000, -0.506, -1.024, -1.540, -2.034, -2.517, -2.964, -3.451, -3.911, -4.361, -4.789, -5.204, -5.597, -6.024, -6.349, -6.785,
                   -7.281, -7.853)}   # k21_shape.py x1, T0 = 4.5 (reviews/M2/t0_k21_shape.py)

--- operators/final/particles.py   +++ /tmp/M2/t0/op_T5.0/particles.py
19c19   T0 = 4.0  ->  T0 = 5.0
B_PRIOR = {(0, 0): (0.494, 0.063), (0, 1): (0.578, 0.049), (0, 2): (0.696, 0.059),
           (1, 0): (0.700, 0.096), (1, 1): (0.813, 0.064), (1, 2): (1.013, 0.047),
           (2, 0): (0.756, 0.000), (2, 1): (0.930, 0.075), (2, 2): (1.158, 0.090),
           (3, 0): (1.047, 0.000), (3, 1): (1.255, 0.000), (3, 2): (1.432, 0.109)}   # ... (k21_front.py x1, T0 = 5.0 (reviews/M2/t0_k21_front.py))
G_SHAPE = {(0, 0): (0.000, -0.518, -1.033, -1.545, -2.066, -2.533, -2.958, -3.389, -3.718, -4.058, -4.362, -4.706, -4.983, -5.196, -5.416, -5.655,
                   -5.889, -6.000, -6.231, -6.482),
           (0, 1): (0.000, -0.505, -1.020, -1.532, -2.040, -2.517, -2.994, -3.450, -3.868, -4.296, -4.629, -4.960, -5.250, -5.497, -5.807, -6.051,
                   -6.409, -6.689, -7.013, -7.308, -7.644),
           (0, 2): (0.000, -0.503, -1.016, -1.518, -2.009, -2.493, -2.960, -3.410, -3.860, -4.259, -4.636, -4.989, -5.352, -5.811, -6.228, -6.519,
                   -6.817, -7.212, -7.582, -8.136),
           (1, 0): (0.000, -0.557, -1.098, -1.618, -2.129, -2.571, -3.003, -3.421, -4.095, -4.389, -4.848),
           (1, 1): (0.000, -0.517, -1.028, -1.523, -2.007, -2.471, -2.873, -3.323, -3.778, -4.171, -4.541, -4.974, -5.413, -5.776, -5.958, -6.246),
           (1, 2): (0.000, -0.504, -1.011, -1.503, -1.973, -2.421, -2.896, -3.337, -3.766, -4.199, -4.612, -5.006, -5.397, -5.744, -6.136, -6.646,
                   -7.157)}   # k21_shape.py x1, T0 = 5.0 (reviews/M2/t0_k21_shape.py)
```
- The cells kept at their T0 = 4 value are (3, 0) at T0 = 4.5, and (2, 0) and (3, 0) at T0 = 5.0. They are in octaves 2–3 and change
  no output.
- The comment line of each table differs as shown.
- Exact full diffs: `diff -r -x __pycache__ operators/final /tmp/M2/t0/op_T4.5` (and `op_T5.0`).

## 4. Results

### 4.1 Per cell: b0, tau, and ln G at x = 5 and x = 10 (exponential: -5, -10)

| cell | T0 = 4.0: b0 / tau / lnG(5) / lnG(10) | T0 = 4.5 | T0 = 5.0 |
|---|---|---|---|
| (0, T8)  | 0.519 / 0.020 / -5.15 / -7.98  | 0.487 / 0.000 / -4.71 / -7.13  | 0.494 / 0.063 / -4.36 / -6.69* |
| (0, T15) | 0.639 / 0.030 / -5.33 / -8.79  | 0.589 / 0.037 / -4.89 / -8.01  | 0.578 / 0.049 / -4.63 / -7.64  |
| (0, T30) | 0.748 / 0.050 / -5.20 / -9.23  | 0.703 / 0.066 / -4.86 / -8.75  | 0.696 / 0.059 / -4.64 / -8.54* |
| (1, T8)  | 0.630 / 0.071 / -4.74 / -9.09* | 0.615 / 0.071 / -4.48 / -8.54* | 0.700 / 0.096 / -4.85 / -9.46* |
| (1, T15) | 0.821 / 0.044 / -4.86 / -8.54* | 0.794 / 0.000 / -4.63 / -7.89* | 0.813 / 0.064 / -4.54 / -7.84* |
| (1, T30) | 1.063 / 0.062 / -4.96 / -9.21* | 1.029 / 0.062 / -4.79 / -9.22* | 1.013 / 0.047 / -4.61 / -8.92* |

- \* x = 10 lies beyond the tabulated range of G. There ln G is the lab's linear continuation with the slope of the last two units.
- Tabulated x_max per cell, in the order (0, T8), (0, T15), (0, T30), (1, T8), (1, T15), (1, T30):
  - T0 = 4: 11.0 / 11.0 / 10.5 / 7.0 / 9.0 / 8.5
  - T0 = 4.5: 11.0 / 11.0 / 10.5 / 6.5 / 8.5 / 8.5
  - T0 = 5: 9.5 / 10.0 / 9.5 / 5.0 / 7.5 / 8.0
- Pooled tissue grains above T0 for G (octave 0): 102k / 270k / 369k at T0 = 4, 39k / 123k / 189k at 4.5, 14k / 52k / 92k at 5.
- Reading:
  - b0 falls 4–9 % in octave 0 from T0 = 4 to 4.5, then stays. This is the lab's own "plateau" figure (b(4.5)/b(4) = 0.93–0.94 in
    octave 0).
  - Read in units of the cell's own scale, the re-fitted shape at a fixed x is **lighter-tailed nearer the exponential** at higher T0.
    ln G(5) moves from about -5.2 to -4.4 / -4.6 in octave 0. ln G(10) moves from -8.0 / -8.8 / -9.2 to -6.7 / -7.6 / -8.5.
  - The x of a given grain also changes with T0 (x' = (T - T0')/b0'), so the score change is the combination of the two. That
    combination is what §4.4 measures.
  - tau hits 0 in two cells at T0 = 4.5, (0, T8) and (1, T15). The weight of the image's own b is then 0, so b = b0. This comes from
    the estimator (sampling part ≥ observed spread), not from a decision.
  - The lab's residual check "ln b ~ N(ln b0, tau² + 1.44²/N)" on the recent images worsens: sd 1.05 / 1.13 / 1.16; share with
    |z| > 3 is 0.004 / 0.015 / 0.015.

### 4.2 Error counts and regions

| T0 | missed | false | women missed | false women | on priors |
|---|---|---|---|---|---|
| 4.0 | 5 | 14 | 0 | 2 (w12, w13) | 30 |
| 4.5 | 4 | 11 | 0 | 2 (w12, w13) | 27 |
| 5.0 | 5 | 13 | 0 | 3 (w12, w13, w32) | 26 |

How the tables below were built:
- Answer regions were matched within 40 px (2.8 mm) on the same image.
- "Score at T0 = 4" and "Score at variant" give the region's score, or "–" when that run has no answer region there. The output keeps
  only regions ≥ REGION_THRESHOLD = 0.
- The last column says what the run without the region has at that place: the group's score without time rules (`operator.INFO`), the
  frame-rule dismissals, the registered rule, and the registration NFA and m.
- "Target" means within 2 mm of a target region (the rule of `evalreg`).

**T0 = 4.5 vs 4** (9 changes):

| ± | woman image | (y, x) | score at T0 = 4 | score at T0 = 4.5 | target? | in the run without it |
|---|---|---|---|---|---|---|
| − | w02 MLO_recent | (225, 481) | 0.66 | – | no | no group ≥ 0 without time rules; reg NFA 26.5 |
| − | w05 CC_prior | (1963, 1388) | 0.09 | – | prior | no group ≥ 0 |
| + | **w08 CC_recent** | (2806, 1210) | – | **4.21** | **target** | at T0 = 4 the same group (final 4.23 without time rules) is dismissed by the frame rule *old*: reg NFA 1.47 > 1, so unregistered. At 4.5 NFA 0.84, registered, group new (n_old 0, n_new 3) |
| − | w12 CC_recent | (3320, 2846) | 0.13 | – | no | group still there (0.13 without time rules); registered rule: unchanged → dismissed |
| − | w12 MLO_recent | (2566, 2646) | 0.63 | – | no | no group ≥ 0; reg NFA 3.51 |
| − | w23 CC_prior | (1455, 2663) | 0.85 | – | prior | no group ≥ 0 |
| − | w23 MLO_prior | (689, 2231) | 0.85 | – | prior | no group ≥ 0 |
| − | w34 CC_recent | (2069, 1566) | 3.09 | – | no | no group ≥ 0; reg NFA 6.12 (m 2) |
| + | w34 CC_recent | (2881, 1642) | – | 3.14 | no | no group ≥ 0 at T0 = 4; reg NFA 1.15 |

- Matched answer regions: 71. Score change median +0.005, quartiles 0.000 / +0.031, max |change| 1.42.
- Matched regions with |change| > 0.5:
  - w07 MLO_recent 10.56 → 11.58
  - w08 MLO_recent 2.79 → 4.21 (the pair with the new CC region)
  - w14 CC/MLO_prior 4.68 → 3.50
  - w15 CC_recent 10.48 → 9.25
  - w21 CC/MLO_recent 8.03 → 8.79

**T0 = 5.0 vs 4** (11 changes):

| ± | woman image | (y, x) | score at T0 = 4 | score at T0 = 5 | target? | in the run without it |
|---|---|---|---|---|---|---|
| − | w02 MLO_recent | (225, 481) | 0.66 | – | no | no group ≥ 0; reg NFA 2.52 |
| − | w03 CC_prior | (1773, 866) | 0.54 | – | prior | no group ≥ 0 |
| − | w03 MLO_prior | (2558, 840) | 0.54 | – | prior | no group ≥ 0 |
| − | w08 CC_prior | (2633, 1140) | 0.52 | – | prior | no group ≥ 0 |
| − | w12 CC_recent | (3320, 2846) | 0.13 | – | no | group 0.16 without time rules; registered rule: unchanged → dismissed |
| − | w12 MLO_recent | (2566, 2646) | 0.63 | – | no | no group ≥ 0; reg NFA 3.51 |
| + | w13 CC_recent | (1893, 1041) | – | 0.10 | no | no group ≥ 0 at T0 = 4 |
| − | w14 CC_prior | (1344, 713) | 1.54 | – | prior | no group ≥ 0 |
| − | w31 MLO_prior | (918, 2826) | 1.14 | – | prior | no group ≥ 0 |
| + | w32 CC_recent | (2299, 2189) | – | 0.07 | no (**w32 becomes a false woman**) | at T0 = 4 no group ≥ 0 (the registered rule saw it at 0.30, not unchanged) |
| + | w32 CC_prior | (2519, 2141) | – | 0.08 | prior | no group ≥ 0 |

- Matched answer regions: 70. Score change median 0.000, quartiles -0.085 / +0.058, max |change| 2.45.
- Matched regions with |change| > 0.5:
  - w07 MLO_recent 10.56 → 11.63
  - **w13 CC_recent (3089, 56) 2.05 → 0.60** (still false)
  - w14 CC/MLO_recent 17.72 → 16.47
  - w14 CC/MLO_prior 4.68 → 3.35
  - w15 CC_recent 10.48 → 9.26
  - w17 CC/MLO_recent 5.96 → 6.69
  - w21 CC/MLO_recent 8.03 → 10.48
  - w21 MLO_prior 4.03 → 2.82
  - w23 CC/MLO_prior 0.85 → 1.65
  - w25 CC/MLO_recent 19.19 → 18.48
  - w31 CC_prior 1.14 → 0.47
- w08 CC_recent is missed again at T0 = 5: reg NFA 11.4 with m 2, so unregistered.

### 4.3 Calcification answers (mc ≥ mc_threshold = ln 7)

"Common" means the same place within 1 px in both runs.

| image class | T0 = 4 | T0 = 4.5 (common, lost, new) | T0 = 5.0 (common, lost, new) |
|---|---|---|---|
| CC_recent | 371 | 372 (366, −5, +6) | 389 (362, −9, +27) |
| MLO_recent | 407 | 393 (391, −16, +2) | 390 (385, −22, +5) |
| CC_prior | 258 | 251 (248, −10, +3) | 250 (242, −16, +8) |
| MLO_prior | 270 | 263 (257, −13, +6) | 261 (251, −19, +10) |
| all | 1306 | 1279 (1262, −44, +17) | 1290 (1240, −66, +50) |

Strokes found:
- T0 = 4.5: <0.3 mm 13/518, 0.3–1 mm 325/536, 1–1.5 mm 88/118, ≥1.5 mm 148/158. Answers on paint 647, away 632.
- T0 = 5.0: 14/518, 325/536, 87/118, 148/158. On paint 646, away 644.
- T0 = 4: 14, 324, 88, 148. On paint 648, away 658.

### 4.4 Score change S(T0') − S(4) of objects with S ≥ ln 7 in either run

These are `particles.objects` on the cache, all 152 images, matched by the object's place and kind. No object lost its row (SMIN).

| | T0 = 4.5 | T0 = 5.0 |
|---|---|---|
| objects with S ≥ ln 7 (base / variant) | 972 / 966 | 972 / 960 |
| fine (no body), n | 136 | 142 |
| fine: median | −0.014 | −0.107 |
| fine: quartiles | −0.237 / +0.091 | −0.359 / +0.126 |
| fine: 5 % / 95 % | −0.595 / +0.584 | −0.622 / +0.609 |
| fine: min / max | −1.12 / +1.04 | −1.21 / +0.99 |
| fine: share \|dS\| > 0.5 / > 1 | 0.169 / 0.015 | 0.218 / 0.007 |
| with body, n | 849 | 850 |
| with body: median, quartiles | 0 (0 / 0) | 0 (0 / 0) |
| with body: 5 % / 95 % | −0.68 / +0.70 | −0.90 / +0.53 |
| with body: min / max | −3.93 / +2.53 | −4.89 / +3.23 |
| all: median, quartiles | 0.000 (−0.023 / 0.000) | 0.000 (−0.086 / 0.000) |
| all: 5 % / 95 % | −0.644 / +0.653 | −0.856 / +0.550 |

The same change by band of max(S(4), S(T0')), all objects:

| band | T0 = 4.5: n, 5–95 %, max \|dS\| | T0 = 5.0 |
|---|---|---|
| [ln 7, 4) | 349, −0.41 / +0.47, 1.03 | 356, −0.55 / +0.49, 1.10 |
| [4, 6) | 175, −0.50 / +0.53, 1.12 | 177, −0.71 / +0.49, 1.21 |
| [6, 10) | 175, −0.87 / +1.02, 1.65 | 173, −1.13 / +0.84, 1.68 |
| [10, ∞) | 286, −1.11 / +0.96, 3.93 | 286, −1.32 / +0.55, 4.89 |

- The 12 largest changes are all bodies whose score is set by a grain far in the tail (S(4) = 11.6–39.5), well above their own S_G.
  Examples: w18 MLO_recent (2043, 1850) 33.44 → 29.93 (4.5) → 28.54 (5.0); w34 MLO_recent (3266, 1943) 28.04 → 24.11 (4.5).
- These scores lie where G is extrapolated, and the tabulated range shrinks with T0 (§4.1).
- None of the 12 is near ln 7. An answer flips only through the near-threshold band, where the 5–95 % range is about ±0.5.

### 4.5 Calibration

This is the lab's check (`k21_calib.py`, K21 row = the operator's score). It counts fine objects ≥ 8 px from paint, as a mean per image.

| material | T0 | S ≥ 0 | S ≥ ln 7 (± se) | S ≥ 4 | images with ≥ 1 at ln 7 |
|---|---|---|---|---|---|
| recent, 19 women without target regions (38 images) | 4.0 | 3.66 | 0.37 ± 0.10 | 0.08 | 11 |
| | 4.5 | 3.42 | 0.42 ± 0.10 | 0.08 | 13 |
| | 5.0 | 3.63 | 0.42 ± 0.10 | 0.08 | 13 |
| bound 6 exp(−s) | | 6.00 | 0.86 | 0.11 | |
| recent, 19 women with target regions | 4.0 / 4.5 / 5.0 | 5.26 / 5.00 / 4.76 | 0.92 / 0.84 / 0.82 | 0.18 / 0.13 / 0.16 | 18 / 18 / 17 |
| priors (fit material) | 4.0 / 4.5 / 5.0 | 4.64 / 4.53 / 4.42 | 0.70 / 0.64 / 0.61 | 0.07 / 0.09 / 0.08 | 36 / 33 / 33 |

- For comparison, the same script's exponential tail with shrunk b (K6 row) on the first material, at ln 7: 1.39 / 1.95 / 1.97. The
  pooled shape removes most of the T0 dependence that the exponential tail has in the count.
- Objects with a body at ln 7 (first material): 2.05 / 2.03 / 2.05.
- Full tables: `/tmp/M2/t0/k21_calib_T{4.0,4.5,5.0}.txt`.

## 5. What was not done, and why

**T0 < 4: not done.** The cache is not what the brief assumed:
- It holds **every** grain with dynamics ≥ H0 = 2.5, so W ≥ 2.5. In w01, about 77 % of the grains have W < 4.
- But the front end treated W < TB = 4 grains differently. For them T_L has **no second-fibre correction** (CROSS is applied only to
  the first nb grains, those with W ≥ TB; detect.py:190–193).
- They have no body and no seed (G, body, sy, sx = 0; detect.py:214).
- `objects()` admits only W ≥ TB as candidates.
- So a tail started below 4 from this cache would mix corrected and uncorrected T. Grains with T in [T0, 4) would enter N and b but
  could never become objects.
- Doing it in the lab's way needs TB ≤ T0, which means recomputing the front end. That is forbidden, so this variant was skipped.
- Side remark: the lab's own `k21_front` section B reports b at T0 = 3 and 3.5 from this cache. Those numbers mix the two kinds of T.
- (For T0 ≥ 4 the cache is complete: T_L ≤ W, max(T − W) = 0 in the cache, so every grain with T ≥ T0 has W ≥ 4.)

**T0 = 6.0: skipped.** `t0_k21_front.py x1 6.0` was run (`/tmp/M2/t0/k21_front_T6.0.txt`):
- Cell (1, T8), a scoring cell, has only **1** prior image with N ≥ 30 above 6. The lab's estimator gives no b0/tau for it.
- Cell (0, T8) is estimated on only 25 of 76 priors (tau 0.40).
- 100 of 456 octave-0 image-cells and 162 of 456 octave-1 image-cells have fewer than 30 grains above 6.
- The script then crashes in its residual diagnostic on the missing cell.
- Building the variant would need a new rule for a scoring cell, which is outside "change nothing but T0". So 6.0 is not reported.
- The copy `/tmp/M2/t0/op_T6.0` has only T0 changed and no tables written.

## 6. Caveats

- Two regions per woman pair are linked: a view pair raises both scores. The w08 MLO change (2.79 → 4.21) follows from the CC region.
- The largest consequence of T0 is through the **registration** of exams (w08 CC; w12, w34 places). That decision sits at its
  threshold for several pairs, and a small change in object scores moves the landmark set. This is not a property of the tail model.
- "–" in the region tables means no answer region. The sub-threshold score is not stored by the harness. The last column gives what
  the operator logs instead.
- The fallback for coarse cells (§3) is the only departure from the lab's scripts that affects a written table. I checked that it
  changes no output.
- All runs use the cache `gr_x1`, which the lab built from scratch with the final front end. The lab's own from-scratch equivalence
  check is H1 in STATE.md.
- Section E of `k21_front` was dropped in my copy (diagnostic only; it does not enter B_PRIOR).

## 7. Exact commands

All commands were run from `/lab`, with `PYTHONDONTWRITEBYTECODE=1`, using at most 3 processes.
```
cp -r operators/final /tmp/M2/t0/op_base                      # verbatim copy
reviews/M2/t0_runset.sh base /tmp/M2/t0/op_base 2             # 38 women (t0_run.py ... x1 wNN opdir=...) + t0_eval.py -> /tmp/M2/t0/eval_base.txt
python reviews/M2/t0_k21_front.py x1 4.0 /tmp/M2/t0/op_base /tmp/M2/t0/prior_T4.0.json > /tmp/M2/t0/k21_front_T4.0.txt
python reviews/M2/t0_k21_shape.py x1 /tmp/M2/t0/op_base /tmp/M2/t0/G_T4.0.json > /tmp/M2/t0/k21_shape_T4.0.txt
#   compare with work/r2/k6_prior_b_x1.json, work/r2/k21_G_x1.json (exact); writer check:
cp operators/final/particles.py /tmp/M2/t0/chk/particles.py
python reviews/M2/t0_r2_tables.py /tmp/M2/t0/prior_T4.0.json prior /tmp/M2/t0/chk/particles.py x1
python reviews/M2/t0_r2_tables.py /tmp/M2/t0/G_T4.0.json shape /tmp/M2/t0/chk/particles.py x1
diff /tmp/M2/t0/chk/particles.py operators/final/particles.py  # identical
python reviews/M2/t0_k21_calib.py x1 /tmp/M2/t0/op_base > /tmp/M2/t0/k21_calib_T4.0.txt   # = work/r2/k21_calib_x1.txt
reviews/M2/t0_variant.sh 4.5                                   # copy, T0 edit, k21_front -> r2_tables prior -> k21_shape -> r2_tables shape,
reviews/M2/t0_variant.sh 5.0                                   #   k21_calib, 38 women, eval  (all in /tmp/M2/t0/)
python reviews/M2/t0_k21_front.py x1 6.0 /tmp/M2/t0/op_T6.0 /tmp/M2/t0/prior_T6.0.json   # T0 = 6 attempt (fails, see §5)
python reviews/M2/t0_analyse.py base T4.5 T5.0 > /tmp/M2/t0/analyse.txt                  # §4.1–4.4
python reviews/M2/t0_extremes.py base T4.5 ; python reviews/M2/t0_extremes.py base T5.0  # largest dS, bands
```
- Outputs: `/tmp/M2/t0/out_{base,T4.5,T5.0}/`, `eval_*.txt`, `k21_{front,shape,calib}_T*.txt`, `prior_T*.json`, `G_T*.json`,
  `analyse.txt`.
- Scripts: `reviews/M2/t0_run.py`, `t0_eval.py`, `t0_evalreg.py`, `t0_k21_front.py`, `t0_k21_shape.py`, `t0_k21_calib.py`,
  `t0_r2_tables.py`, `t0_runset.sh`, `t0_variant.sh`, `t0_analyse.py`, `t0_extremes.py`.
