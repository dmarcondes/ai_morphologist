# P2 body cues: do the object's body (visible) and a thermal blob at its own place carry information beyond the lab's log-odds?

Scripts: `reviews/P2_body_cues.py` (cues per object -> /tmp/p2/body/cues/fXXXX.npz), `reviews/P2_body_analyse.py` (analyses 0-5),
`reviews/P2_body_check.py` (independent checks), `reviews/P2_body_control.py` (threshold-matched control for step 4). All 217 frames, 162,402 objects; no frame failed.

## Summary (facts)
1. Baseline reproduced exactly: answering objects with L >= 0 gives 91 AP missed / 62 AT missed / 138 answers on no box (62 of them on label-1 mines with no box, 65 label 0, 9 label -1, 2 label 3).
2. In P (L_sensor in [-6,3]; 825 mines (label 2|1) vs 43,716 non-mines) most body cues separate on their own (AUC: c5y colour LoG blob 0.815, c1 colour contrast 0.778, c5 lum blob 0.730, c6 rim step 0.719, c8y/c8 region 0.69/0.68, c9 thermal DoG 0.662; c4 tone extremity 0.544 = nearly nothing; c3 is reversed, 0.311), but they correlate with v_V among mines (Spearman 0.54-0.74 for c1, c5, c5y, c6, c7), and the lab's own L_sensor has AUC 0.834 and L 0.906 there.
3. Conditional value is small: held-out-session logistic log-loss of [L_sensor] 0.0632 nats/object; adding the best single cue e_c5y gains 2.9 mnats/object (4.6 %; held-out AUC 0.818 -> 0.853), gaining in all three held-out sessions (+1.3/+4.3/+2.6); next c8y +1.6, c1 +1.4; the best three +2.4 (nested) to +3.2 (chosen optimistically). c3, c4, c5, c8b, c9cold give no gain or a loss; thermal c9 +0.35. With mine = label 2 only, gains are at most 1.1 mnats (c5y), and the nested best-3 loses (-1.05).
4. What-if with held-out weights (L' = L + w(e - m)): best single c5y gives 48 AP / 44 AT / 335 false (vs 91/62/138); best three (nested) 39/34/503. That trades misses for false answers and does not reduce total errors: lowest total error over a common threshold shift is 281 for lab L and 293 for L'(c5y). At an equal false count it depends on where you look. Around 335 false answers, L'(c5y) misses 92 and L misses 108. Around 138, L'(c5y) misses 186 and L misses 153.
5. Physically, the missed targets c5y raises most are small, compact, sharply delimited disc mines that stand out in colour/brightness against grass or soil (several at the frame edge). Of 149 missed boxed targets, 61 reach L' >= 0. The cue lowers only 6 of the 65 label-0 false answers below 0. The ones it lowers are large-r, textured grass/soil patches with no compact blob, mostly with thermal clutter. Many other label-0 false answers are raised.

## Definitions, and where they differ from the brief
- Positions: (y, x) rounded to the nearest pixel. Y = `whiten(rgb)` and tau = `thermal_scalar(lwir)` imported from operators/final/model.py; lum = mean of RGB.
- c1/c2/c3: disc = pixels with distance <= rho, annulus = 1.3 rho < d <= 2 rho, rho in {max(0.7r,1.5), max(r,1.5)}; zero-padded FFT convolution normalised by the in-frame pixel count (clipped to the frame). "trace cov" = biased (population) variance summed over the 3 channels. Checked against direct pixel masks on 30 random objects: identical (rel. diff 0.0).
- c4: disc mean of lum at radius r; reference = disc means at every 2nd pixel whose disc lies inside the frame; F = mid-rank empirical CDF; c4 = -ln(max(2 min(F,1-F), 1/n)).
- c5: sigma^2 |LoG_sigma * lum| (Fourier-domain Gaussian, reflect padding), max over sigma in {0.5r,0.7r,r} and over pixels within max(r/2,1) of the centre. c5y: sigma^2 * sqrt(sum over Y channels of (LoG_sigma * Y_c)^2), the same max.
- c6: g = radial derivative of Y (Gaussian derivative sigma = 1) on ring pixels with |d - rho| <= 1, rho in {r, 1.25r}; out-of-frame pixels dropped; c6 = max over rho of ||mean g||.
- c7: at rho = r only; 12 equal angular sectors; projections on the unit all-ring mean; 25th percentile over sectors (sectors with no valid pixel dropped).
- c8 (lum) and c8y (the whitened channel with largest |disc - annulus| mean difference at rho = r): exactly as briefed. The region is the 4-connected component in a window of half-size ceil(2.5r)+2. "Nearest set pixel within r/2" means the nearest pixel within r/2, and the component it belongs to is used. Solidity = area / area of the convex hull of the pixel squares (corners). Leak = any component pixel farther than 2.5r. If no component can be found, c8 = 0 with leak = 0. c8b/c8yb: min/max of the two areas at 0.35 and 0.65; 0 on a leak at 0.35, 0.65 or 0.5. Many objects have c8 = 0 (leak), which makes ties; e_k uses average ranks.
- c9: DoG = G_{sigma/1.6} * tau - G_sigma * tau, sigma in {r, 1.5r}; max |response| over pixels within 8 px of the centre; the sign at that pixel is kept. Rows c9warm / c9cold are the signed response (+ = warmer than surround), ranked descending and ascending. Checked against scipy.ndimage Gaussians: max rel. diff 3e-4.
- e_k = -ln(rank/n) within (frame, band), rank 1 = largest, average rank for ties.
- Step 3: L2-regularised logistic regression (lambda = 1e-4 on standardised features) on population P. The "best single / best three" cues are chosen in two ways. (a) Nested: by greedy forward selection on the two training sessions only, scored by inner leave-one-session-out log-loss. (b) "Global": by the held-out table itself, which is optimistic. Both are reported.
- Step 4: w_k = beta_k / beta_{L_sensor} from the logistic fit on the other two sessions (the cue weight in L units); m_k = mean of e_k over the training-session P objects. L' is applied (i) to every object (the brief) and (ii) only to objects inside the window L_sensor in [-6,3]. The two give identical or nearly identical counts. Note: the weights are relative to L_sensor but added to L (which includes the spacing law), as the brief specifies.
- Added (not in the brief): a threshold-matched control for step 4 (answers = score >= t, t from -3 to 4 in steps of 0.1) so the cue's effect can be separated from a threshold move.
- Step 5 uses the global best single cue (c5y; it is also the nested choice in all three rotations for population A). "Missed targets" = the label-2 object of each box the lab misses (149 such objects; some missed boxes have no label-2 object). "Most lowered" = label-0 answers sorted by L' - L ascending; only the first 14 of the 30 listed have L' < L; the rest are raised. Contact sheets: visible | thermal, half-width max(6, 3r), magnification min(4, 220/(6r+1)), magenta circle at radius 2r, out-of-frame black.
- Nothing failed. A non-fatal "mean of empty slice" warning comes from c7 sectors that fall outside the frame.

## Checks
- AUC computed twice inside P2_body_analyse.py: rank-sum formula and searchsorted pair count (identical for e_c1 0.7775, e_c6 0.7187, e_c9 0.6625, e_c8 0.6817). A fully independent script (P2_body_check.py) recomputes e from the raw cue files with its own pairwise-rank code and AUC by brute pair counting. It gives e_c6 0.7187, e_c8y 0.6940, e_c2 0.6612, matching the table (0.719, 0.694, 0.661).
- Cue values: c1 and c3 by direct masks, c9 by ndimage (see above).

## 0. Baseline check (answer = objects with L >= 0, rule of reviews/P2_panel.match)
AP missed 91, AT missed 62, answers on no box 138 (target 91/62/138)
- morning: AP 21 AT 44 false 67; false by label: 1:37, 0:26, -1:3, 3:1, 2:0
- noon: AP 48 AT 3 false 18; false by label: 1:5, 0:12, -1:1, 3:0, 2:0
- afternoon: AP 22 AT 15 false 53; false by label: 1:20, 0:27, -1:5, 3:1, 2:0

## 1. Population and AUC (mine vs non-mine) in P: L_sensor in [-6, 3]
- A (mine = label 2 or 1): n mine 825, n non-mine 43716; by session (mine/non): morning 348/12726, noon 265/17636, afternoon 212/13354
- B (mine = label 2): n mine 391, n non-mine 43716; by session (mine/non): morning 162/12726, noon 117/17636, afternoon 112/13354

### AUC, population A (mine = label 2 or 1)
| cue | all | morning | noon | afternoon | r<=4 | 4<r<=8 | r>8 |
|---|---|---|---|---|---|---|---|
| c1 | 0.778 | 0.710 | 0.833 | 0.811 | 0.772 | 0.794 | 0.732 |
| c2 | 0.661 | 0.629 | 0.715 | 0.638 | 0.598 | 0.719 | 0.679 |
| c3 | 0.311 | 0.443 | 0.246 | 0.169 | 0.273 | 0.371 | 0.354 |
| c4 | 0.544 | 0.539 | 0.598 | 0.507 | 0.559 | 0.519 | 0.486 |
| c5 | 0.730 | 0.605 | 0.833 | 0.800 | 0.778 | 0.667 | 0.693 |
| c5y | 0.815 | 0.759 | 0.852 | 0.848 | 0.834 | 0.800 | 0.780 |
| c6 | 0.719 | 0.671 | 0.771 | 0.728 | 0.689 | 0.755 | 0.673 |
| c7 | 0.681 | 0.666 | 0.701 | 0.672 | 0.638 | 0.729 | 0.653 |
| c8 | 0.682 | 0.542 | 0.762 | 0.760 | 0.685 | 0.672 | 0.663 |
| c8b | 0.675 | 0.544 | 0.723 | 0.752 | 0.678 | 0.663 | 0.676 |
| c8y | 0.694 | 0.656 | 0.720 | 0.712 | 0.668 | 0.730 | 0.671 |
| c8yb | 0.652 | 0.578 | 0.668 | 0.722 | 0.645 | 0.670 | 0.647 |
| c9 | 0.662 | 0.677 | 0.676 | 0.616 | 0.652 | 0.699 | 0.714 |
| c9warm | 0.618 | 0.641 | 0.578 | 0.623 | 0.610 | 0.659 | 0.614 |
| c9cold | 0.383 | 0.359 | 0.423 | 0.378 | 0.390 | 0.341 | 0.388 |
| ref v_V | 0.791 | 0.647 | 0.836 | 0.922 | 0.849 | 0.737 | 0.672 |
| ref v_Th | 0.590 | 0.690 | 0.512 | 0.517 | 0.583 | 0.676 | 0.745 |
| ref L_sensor | 0.834 | 0.801 | 0.822 | 0.906 | 0.849 | 0.838 | 0.773 |
| ref L | 0.906 | 0.904 | 0.895 | 0.927 | 0.921 | 0.908 | 0.848 |
n mine/non-mine by radius class: r<=4 456/18894, 4<r<=8 252/14097, r>8 117/10725

### AUC, population B (mine = label 2)
| cue | all | morning | noon | afternoon | r<=4 | 4<r<=8 | r>8 |
|---|---|---|---|---|---|---|---|
| c1 | 0.878 | 0.813 | 0.950 | 0.886 | 0.880 | 0.895 | 0.895 |
| c2 | 0.766 | 0.727 | 0.802 | 0.778 | 0.726 | 0.797 | 0.825 |
| c3 | 0.270 | 0.424 | 0.142 | 0.173 | 0.246 | 0.298 | 0.277 |
| c4 | 0.549 | 0.574 | 0.500 | 0.581 | 0.537 | 0.558 | 0.551 |
| c5 | 0.814 | 0.717 | 0.954 | 0.795 | 0.819 | 0.825 | 0.826 |
| c5y | 0.890 | 0.837 | 0.962 | 0.874 | 0.911 | 0.887 | 0.895 |
| c6 | 0.828 | 0.749 | 0.874 | 0.892 | 0.824 | 0.837 | 0.830 |
| c7 | 0.772 | 0.739 | 0.784 | 0.803 | 0.756 | 0.792 | 0.795 |
| c8 | 0.746 | 0.608 | 0.822 | 0.820 | 0.745 | 0.755 | 0.741 |
| c8b | 0.727 | 0.602 | 0.807 | 0.772 | 0.737 | 0.725 | 0.714 |
| c8y | 0.750 | 0.723 | 0.762 | 0.763 | 0.739 | 0.758 | 0.737 |
| c8yb | 0.690 | 0.635 | 0.709 | 0.724 | 0.691 | 0.682 | 0.701 |
| c9 | 0.670 | 0.724 | 0.673 | 0.591 | 0.631 | 0.733 | 0.718 |
| c9warm | 0.657 | 0.735 | 0.588 | 0.616 | 0.587 | 0.703 | 0.803 |
| c9cold | 0.344 | 0.266 | 0.414 | 0.384 | 0.413 | 0.297 | 0.199 |
| ref v_V | 0.899 | 0.753 | 0.973 | 0.986 | 0.932 | 0.866 | 0.888 |
| ref v_Th | 0.642 | 0.785 | 0.512 | 0.582 | 0.602 | 0.722 | 0.869 |
| ref L_sensor | 0.962 | 0.957 | 0.958 | 0.973 | 0.959 | 0.964 | 0.972 |
| ref L | 0.982 | 0.978 | 0.992 | 0.973 | 0.982 | 0.982 | 0.983 |
n mine/non-mine by radius class: r<=4 190/18894, 4<r<=8 142/14097, r>8 59/10725

### AUC check by an independent computation (searchsorted pair count), population A
- e_c1: rank formula 0.7775, pair count 0.7775, pair count on raw cue 0.7662 (raw cue, not in-frame rank)
- e_c6: rank formula 0.7187, pair count 0.7187, pair count on raw cue 0.7050 (raw cue, not in-frame rank)
- e_c9: rank formula 0.6625, pair count 0.6625, pair count on raw cue 0.6523 (raw cue, not in-frame rank)
- e_c8: rank formula 0.6817, pair count 0.6817, pair count on raw cue 0.6504 (raw cue, not in-frame rank)

## 2. Spearman correlation of e_k with v_V and v_Th in P (population A labels)
| cue | non-mines: v_V | non-mines: v_Th | mines: v_V | mines: v_Th |
|---|---|---|---|---|
| c1 | +0.253 | -0.143 | +0.737 | -0.303 |
| c2 | +0.103 | -0.103 | +0.531 | -0.126 |
| c3 | -0.196 | +0.098 | -0.384 | +0.219 |
| c4 | +0.065 | -0.047 | +0.170 | -0.164 |
| c5 | +0.286 | -0.143 | +0.540 | -0.256 |
| c5y | +0.284 | -0.121 | +0.679 | -0.326 |
| c6 | +0.248 | -0.154 | +0.683 | -0.236 |
| c7 | +0.118 | -0.096 | +0.543 | -0.168 |
| c8 | +0.153 | -0.070 | +0.376 | -0.158 |
| c8b | +0.130 | -0.031 | +0.303 | -0.165 |
| c8y | +0.141 | -0.028 | +0.351 | -0.125 |
| c8yb | +0.122 | +0.045 | +0.291 | -0.179 |
| c9 | -0.144 | +0.560 | -0.264 | +0.679 |
| c9warm | -0.048 | +0.316 | -0.116 | +0.568 |
| c9cold | +0.048 | -0.322 | +0.119 | -0.573 |

## 3. Held-out-session logistic regression, population A (mine = label 2 or 1)
Fitted on two sessions, evaluated on the third (3 rotations). ll = mean held-out log-loss (nats/object, pooled over the 3 held-out sessions); dll = gain vs [L_sensor] alone in milli-nats/object (positive = better); AUC of pooled held-out logits.
| model | ll | dll (mnats) | AUC | dll morning | dll noon | dll afternoon |
|---|---|---|---|---|---|---|
| [L_sensor] | 0.06318 | 0 | 0.8183 | 0 | 0 | 0 |
| [L_sensor, e_c1] | 0.06183 | +1.35 | 0.8327 | -0.38 | +2.78 | +1.12 |
| [L_sensor, e_c2] | 0.06283 | +0.35 | 0.8196 | +0.55 | +0.72 | -0.34 |
| [L_sensor, e_c3] | 0.06440 | -1.23 | 0.8138 | -5.19 | +0.33 | +0.53 |
| [L_sensor, e_c4] | 0.06344 | -0.27 | 0.8165 | -0.13 | -0.50 | -0.09 |
| [L_sensor, e_c5] | 0.06384 | -0.67 | 0.8198 | -6.47 | +1.78 | +1.70 |
| [L_sensor, e_c5y] | 0.06029 | +2.89 | 0.8526 | +1.30 | +4.25 | +2.62 |
| [L_sensor, e_c6] | 0.06261 | +0.57 | 0.8238 | +0.90 | +0.95 | -0.26 |
| [L_sensor, e_c7] | 0.06259 | +0.58 | 0.8236 | +1.42 | +0.89 | -0.63 |
| [L_sensor, e_c8] | 0.06293 | +0.25 | 0.8160 | -3.33 | +1.85 | +1.58 |
| [L_sensor, e_c8b] | 0.06350 | -0.33 | 0.8186 | -4.70 | +1.36 | +1.66 |
| [L_sensor, e_c8y] | 0.06161 | +1.57 | 0.8312 | +1.91 | +1.61 | +1.19 |
| [L_sensor, e_c8yb] | 0.06302 | +0.16 | 0.8199 | -1.56 | +0.69 | +1.12 |
| [L_sensor, e_c9] | 0.06282 | +0.35 | 0.8271 | +0.92 | +0.20 | +0.01 |
| [L_sensor, e_c9warm] | 0.06296 | +0.22 | 0.8218 | +0.52 | +0.02 | +0.19 |
| [L_sensor, e_c9cold] | 0.06326 | -0.09 | 0.8176 | +0.01 | -0.03 | -0.25 |
| [L_sensor, v_V, v_Th] (reference: re-weighting the lab's own evidences) | 0.06579 | -2.61 | 0.8276 | -11.50 | +1.27 | +0.82 |

Nested selection (on the two training sessions, by inner leave-one-session-out log-loss): held-out morning: best1 ['c5y'], best3 ['c5y', 'c8b', 'c9']; held-out noon: best1 ['c5y'], best3 ['c5y', 'c9', 'c8y']; held-out afternoon: best1 ['c5y'], best3 ['c5y', 'c9', 'c8y']
Globally (by the held-out table above, optimistic): best1 c5y, best3 by single gains ['c5y', 'c8y', 'c1']
| [L_sensor + best1 nested] | 0.06029 | +2.89 | 0.8526 | +1.30 | +4.25 | +2.62 |
| [L_sensor + best3 nested] | 0.06074 | +2.43 | 0.8599 | -1.79 | +4.86 | +3.30 |
| [L_sensor + global best3 ['c5y', 'c8y', 'c1']] | 0.05999 | +3.18 | 0.8540 | +2.00 | +4.19 | +3.00 |

## 3. Held-out-session logistic regression, population B (mine = label 2)
Fitted on two sessions, evaluated on the third (3 rotations). ll = mean held-out log-loss (nats/object, pooled over the 3 held-out sessions); dll = gain vs [L_sensor] alone in milli-nats/object (positive = better); AUC of pooled held-out logits.
| model | ll | dll (mnats) | AUC | dll morning | dll noon | dll afternoon |
|---|---|---|---|---|---|---|
| [L_sensor] | 0.02160 | 0 | 0.9593 | 0 | 0 | 0 |
| [L_sensor, e_c1] | 0.02088 | +0.72 | 0.9718 | -0.95 | +1.76 | +0.93 |
| [L_sensor, e_c2] | 0.02101 | +0.59 | 0.9651 | +0.73 | +0.40 | +0.70 |
| [L_sensor, e_c3] | 0.02217 | -0.58 | 0.9554 | -1.86 | -0.14 | +0.08 |
| [L_sensor, e_c4] | 0.02164 | -0.04 | 0.9574 | +0.05 | +0.02 | -0.21 |
| [L_sensor, e_c5] | 0.02168 | -0.09 | 0.9643 | -2.20 | +0.95 | +0.56 |
| [L_sensor, e_c5y] | 0.02053 | +1.07 | 0.9751 | -0.07 | +2.07 | +0.83 |
| [L_sensor, e_c6] | 0.02090 | +0.69 | 0.9693 | +0.69 | +0.54 | +0.90 |
| [L_sensor, e_c7] | 0.02084 | +0.76 | 0.9677 | +1.50 | +0.48 | +0.41 |
| [L_sensor, e_c8] | 0.02089 | +0.71 | 0.9654 | -0.08 | +1.08 | +0.98 |
| [L_sensor, e_c8b] | 0.02172 | -0.12 | 0.9593 | -2.42 | +0.88 | +0.76 |
| [L_sensor, e_c8y] | 0.02085 | +0.74 | 0.9694 | +1.62 | +0.18 | +0.64 |
| [L_sensor, e_c8yb] | 0.02144 | +0.16 | 0.9621 | -0.34 | +0.40 | +0.33 |
| [L_sensor, e_c9] | 0.02176 | -0.17 | 0.9594 | -0.41 | +0.01 | -0.16 |
| [L_sensor, e_c9warm] | 0.02178 | -0.18 | 0.9595 | -0.48 | -0.02 | -0.12 |
| [L_sensor, e_c9cold] | 0.02168 | -0.08 | 0.9589 | -0.19 | -0.05 | -0.02 |
| [L_sensor, v_V, v_Th] (reference: re-weighting the lab's own evidences) | 0.02398 | -2.38 | 0.9655 | -9.87 | +0.75 | +0.66 |

Nested selection (on the two training sessions, by inner leave-one-session-out log-loss): held-out morning: best1 ['c5y'], best3 ['c5y', 'c8b', 'c1']; held-out noon: best1 ['c8y'], best3 ['c8y', 'c7', 'c4']; held-out afternoon: best1 ['c7'], best3 ['c7', 'c4', 'c9']
Globally (by the held-out table above, optimistic): best1 c5y, best3 by single gains ['c5y', 'c7', 'c8y']
| [L_sensor + best1 nested] | 0.02142 | +0.18 | 0.9724 | -0.07 | +0.18 | +0.41 |
| [L_sensor + best3 nested] | 0.02265 | -1.05 | 0.9679 | -4.65 | +1.06 | -0.40 |
| [L_sensor + global best3 ['c5y', 'c7', 'c8y']] | 0.02079 | +0.81 | 0.9762 | +0.25 | +1.07 | +1.01 |

## 4. What-if count (diagnostic), weights from population A (mine = label 2 or 1)
| score | AP missed | AT missed | answers on no box | of which label 1 / 0 / -1 / 3 / 2 | morning AP/AT/F | noon AP/AT/F | afternoon AP/AT/F |
|---|---|---|---|---|---|---|---|
| lab L | 91 | 62 | 138 | 62 / 65 / 9 / 2 / 0 | 21/44/67 | 48/3/18 | 22/15/53 |
| best1 nested [applied in window only] | 48 | 44 | 335 | 101 / 210 / 22 / 2 / 0 | 10/32/163 | 25/3/48 | 13/9/124 |
| best1 nested [applied to all objects] | 48 | 44 | 335 | 101 / 210 / 22 / 2 / 0 | 10/32/163 | 25/3/48 | 13/9/124 |
|  weights (w per nat of e, m_k) | morning: c5y w=0.767 m=1.38; noon: c5y w=0.491 m=1.45; afternoon: c5y w=0.644 m=1.39 | | | | | | |
| best3 nested [applied in window only] | 39 | 34 | 502 | 130 / 332 / 38 / 2 / 0 | 10/24/235 | 19/3/80 | 10/7/187 |
| best3 nested [applied to all objects] | 39 | 34 | 503 | 131 / 332 / 38 / 2 / 0 | 10/24/235 | 19/3/80 | 10/7/188 |
|  weights (w per nat of e, m_k) | morning: c5y w=0.808 m=1.38, c8b w=0.795 m=1.07, c9 w=0.278 m=0.78; noon: c5y w=0.498 m=1.45, c9 w=0.392 m=0.89, c8y w=0.350 m=1.13; afternoon: c5y w=0.650 m=1.39, c9 w=0.438 m=0.86, c8y w=0.341 m=1.08 | | | | | | |
| global best1 c5y [applied in window only] | 48 | 44 | 335 | 101 / 210 / 22 / 2 / 0 | 10/32/163 | 25/3/48 | 13/9/124 |
| global best1 c5y [applied to all objects] | 48 | 44 | 335 | 101 / 210 / 22 / 2 / 0 | 10/32/163 | 25/3/48 | 13/9/124 |
|  weights (w per nat of e, m_k) | morning: c5y w=0.767 m=1.38; noon: c5y w=0.491 m=1.45; afternoon: c5y w=0.644 m=1.39 | | | | | | |
| global best3 ['c5y', 'c8y', 'c1'] [applied in window only] | 53 | 42 | 336 | 108 / 204 / 22 / 2 / 0 | 10/31/166 | 30/3/45 | 13/8/125 |
| global best3 ['c5y', 'c8y', 'c1'] [applied to all objects] | 53 | 42 | 336 | 108 / 204 / 22 / 2 / 0 | 10/31/166 | 30/3/45 | 13/8/125 |
|  weights (w per nat of e, m_k) | morning: c5y w=0.736 m=1.38, c8y w=0.248 m=1.09, c1 w=-0.058 m=1.36; noon: c5y w=0.549 m=1.45, c8y w=0.295 m=1.13, c1 w=-0.204 m=1.42; afternoon: c5y w=0.593 m=1.39, c8y w=0.277 m=1.08, c1 w=-0.056 m=1.37 | | | | | | |

## 4. What-if count (diagnostic), weights from population B (mine = label 2)
| score | AP missed | AT missed | answers on no box | of which label 1 / 0 / -1 / 3 / 2 | morning AP/AT/F | noon AP/AT/F | afternoon AP/AT/F |
|---|---|---|---|---|---|---|---|
| lab L | 91 | 62 | 138 | 62 / 65 / 9 / 2 / 0 | 21/44/67 | 48/3/18 | 22/15/53 |
| best1 nested [applied in window only] | 80 | 50 | 232 | 81 / 134 / 15 / 2 / 0 | 12/34/134 | 49/3/23 | 19/13/75 |
| best1 nested [applied to all objects] | 80 | 50 | 232 | 81 / 134 / 15 / 2 / 0 | 12/34/134 | 49/3/23 | 19/13/75 |
|  weights (w per nat of e, m_k) | morning: c5y w=0.607 m=1.37; noon: c8y w=0.413 m=1.12; afternoon: c7 w=0.322 m=1.20 | | | | | | |
| best3 nested [applied in window only] | 76 | 48 | 286 | 81 / 182 / 21 / 2 / 0 | 13/31/163 | 46/3/29 | 17/14/94 |
| best3 nested [applied to all objects] | 76 | 48 | 286 | 81 / 182 / 21 / 2 / 0 | 13/31/163 | 46/3/29 | 17/14/94 |
|  weights (w per nat of e, m_k) | morning: c5y w=0.302 m=1.37, c8b w=0.742 m=1.06, c1 w=0.350 m=1.35; noon: c8y w=0.327 m=1.12, c7 w=0.265 m=1.26, c4 w=-0.124 m=1.08; afternoon: c7 w=0.480 m=1.20, c4 w=-0.381 m=1.07, c9 w=0.184 m=0.85 | | | | | | |
| global best1 c5y [applied in window only] | 58 | 46 | 265 | 96 / 148 / 19 / 2 / 0 | 12/34/134 | 32/3/34 | 14/9/97 |
| global best1 c5y [applied to all objects] | 58 | 46 | 265 | 96 / 148 / 19 / 2 / 0 | 12/34/134 | 32/3/34 | 14/9/97 |
|  weights (w per nat of e, m_k) | morning: c5y w=0.607 m=1.37; noon: c5y w=0.322 m=1.43; afternoon: c5y w=0.474 m=1.38 | | | | | | |
| global best3 ['c5y', 'c7', 'c8y'] [applied in window only] | 66 | 47 | 270 | 98 / 151 / 19 / 2 / 0 | 11/34/139 | 41/3/33 | 14/10/98 |
| global best3 ['c5y', 'c7', 'c8y'] [applied to all objects] | 66 | 47 | 270 | 98 / 151 / 19 / 2 / 0 | 11/34/139 | 41/3/33 | 14/10/98 |
|  weights (w per nat of e, m_k) | morning: c5y w=0.583 m=1.37, c7 w=0.007 m=1.21, c8y w=0.070 m=1.09; noon: c5y w=0.099 m=1.43, c7 w=0.196 m=1.26, c8y w=0.315 m=1.12; afternoon: c5y w=0.339 m=1.38, c7 w=0.139 m=1.20, c8y w=0.182 m=1.07 | | | | | | |

## 5. Cases that move under the best single cue (global best1 = c5y, weights fitted on the other two sessions, population A)
Missed targets (label-2 object of a box the lab misses): 149; of them L' >= 0: 61. False answers with label 0: 65; of them L' < 0: 6.
### 30 missed targets most raised
| fid | y | x | r | L | L' | label | box class | raw cue |
|---|---|---|---|---|---|---|---|---|
| f0045 | 254 | 309 | 2.50 | -1.34 | 2.22 | 2 | at_metal | 2.3 |
| f0031 | 89 | 435 | 4.88 | -2.77 | 0.46 | 2 | ap_plastic | 2.25 |
| f0022 | 43 | 397 | 6.10 | -0.53 | 2.70 | 2 | ap_metal | 2.59 |
| f0058 | 423 | 437 | 3.91 | -1.08 | 2.13 | 2 | ap_plastic | 2.28 |
| f0025 | 1 | 402 | 3.91 | -4.20 | -1.17 | 2 | ap_metal | 3.04 |
| f0017 | 451 | 232 | 3.91 | -1.52 | 1.50 | 2 | ap_plastic | 2.32 |
| f0018 | 387 | 212 | 3.91 | -1.44 | 1.47 | 2 | ap_plastic | 2.3 |
| f0194 | 17 | 327 | 3.12 | -0.20 | 2.58 | 2 | at_plastic | 4.84 |
| f0205 | 190 | 508 | 3.12 | -0.01 | 2.73 | 2 | ap_metal | 3.7 |
| f0023 | 123 | 419 | 3.91 | -0.99 | 1.75 | 2 | ap_metal | 2.4 |
| f0063 | 51 | 364 | 3.91 | -2.45 | 0.27 | 2 | at_metal | 1.91 |
| f0195 | 8 | 396 | 2.50 | -1.90 | 0.79 | 2 | at_plastic | 4.23 |
| f0003 | 222 | 4 | 14.90 | -1.66 | 1.03 | 2 | at_plastic | 3.29 |
| f0187 | 151 | 317 | 2.50 | -5.83 | -3.15 | 2 | ap_plastic | 4.53 |
| f0001 | 506 | 329 | 9.54 | -1.67 | 1.01 | 2 | ap_metal | 3.67 |
| f0172 | 1 | 138 | 4.88 | -5.31 | -2.66 | 2 | at_plastic | 2.56 |
| f0195 | 0 | 436 | 3.91 | -2.78 | -0.14 | 2 | at_plastic | 3.49 |
| f0068 | 257 | 240 | 2.50 | -2.60 | -0.03 | 2 | at_metal | 2.25 |
| f0166 | 25 | 102 | 4.88 | -0.02 | 2.55 | 2 | ap_metal | 2.9 |
| f0198 | 308 | 387 | 3.12 | -1.97 | 0.59 | 2 | ap_metal | 3.82 |
| f0217 | 24 | 55 | 3.91 | -1.50 | 1.03 | 2 | ap_metal | 2.36 |
| f0194 | 42 | 273 | 2.50 | -0.92 | 1.60 | 2 | at_plastic | 3.58 |
| f0213 | 244 | 205 | 3.91 | -1.13 | 1.39 | 2 | ap_plastic | 2.36 |
| f0167 | 67 | 135 | 3.91 | -0.43 | 2.04 | 2 | ap_metal | 2.32 |
| f0056 | 220 | 182 | 4.88 | -1.15 | 1.32 | 2 | ap_plastic | 2.75 |
| f0070 | 199 | 346 | 2.50 | -0.97 | 1.50 | 2 | at_metal | 2.29 |
| f0024 | 12 | 397 | 6.10 | -2.02 | 0.39 | 2 | ap_metal | 2.52 |
| f0043 | 442 | 357 | 9.54 | -2.14 | 0.27 | 2 | at_metal | 2.38 |
| f0067 | 221 | 314 | 3.91 | -3.55 | -1.14 | 2 | at_metal | 2.26 |
| f0021 | 0 | 387 | 14.90 | -1.38 | 0.97 | 2 | at_metal | 3.01 |
### 30 false answers (label 0, L >= 0) most lowered
| fid | y | x | r | L | L' | label | box class | raw cue |
|---|---|---|---|---|---|---|---|---|
| f0209 | 336 | 267 | 11.92 | 0.15 | -0.45 | 0 | - | 0.858 |
| f0201 | 259 | 229 | 7.63 | 0.34 | -0.26 | 0 | - | 0.695 |
| f0095 | 111 | 296 | 7.63 | 1.45 | 0.88 | 0 | - | 0.553 |
| f0183 | 200 | 359 | 9.54 | 1.22 | 0.66 | 0 | - | 0.838 |
| f0019 | 440 | 207 | 7.63 | 0.08 | -0.45 | 0 | - | 1.02 |
| f0103 | 408 | 479 | 14.90 | 0.77 | 0.26 | 0 | - | 0.776 |
| f0133 | 511 | 437 | 4.88 | 0.05 | -0.41 | 0 | - | 0.777 |
| f0107 | 325 | 598 | 9.54 | 0.27 | -0.15 | 0 | - | 0.686 |
| f0073 | 499 | 1 | 7.63 | 0.82 | 0.50 | 0 | - | 0.957 |
| f0063 | 194 | 195 | 4.88 | 0.50 | 0.33 | 0 | - | 1.25 |
| f0070 | 314 | 407 | 7.63 | 0.62 | 0.45 | 0 | - | 1.22 |
| f0146 | 421 | 547 | 7.63 | 2.68 | 2.53 | 0 | - | 0.985 |
| f0065 | 408 | 295 | 7.63 | 0.09 | -0.01 | 0 | - | 1.33 |
| f0022 | 170 | 129 | 6.10 | 0.77 | 0.75 | 0 | - | 1.35 |
| f0023 | 251 | 148 | 4.88 | 0.16 | 0.22 | 0 | - | 1.38 |
| f0213 | 15 | 585 | 7.63 | 1.57 | 1.64 | 0 | - | 0.938 |
| f0197 | 122 | 571 | 7.63 | 4.88 | 5.00 | 0 | - | 1.06 |
| f0196 | 374 | 504 | 2.00 | 0.08 | 0.48 | 0 | - | 2.04 |
| f0033 | 510 | 392 | 7.63 | 0.11 | 0.55 | 0 | - | 1.3 |
| f0213 | 327 | 367 | 7.63 | 0.04 | 0.69 | 0 | - | 1.2 |
| f0021 | 375 | 182 | 7.63 | 1.07 | 1.78 | 0 | - | 1.54 |
| f0210 | 104 | 429 | 3.91 | 0.45 | 1.20 | 0 | - | 1.51 |
| f0205 | 492 | 408 | 3.91 | 0.70 | 1.48 | 0 | - | 1.43 |
| f0202 | 309 | 470 | 3.12 | 0.29 | 1.20 | 0 | - | 2.32 |
| f0095 | 287 | 521 | 3.12 | 0.11 | 1.05 | 0 | - | 2.47 |
| f0143 | 302 | 422 | 3.91 | 1.89 | 2.85 | 0 | - | 2.29 |
| f0197 | 32 | 546 | 18.63 | 1.26 | 2.24 | 0 | - | 1.63 |
| f0162 | 208 | 512 | 7.63 | 3.62 | 4.65 | 0 | - | 1.24 |
| f0190 | 268 | 311 | 3.91 | 0.71 | 1.76 | 0 | - | 1.91 |
| f0078 | 81 | 435 | 3.91 | 1.74 | 2.83 | 0 | - | 1.95 |


## 4b. Threshold-matched control (all 217 frames; answers = score >= t)
| score | at t = 0 (AP/AT/F) | min total error over t | false ~138 | false ~335 | false ~502 |
|---|---|---|---|---|---|
| lab L | 91/62/138 | 281 at t=0.2 (102/65/114) | t=0.0: 91/62/138 (misses 153) | t=-1.1: 59/49/347 (misses 108) | t=-1.5: 46/42/527 (misses 88) |
| L' c5y (best1, pop A, held-out weights) | 48/44/335 | 293 at t=2.5 (118/102/73) | t=1.6: 101/85/137 (misses 186) | t=0.0: 48/44/335 (misses 92) | t=-0.6: 36/32/503 (misses 68) |
| L' best3 nested (pop A) | 39/34/503 | 312 at t=3.2 (125/102/85) | t=2.3: 102/82/139 (misses 184) | t=0.7: 62/43/326 (misses 105) | t=0.0: 39/34/503 (misses 73) |

Reading: at t = 0 most of the what-if change is a threshold move. The term w(e - m) is positive on average for objects with large e, and P objects have mean e about 1.4. At a fixed false-answer count, L'(c5y) beats L when answers are many (335 or 502 false answers) and loses at the lab's operating point (138 false answers). The minimum total error is not improved (293 vs 281).

Contact sheets: /tmp/p2/body/sheet_raised.png, /tmp/p2/body/sheet_lowered.png. Per-object cues: /tmp/p2/body/cues/*.npz; L' arrays: /tmp/p2/body/whatif.pkl.
