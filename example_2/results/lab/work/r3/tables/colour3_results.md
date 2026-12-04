# R5: colour coordinates of the visible statistic (commitment R5)

Written by `work/r3/stats/colour3_report.py`. Code: `work/r3/stats/colour3.py` (variants), `work/r3/tests/vis_sets.py` (stress sets), `work/r3/stats/colour3_drive.py` (build + inference + row of `colour3_runs.tsv`), `colour3_quick.py` (quick.py unchanged, lab.run limited to 3 processes), `colour3_saturation.py` (iii, after referee E `reviews/E2r_saturated.py` and referee M `reviews/m2_saturation.py`), `colour3_deviation.py`; pipelines `colour3_pipeline.sh`, `colour3_pipeline2.sh`, `colour3_post_dev.sh`. The vis_green map and its decomposition are those of referee M (`reviews/m2_recolour_run.py`, variants B/C/D/A) and referee E (`reviews/E2_green_run.py`).

## Definitions

Every variant differs from `M.candidates` only in the colour coordinates fed to `orientation_field` and `line_field` (A2 also in the vote weights). 'Th' is taken from `M.statistics`; V is rebuilt by a copy of the lines of `M.statistics` (orders 'sum'). Copy check (`colour3_copycheck.txt`):

```
f0001: max |V_copy - V_delivered| = 0 ; identical arrays: True ; candidate tables identical: True
f0050: max |V_copy - V_delivered| = 0 ; identical arrays: True ; candidate tables identical: True
f0100: max |V_copy - V_delivered| = 0 ; identical arrays: True ; candidate tables identical: True
f0200: max |V_copy - V_delivered| = 0 ; identical arrays: True ; candidate tables identical: True
```
On all 217 dev frames the copy's delivered tables (variant D) equal those of cache `base` as sets of rows (only the row order of the stored table differs; the inference sorts them) and reproduce run ref3 exactly (93 / 64 / 141, differences 0 +- 0 below).

- **A1**: pixels with a channel exactly 0 or 255 *in the array the function receives* are left out of the mean and covariance (delivered subsample `X[::9]`).
- **A2**: A1, and w = 0 in both orders for every pixel with such a pixel within 2 px (5x5 square: Chebyshev distance <= 2, the support of the sigma_v = 1 derivative, as in referee M's `m2_saturation.py`).
- **B1**: delivered whitening, then Y rescaled to norm min(|Y|, L), L = 14th largest |Y| of the frame: 13 pixels exceed it = pixels of the disc of radius 2 px (smallest radius of the grid).
- **B2**: as B1 with L = 99.9% quantile of |Y| (a convention: 328 pixels of the frame exceed it).
- **B3**: robust covariance: from the delivered mean/covariance of `X[::9]`, 3 times keep the subsample pixels with Mahalanobis distance below its 99% quantile and recompute; whiten with the result; no cap.
- Stress sets (`vis_sets.py`): green_float (vis_green map in float64), green_round (rounded, not clipped), green_clip (clipped, not rounded), green_both (= r2 vis_green, asserted bitwise), jpeg40 (= r2 vis_jpeg), lowc (= r2 vis_lowc). Thermal image, boxes unchanged.
- Inference: prior configuration of the reference run (`work/r3/cache/cfg_ref3.pkl`, `lab.run(cache_dict, cfg)`), threshold 0; counts AP missed / AT missed / answers on no box against the set's boxes (`lab.errors_set`).

## (iii) Saturation in the frames as given (`colour3_saturation.txt`)

```
session by frame number agrees with frame.json time_of_day: True
session    frames | pixels with a channel at 0/255: median %, mean %, max % ; at 255 mean % ; at 0 mean % | frames with any | boxes containing one | A2 zero-vote pixels mean % | sd of weakest colour direction (mean, grey levels)
morning     75 | 1.2198 1.4481 3.437 ; 1.1365 ; 0.3117 | 75 | 598/626 (95.5%) | 14.70 | 2.89
noon        83 | 0.0186 0.0292 0.131 ; 0.0257 ; 0.0036 | 81 | 314/706 (44.5%) | 0.23 | 2.35
afternoon   59 | 0.0037 0.0318 0.243 ; 0.0131 ; 0.0187 | 46 | 137/431 (31.8%) | 0.41 | 2.18
```
Referee E's 598/626 morning boxes is reproduced. A2 silences 14.7% of the votes of a morning frame on average (saturated pixels dilated by 2 px).

## (i) Dev frames

Triple (AP missed / AT missed / answers on no box), per session; difference from ref3 with paired block-bootstrap sd (equal-cost sum at the threshold, and misses at 138 answers on no box).

### prior configuration of ref3 (cfg_ref3.pkl)

| variant | final | morning | noon | afternoon | morning AT missed | sensors only | sum diff +- sd | by session (m / n / a) | misses at 138: diff +- sd | reading (threshold; at 138) |
|---|---|---|---|---|---|---|---|---|---|---|
| delivered | 93 / 64 / 141 | 19/48/61 | 53/2/26 | 21/14/54 | 48 | 108 / 101 / 112 | +0 +- 0.0 | +0 +- 0.0 / +0 +- 0.0 / +0 +- 0.0 | +0.0 +- 0.0 | indistinguishable; indistinguishable |
|  | AP +0 +- 0.0, AT +0 +- 0.0, no box +0 +- 0.0 |  |  |  |  |  |  |  |  |  |
| A1 rails out of moments | 93 / 61 / 139 | 20/45/60 | 52/2/24 | 21/14/55 | 45 | 109 / 101 / 109 | -5 +- 5.0 | -3 +- 4.7 / -3 +- 1.4 / +1 +- 0.9 | -1.7 +- 3.5 | indistinguishable; indistinguishable |
|  | AP +0 +- 1.3, AT -3 +- 2.4, no box -2 +- 3.9 |  |  |  |  |  |  |  |  |  |
| A2 A1 + zero votes near rails | 120 / 134 / 135 | 29/112/62 | 66/7/21 | 25/15/52 | 112 | 139 / 165 / 103 | +91 +- 18.2 | +75 +- 16.7 / +13 +- 6.6 / +3 +- 4.2 | +94.9 +- 17.4 | MORE, beyond 2 sd; MORE, beyond 2 sd |
|  | AP +27 +- 7.9, AT +70 +- 16.4, no box -6 +- 8.8 |  |  |  |  |  |  |  |  |  |
| B1 cap at 13-pixel level | 90 / 64 / 135 | 19/48/57 | 52/2/26 | 19/14/52 | 48 | 108 / 100 / 111 | -9 +- 4.1 | -4 +- 3.1 / -1 +- 2.2 / -4 +- 1.1 | -4.0 +- 3.4 | fewer, beyond 2 sd; indistinguishable |
|  | AP -3 +- 1.5, AT +0 +- 0.0, no box -6 +- 3.6 |  |  |  |  |  |  |  |  |  |
| B2 cap at 99.9% quantile | 103 / 66 / 131 | 21/48/61 | 57/2/23 | 25/16/47 | 48 | 116 / 108 / 99 | +2 +- 7.7 | +2 +- 5.9 / +1 +- 3.6 / -1 +- 3.2 | +11.3 +- 5.9 | indistinguishable; indistinguishable |
|  | AP +10 +- 3.4, AT +2 +- 3.1, no box -10 +- 6.2 |  |  |  |  |  |  |  |  |  |
| B3 robust covariance | 93 / 63 / 145 | 17/49/67 | 54/2/29 | 22/12/49 | 49 | 105 / 100 / 120 | +3 +- 6.2 | +5 +- 3.8 / +4 +- 3.6 / -6 +- 3.4 | +3.0 +- 5.4 | indistinguishable; indistinguishable |
|  | AP +0 +- 3.1, AT -1 +- 2.0, no box +4 +- 4.0 |  |  |  |  |  |  |  |  |  |

### priors re-estimated (quick.py, reference flags)

| variant | final | morning | noon | afternoon | morning AT missed | sensors only | sum diff +- sd | by session (m / n / a) | misses at 138: diff +- sd | reading (threshold; at 138) |
|---|---|---|---|---|---|---|---|---|---|---|
| delivered | 93 / 64 / 141 | 19/48/61 | 53/2/26 | 21/14/54 | 48 | 108 / 101 / 112 | +0 +- 0.0 | +0 +- 0.0 / +0 +- 0.0 / +0 +- 0.0 | +0.0 +- 0.0 | indistinguishable; indistinguishable |
|  | AP +0 +- 0.0, AT +0 +- 0.0, no box +0 +- 0.0 |  |  |  |  |  |  |  |  |  |
| A1 rails out of moments | 95 / 60 / 141 | 20/44/63 | 54/2/26 | 21/14/52 | 44 | 109 / 102 / 107 | -2 +- 4.9 | -1 +- 4.3 / +1 +- 2.2 / -2 +- 1.2 | -0.5 +- 3.0 | indistinguishable; indistinguishable |
|  | AP +2 +- 1.3, AT -4 +- 2.0, no box +0 +- 4.9 |  |  |  |  |  |  |  |  |  |
| A2 A1 + zero votes near rails | 116 / 126 / 171 | 26/108/77 | 63/6/26 | 27/12/68 | 108 | 131 / 155 / 130 | +115 +- 18.4 | +83 +- 16.1 / +14 +- 7.6 / +18 +- 4.9 | +107.6 +- 17.7 | MORE, beyond 2 sd; MORE, beyond 2 sd |
|  | AP +23 +- 9.8, AT +62 +- 15.6, no box +30 +- 13.7 |  |  |  |  |  |  |  |  |  |
| B1 cap at 13-pixel level | 91 / 64 / 137 | 19/48/58 | 53/2/27 | 19/14/52 | 48 | 108 / 100 / 112 | -6 +- 4.0 | -3 +- 2.8 / +1 +- 2.6 / -4 +- 1.1 | -2.8 +- 3.0 | indistinguishable; indistinguishable |
|  | AP -2 +- 1.9, AT +0 +- 1.4, no box -4 +- 3.7 |  |  |  |  |  |  |  |  |  |
| B2 cap at 99.9% quantile | 103 / 65 / 129 | 21/47/59 | 57/2/24 | 25/16/46 | 47 | 118 / 108 / 101 | -1 +- 9.6 | -1 +- 6.8 / +2 +- 5.3 / -2 +- 3.8 | +10.7 +- 6.0 | indistinguishable; indistinguishable |
|  | AP +10 +- 4.2, AT +1 +- 2.9, no box -12 +- 6.9 |  |  |  |  |  |  |  |  |  |
| B3 robust covariance | 93 / 63 / 142 | 18/49/65 | 54/2/29 | 21/12/48 | 49 | 105 / 100 / 119 | +0 +- 6.4 | +4 +- 3.2 / +4 +- 3.6 / -8 +- 4.1 | +1.6 +- 5.9 | indistinguishable; indistinguishable |
|  | AP +0 +- 3.2, AT -1 +- 2.8, no box +1 +- 4.2 |  |  |  |  |  |  |  |  |  |

### Sites 110 (morning:10 metal AT), 106 (morning:6 plastic AT), 112 (morning:12 plastic AP) (`sitecurves.py`)

| run | site | label | class | boxed views | missed views | med v state0 (visible) | med v state1 (thermal) | med L sensor | med L final |
|---|---|---|---|---|---|---|---|---|---|
| ref3 | 110 | morning:10 | at_metal | 50 | 28 | 5.77 | 0.83 | -1.25 | -0.63 |
| ref3 | 112 | morning:12 | ap_plastic | 15 | 11 | 5.76 | 0.00 | -2.30 | -1.27 |
| ref3 | 106 | morning:6 | at_plastic | 45 | 10 | 3.05 | 6.82 | 0.45 | 1.51 |
| c3_D | 110 | morning:10 | at_metal | 50 | 28 | 5.77 | 0.83 | -1.25 | -0.63 |
| c3_D | 112 | morning:12 | ap_plastic | 15 | 11 | 5.76 | 0.00 | -2.30 | -1.27 |
| c3_D | 106 | morning:6 | at_plastic | 45 | 10 | 3.05 | 6.82 | 0.45 | 1.51 |
| c3_A1 | 110 | morning:10 | at_metal | 50 | 27 | 5.76 | 0.83 | -1.16 | -0.69 |
| c3_A1 | 112 | morning:12 | ap_plastic | 15 | 11 | 5.48 | 0.00 | -2.62 | -1.39 |
| c3_A1 | 106 | morning:6 | at_plastic | 45 | 8 | 3.03 | 6.55 | 0.33 | 1.45 |
| c3_A2 | 110 | morning:10 | at_metal | 50 | 44 | 3.74 | 0.23 | -3.52 | -2.70 |
| c3_A2 | 112 | morning:12 | ap_plastic | 15 | 15 | 2.24 | 0.00 | -4.84 | -3.76 |
| c3_A2 | 106 | morning:6 | at_plastic | 45 | 14 | 1.50 | 7.29 | -0.13 | 1.19 |
| c3_B1 | 110 | morning:10 | at_metal | 50 | 29 | 5.77 | 0.83 | -1.25 | -0.68 |
| c3_B1 | 112 | morning:12 | ap_plastic | 15 | 11 | 5.76 | 0.00 | -2.29 | -1.03 |
| c3_B1 | 106 | morning:6 | at_plastic | 45 | 9 | 3.03 | 6.82 | 0.45 | 1.39 |
| c3_B2 | 110 | morning:10 | at_metal | 50 | 30 | 5.79 | 0.83 | -1.66 | -0.84 |
| c3_B2 | 112 | morning:12 | ap_plastic | 15 | 12 | 5.60 | 0.00 | -2.69 | -1.01 |
| c3_B2 | 106 | morning:6 | at_plastic | 45 | 8 | 3.05 | 6.82 | 0.57 | 1.51 |
| c3_B3 | 110 | morning:10 | at_metal | 50 | 29 | 5.67 | 0.91 | -1.17 | -0.92 |
| c3_B3 | 112 | morning:12 | ap_plastic | 15 | 10 | 6.05 | 0.00 | -2.05 | -1.02 |
| c3_B3 | 106 | morning:6 | at_plastic | 45 | 9 | 3.06 | 6.82 | 0.53 | 1.56 |
| c3q_D | 110 | morning:10 | at_metal | 50 | 28 | 5.77 | 0.83 | -1.25 | -0.63 |
| c3q_D | 112 | morning:12 | ap_plastic | 15 | 11 | 5.76 | 0.00 | -2.30 | -1.27 |
| c3q_D | 106 | morning:6 | at_plastic | 45 | 10 | 3.05 | 6.82 | 0.45 | 1.51 |
| c3q_A1 | 110 | morning:10 | at_metal | 50 | 27 | 5.76 | 0.83 | -1.18 | -0.71 |
| c3q_A1 | 112 | morning:12 | ap_plastic | 15 | 11 | 5.48 | 0.00 | -2.62 | -1.45 |
| c3q_A1 | 106 | morning:6 | at_plastic | 45 | 8 | 3.03 | 6.55 | 0.33 | 1.46 |
| c3q_A2 | 110 | morning:10 | at_metal | 50 | 44 | 3.74 | 0.23 | -3.42 | -2.58 |
| c3q_A2 | 112 | morning:12 | ap_plastic | 15 | 15 | 2.23 | 0.00 | -4.60 | -3.76 |
| c3q_A2 | 106 | morning:6 | at_plastic | 45 | 10 | 1.50 | 7.29 | 0.21 | 1.48 |
| c3q_B1 | 110 | morning:10 | at_metal | 50 | 29 | 5.77 | 0.83 | -1.24 | -0.68 |
| c3q_B1 | 112 | morning:12 | ap_plastic | 15 | 11 | 5.76 | 0.00 | -2.29 | -1.33 |
| c3q_B1 | 106 | morning:6 | at_plastic | 45 | 9 | 3.03 | 6.82 | 0.45 | 1.41 |
| c3q_B2 | 110 | morning:10 | at_metal | 50 | 29 | 5.79 | 0.83 | -1.65 | -0.72 |
| c3q_B2 | 112 | morning:12 | ap_plastic | 15 | 11 | 5.60 | 0.00 | -2.72 | -0.92 |
| c3q_B2 | 106 | morning:6 | at_plastic | 45 | 8 | 3.05 | 6.82 | 0.61 | 1.51 |
| c3q_B3 | 110 | morning:10 | at_metal | 50 | 29 | 5.67 | 0.91 | -1.18 | -0.96 |
| c3q_B3 | 112 | morning:12 | ap_plastic | 15 | 10 | 6.05 | 0.00 | -2.05 | -1.05 |
| c3q_B3 | 106 | morning:6 | at_plastic | 45 | 9 | 3.06 | 6.82 | 0.54 | 1.52 |

## (ii) Stress sets

AP missed / AT missed / answers on no box at threshold 0, configuration of ref3. The dev column is the same run (c3_<V>) on the same frames.

### All 217 frames (delivered, A1, B1, B2)

| variant | dev | green_float | green_round | green_clip | green_both | jpeg40 | lowc |
|---|---|---|---|---|---|---|---|
| delivered | 93/64/141 | 93/64/141 | 90/61/145 | 104/70/177 | 105/69/181 | 139/120/139 | 92/70/142 |
| A1 rails out of moments | 93/61/139 | 93/64/141 | 90/62/146 | 105/71/182 | 107/69/178 | 138/121/143 | 92/70/142 |
| B1 cap at 13-pixel level | 90/64/135 | 90/64/135 | 92/63/148 | 104/70/171 | 104/69/177 | 141/119/135 | 95/71/138 |
| B2 cap at 99.9% quantile | 103/66/131 | 103/66/131 | 99/69/140 | 108/77/161 | 107/73/167 | 153/122/126 | 99/75/137 |

### Every third frame (FIDS[::3], 73 frames), all six

| variant | dev | green_float | green_round | green_clip | green_both | jpeg40 | lowc |
|---|---|---|---|---|---|---|---|
| delivered | 30/21/43 | 30/21/43 | 29/20/41 | 38/23/57 | 39/24/56 | 46/37/36 | 31/21/42 |
| A1 rails out of moments | 31/19/40 | 30/21/43 | 29/21/43 | 39/22/56 | 39/24/51 | 48/37/39 | 31/21/42 |
| A2 A1 + zero votes near rails | 43/40/40 | 30/21/43 | 30/23/44 | 35/47/53 | 41/50/48 | 60/56/53 | 31/21/42 |
| B1 cap at 13-pixel level | 29/21/40 | 29/21/40 | 32/22/42 | 38/23/54 | 38/24/54 | 48/37/36 | 32/21/41 |
| B2 cap at 99.9% quantile | 34/20/38 | 34/20/38 | 33/23/41 | 36/24/49 | 36/26/49 | 50/40/37 | 32/25/39 |
| B3 robust covariance | 30/19/44 | 30/19/44 | 32/22/38 | 38/23/55 | 38/24/56 | 51/40/42 | 31/21/40 |

Share of pixels with a channel at 0/255 / outside [0, 255] in the array the operator receives (mean over frames, %):

| set | green_float | green_round | green_clip | green_both | jpeg40 | lowc |
|---|---|---|---|---|---|---|
| rails / outside | 0.000 / 0.879 | 0.085 / 0.839 | 0.879 / 0.000 | 0.918 / 0.000 | 0.479 / 0.000 | 0.000 / 0.000 |

### Variant minus delivered, same set and frames, paired block-bootstrap sd: equal-cost sum ; answers on no box ; AT missed

| variant | green_float | green_round | green_clip | green_both | jpeg40 | lowc |
|---|---|---|---|---|---|---|
| A1 rails out of moments | +0 +- 0.0 ; +0 +- 0.0 ; +0 +- 0.0 | +2 +- 3.5 ; +1 +- 3.5 ; +1 +- 1.0 | +7 +- 7.4 ; +5 +- 5.7 ; +1 +- 2.6 | -1 +- 4.7 ; -3 +- 3.7 ; +0 +- 0.0 | +4 +- 4.9 ; +4 +- 4.3 ; +1 +- 3.3 | +0 +- 0.0 ; +0 +- 0.0 ; +0 +- 0.0 |
| A2 A1 + zero votes near rails (73 frames) | +0 +- 0.0 ; +0 +- 0.0 ; +0 +- 0.0 | +7 +- 4.8 ; +3 +- 4.4 ; +3 +- 2.5 | +17 +- 11.2 ; -4 +- 6.0 ; +24 +- 6.6 | +20 +- 10.4 ; -8 +- 5.7 ; +26 +- 7.5 | +50 +- 10.4 ; +17 +- 7.7 ; +19 +- 7.0 **(sum beyond 2 sd)** | +0 +- 0.0 ; +0 +- 0.0 ; +0 +- 0.0 |
| B1 cap at 13-pixel level | -9 +- 4.1 ; -6 +- 3.6 ; +0 +- 0.0 **(sum beyond 2 sd)** | +7 +- 3.6 ; +3 +- 3.0 ; +2 +- 1.2 | -6 +- 4.2 ; -6 +- 3.6 ; +0 +- 0.0 | -5 +- 4.7 ; -4 +- 5.0 ; +0 +- 0.0 | -3 +- 3.6 ; -4 +- 3.7 ; -1 +- 0.9 | +0 +- 2.8 ; -4 +- 2.2 ; +1 +- 1.0 |
| B2 cap at 99.9% quantile | +2 +- 7.7 ; -10 +- 6.2 ; +2 +- 3.1 | +12 +- 6.7 ; -5 +- 6.9 ; +8 +- 3.4 | -5 +- 10.6 ; -16 +- 9.0 ; +7 +- 5.6 | -8 +- 11.0 ; -14 +- 9.3 ; +4 +- 4.8 | +3 +- 7.2 ; -13 +- 5.9 ; +2 +- 5.2 | +7 +- 5.2 ; -5 +- 4.3 ; +5 +- 3.0 |
| B3 robust covariance (73 frames) | -1 +- 3.0 ; +1 +- 2.2 ; -2 +- 1.3 | +2 +- 4.2 ; -3 +- 3.2 ; +2 +- 1.7 | -2 +- 2.9 ; -2 +- 2.9 ; +0 +- 1.4 | -1 +- 4.5 ; +0 +- 3.9 ; +0 +- 0.0 | +14 +- 4.5 ; +6 +- 3.3 ; +3 +- 1.6 **(sum beyond 2 sd)** | -2 +- 2.4 ; -2 +- 1.9 ; +0 +- 1.3 |

Delivered on each set minus delivered on the dev frames (same frames, 217): green_float +0 +- 0.0 (no box +0 +- 0.0); green_round -2 +- 4.7 (no box +4 +- 3.4); green_clip +53 +- 12.4 (no box +36 +- 9.9); green_both +57 +- 9.8 (no box +40 +- 9.8); jpeg40 +100 +- 23.1 (no box -2 +- 13.4); lowc +6 +- 9.6 (no box +1 +- 8.0).

### Largest whitened deviation per set (`colour3_deviation.txt`)

```
set: medians over frames FIDS[::7] (31 frames) of: max|Y| D, max|Y| A1, max|Y| B3, L_B1, L_B2, sd of weakest colour direction (grey levels), share at rails %
dev          15.56 15.65 16.56 14.36 5.52 2.65 0.09
green_float  15.56 15.56 16.56 14.36 5.52 2.39 0.00
green_round  15.64 15.64 16.62 14.30 5.48 2.41 0.02
green_clip   16.92 17.58 19.13 15.60 6.34 2.45 0.15
green_both   16.66 17.53 18.88 15.50 6.27 2.47 0.16
jpeg40       13.33 13.33 13.76 11.86 5.64 2.67 0.04
lowc         15.62 15.62 16.59 14.06 5.48 1.35 0.00
```
## Timing

Each build computes M.statistics once per frame (delivered V and Th) and the V field of each further variant (A2, B3 on every third frame for stress sets), 3 processes, on a shared machine (load 12-38). Inference from a cache: about 1 minute per variant (3 processes).

```
dev: dev: built in 2522 s
green_both: green_both: built in 1140 s
green_both: green_both wall 1236.31 s
green_both_rerun: green_both: built in 987 s
green_both_rerun: green_both wall 1089.43 s
green_clip: green_clip: built in 905 s
green_clip: green_clip wall 992.31 s
green_float: green_float: built in 578 s
green_float: green_float wall 648.76 s
green_round: green_round: built in 732 s
green_round: green_round wall 822.82 s
green_round_rerun: green_round: built in 985 s
green_round_rerun: green_round wall 1082.98 s
jpeg40: jpeg40: built in 890 s
jpeg40: jpeg40 wall 993.81 s
jpeg40_rerun: jpeg40: built in 948 s
jpeg40_rerun: jpeg40 wall 1049.16 s
lowc: lowc: built in 992 s
lowc: lowc wall 1096.23 s
```

## Notes on the runs

- A2 and B3 were computed on every third frame (FIDS[::3], 73 frames) of the stress sets to save time on a shared machine. D, A1, B1 and B2 were computed on all 217 frames. All six variants were computed on all 217 dev frames. The FIDS[::3] table compares the variants on the same frames.
- green_both, green_round and jpeg40 were built twice. The first build ran before the driver saved per-frame errors. The second build gave identical rows in `colour3_runs.tsv`.
- In `colour3_runs.tsv` the dev row of D says "candidate tables identical to cache base: False". The tables are equal as sets of rows, and only the stored order differs (checked separately). The inference reproduces ref3 exactly.
- With the frames as given, the green_float row equals the dev row for every variant. The operator is invariant to the affine colour map, as referee E found. A1 equals D on green_float and lowc because nothing there is at the rails. In green_round, 0.085% of pixels land exactly on 0 or 255 after rounding. A1/A2 treat them as saturated because the test is made on the values received.
- The r3 operator, unlike the round-2 operator in the referees' runs, is hardly hurt by rounding alone: green_round minus dev is -2 +- 4.7, with +4 +- 3.4 answers on no box. Clipping carries the damage: green_clip is +53 +- 12.4 and green_both +57 +- 9.8, of which +36 and +40 are answers on no box. jpeg40 costs +100 +- 23.1, but that damage is in misses, with no box -2 +- 13.4, not in colour outliers.

## Reading

**(a) "Saturated pixels carry no colour information" is not supported.** There are two forms.
- **A1** (rails out of the moments) changes nothing measurable.
  - On every stress set it is indistinguishable from the delivered operator: green_both -1 +- 4.7, green_clip +7 +- 7.4.
  - On the dev frames it is also indistinguishable: -5 +- 5.0 at the threshold and -1.7 +- 3.5 at 138, with 45 instead of 48 morning AT misses.
  - Excluding about 1% of pixels from the moments barely moves the whitening. The largest whitened deviation on green_both rises from 16.7 to 17.5 rather than falling.
- **A2** (also silence the votes within 2 px of a saturated pixel) does lower the answers on no box where the outliers are at the rails: green_both -8 +- 5.7 and green_clip -4 +- 6.0, both inside two sd. It pays with AT misses: +26 +- 7.5 and +24 +- 6.6.
  - It harms every instrument. On jpeg40 it is +50 +- 10.4.
  - On the dev frames it is +91 +- 18.2, and +115 +- 18.4 with the priors re-estimated. Morning AT misses go from 48 to 112.
  - Site 110 (morning:10 metal AT) is missed in 44 of 50 views, against 28. Site 112 (morning:12 plastic AP) is missed in 15 of 15, against 11.
  - The cause: in the morning session a saturated pixel lies within 2 px of 14.7% of all pixels, and of the rims of the bright mines in particular. Saturated pixels are where the morning mines are.
- The statement fails both on its own evidence and on the harm rule.

**(b) "Rare deviations are capped" is not supported either.**
- **B1** (cap at the level only 13 pixels exceed) is indistinguishable from the delivered operator on every stress set:
  - green_both -5 +- 4.7, green_clip -6 +- 4.2, jpeg40 -3 +- 3.6;
  - green_round +7 +- 3.6, just inside two sd, so not better.
  - So it does not remove the stress damage of +57.
  - On the dev frames it is -9 +- 4.1 at the threshold, beyond two sd and fewer errors (3 AP, 6 answers on no box). At 138 it is -4.0 +- 3.4, indistinguishable, and with the priors re-estimated -6 +- 4.0, indistinguishable.
  - Morning AT misses are unchanged (48), and sites 110/106/112 are unchanged within one view.
  - This is a small dev effect without the evidence the statement was built for. It does not adopt the statement.
- **B2** (cap at the 99.9% quantile) cuts answers on no box on every outlier set: green_both -14 +- 9.3, green_clip -16 +- 9.0, jpeg40 -13 +- 5.9 (beyond two sd). It adds misses each time, so no equal-cost sum moves beyond two sd.
  - On the dev frames AP misses rise by +10 +- 3.4, beyond two sd. Misses at 138 rise by +11.3 +- 5.9, inside two sd but large.
  - It is a trade-off, not a correction.
- **B3** (robust covariance) is indistinguishable on the green sets and harms jpeg40: +14 +- 4.5, beyond two sd.

**What the evidence says instead (to be tested, not measured here).**
- The damage of clipping is not carried by the global moments (A1, B3) or by the global rarity of |Y| (B1).
- The median largest whitened deviation of an *unaltered* dev frame is already 15.6 sd (`colour3_deviation.txt`). The clipped specks therefore do not stand out by their global norm: B1's level is 15.5 on green_both against 14.4 on dev.
- When a speck is capped to about 6 sd (B2) it still votes. The vote weight w is the rank of the gradient energy, capped at 5 nats, so any isolated spike above the top 0.7% of the frame gets the full weight whatever its amplitude.
- A remedy would have to act on the spatial extent of the deviation, a structure smaller than the derivative support, rather than on its colour amplitude. That is a different statement and it has not been tested.

**Verdict under the lab's rule.** Neither (a) nor (b) is adopted.
- None of the five variants reduces the stress rows beyond two sd on its equal-cost sum, including the rows whose outliers are not at the rails (green_round, jpeg40).
- A2, B2 (AP misses) and B3 (jpeg40) show harm on at least one instrument.
- The delivered whitening stays.

