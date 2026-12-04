# Tail shapes and c on the writer's operator (review check, 2026-11-29)

All files written are under `writer_review/tailshape/`. Lab and writer files were only read. Commands were run with `python3 -B` and at most 2 worker processes.

## Scripts
- `ts_est.py`: the labelled estimator of `lab/work/r3/tailshape.py` lines 44-63 (`prof_lab` plus the pooling loop), with the logic copied exactly. Frames: the 185 with `labels.layout('r3').registered(f)`. Points: rows with T[:,3]==k and T[:,4]==b, value T[:,5+k], kept only if `labels.point_labels(...)==0`. A list needs n >= 30. Tail: m = ceil(max(40, 0.3 n)) - 1, t = x_(m+1), positive excesses only, r0 >= 10, no censoring. The profile Weibull log-likelihood is summed over frames and maximised on the grid 0.5:0.01:2.5. On top of the lab's estimator, I added a bootstrap over the 185 frames (B=200, seed 20261129; the sd and 2.5-97.5% interval of the argmax). The input is either a lab cache (`cache:fin2`, read in place) or a directory of s04 pickles (`dir:...`).
- `code/`: copies of the repro `lab.py`, `labels.py`, `layout_tools_r2/r3.py` and `tailshape.py`, with `lab.OUT` pointed at `writer_review/tailshape/out`. The layouts pickle and the targets are read in place.
- `c_check.py tables`: checks `candidates()` against the stored T, and the fin2 cache against `run_lab_final`. `c_check.py sweep c...`: runs `infer(T_stored, names, shape, dict(PARAMS, unit_c=c), return_all=True)` on all 217 frames and computes sum sigmoid(Lc) / sum sigmoid(L_sensor).
- I ran `writer/scripts/s12_unit_c.py` unmodified on `run_w2` and `run_lab_final`.
- Outputs are in `out/`: `ts_*.txt/.pkl`, `log_fin2.txt`, `tables_check.txt`, `s12_*.txt`, `csweep_*.txt` and `log_sweep.txt`.

## Table checks
- `candidates()` from `writer/operator/model.py` reproduces the stored `run_w2` T exactly (up to row order) on f0001-f0003 (3081, 3083 and 3081 rows).
- Lab cache `fin2.pkl` against `run_lab_final/*.pkl` 'T': identical as row sets in 217/217 frames (max abs diff 0). Both have the same format: 7 columns, names ['V','Th']. The only difference is row order, and the estimator does not depend on it.
- `infer()` on the stored `run_w2` T with unit_c=2.83 reproduces the stored 'mines' exactly in 217/217 frames (max abs diff 0).

## Step 2: sanity check (lab statistics)
On both fin2 and run_lab_final: V 1.01 1.03 1.04 1.10, Th 1.11 1.08 1.02 1.09. This matches the writer's re-estimate on fin2. These are the values in the writer's PARAMS.

## Step 3: writer's operator (run_w2, ring_border='arc'), 185 lists per row

| stat band | k (argmax) | k in PARAMS | l(argmax) - l(PARAMS) | bootstrap sd | bootstrap 95% |
|---|---|---|---|---|---|
| V 0  | 1.01 | 1.01 | 0     | 0.0058 | 1.00-1.02 |
| V 1  | 1.03 | 1.03 | 0     | 0.0056 | 1.02-1.04 |
| V 2  | 1.04 | 1.04 | 0     | 0.0066 | 1.03-1.05 |
| V 3  | **1.09** | 1.10 | 0.552 | 0.0073 | 1.08-1.11 |
| Th 0 | 1.11 | 1.11 | 0     | 0.0098 | 1.09-1.13 |
| Th 1 | **1.07** | 1.08 | 0.421 | 0.0091 | 1.06-1.09 |
| Th 2 | 1.02 | 1.02 | 0     | 0.0074 | 1.01-1.03 |
| Th 3 | **1.08** | 1.09 | 1.304 | 0.0066 | 1.07-1.09 |

Three of the eight estimates differ from PARAMS, each by -0.01: V3, Th1 and Th3. The Th values on the writer's operator come out as 1.11 1.07 1.02 1.08, which are the lab's original (base) values. The V values are also affected by 'arc', because the V profiles change too, although only V3 moves on the grid.

Pooled profile log-likelihood at ±1 and ±2 grid steps, relative to the maximum (run_w2):
V3 1.07:-4.95 1.08:-1.46 [1.09] 1.10:-0.55 1.11:-3.08; Th1 1.05:-7.65 1.06:-2.40 [1.07] 1.08:-0.42 1.09:-3.62; Th3 1.06:-6.12 1.07:-1.59 [1.08] 1.09:-1.30 1.10:-5.46.

**How big the change is:** each change is 0.01, which is about 1.0-1.5 bootstrap sd. The twice-log-LR values (1.10, 0.84 and 2.61) are all below 3.84. So statistically the PARAMS values are inside the uncertainty of the estimate. As a matter of provenance, though, they are not what the lab's script returns on this operator's statistics. The report's statement that the shapes are "the lab's script on the statistics of this operator" is therefore not exact. That script gives V (1.01, 1.03, 1.04, 1.09) and Th (1.11, 1.07, 1.02, 1.08).

## Step 4: c
`s12_unit_c.py`:
- run_w2: 7824.0 / 2768.6 = **2.826**. PARAMS unit_c is 2.83.
- run_lab_final: 7772.2 / 2624.2 = **2.962**. The lab's operator uses unit_c 3.48, so on the lab's operator 3.48 is not reproduced by the same definition.

Ratio g(c) from `infer()` on the stored run_w2 tables (217 frames):

| c in | sum sg(Lc) | sum sg(L_sensor) | g(c) |
|---|---|---|---|
| 2.50 | 7823.26 | 2766.46 | 2.8279 |
| 2.70 | 7823.81 | 2767.99 | 2.8265 |
| 2.83 | 7823.98 | 2768.62 | 2.8259 |
| 2.95 | 7824.06 | 2768.57 | 2.8260 |
| 3.20 | 7823.93 | 2768.48 | 2.8261 |
| 3.48 | 7823.57 | 2770.17 | 2.8242 |

- g is almost constant on [2.5, 3.48]: it varies by 0.004, and the average slope is about -0.004 per unit of c. The map is therefore strongly contracting (|g'| is much less than 1). It has a single fixed point in this range, at c* ≈ 2.826, and g(2.83) = 2.826. The claim that 2.83 is the fixed point holds to 2 decimals.
- Caveat: because g barely depends on c, the "fixed point" is close to a one-shot evaluation of the definition. Any starting value in [2.5, 3.48] gives 2.82-2.83 after one iteration, so it is not a strong self-consistency check. The small non-monotone wiggle (2.8259 against 2.8260) comes from discrete changes in objects.

## Caveats
- I used the stored s04 pickles instead of regenerating the tables. This is justified by the exact match of `candidates()` on 3 frames and by fin2 matching run_lab_final on all frames.
- The estimator depends on the targets and the r3 layouts through the labels, as the lab's does. Whether the labelled or the label-free estimator should be used is outside this check.
- The bootstrap resamples frames only (not sessions) and keeps the labels fixed.
