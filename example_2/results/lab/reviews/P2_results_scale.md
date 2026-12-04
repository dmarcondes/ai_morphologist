# P2 frame scale: estimate the frame's scale R from the lab's own answers, then compute scale-specific fields over the whole frame

Scripts (read-only on the lab):
- `reviews/P2_scale_common.py`: computes R_est and R_true.
- `reviews/P2_scale_fields.py`: computes the fields and their local maxima, one file per frame in `/tmp/p2/scale/fr/` (217/217 frames, no failures; 8–43 s per frame).
- `reviews/P2_scale_analyse.py`: analyses 0–5. Writes the tables below (also in `/tmp/p2/scale/RESULTS_tables.md`), `boxrank.pkl`, `scan.pkl` and `sheet.png`.
- `reviews/P2_scale_check.py`: field values against direct pixel-mask computations.
- `reviews/P2_scale_verify.py`: independent recomputation of headline numbers.

## Summary (facts)
1. The target-free scale works. The baseline is reproduced (91/62/138). No frame was skipped; 20 frames had fewer than 3 answered objects and used the median. R_est/R_true has median 1.00 (q10 0.83, q90 1.26). The share within x1.25 is 0.93 in the morning, 0.82 at noon and 0.71 in the afternoon. Tables with R_est and R_true are nearly the same.
2. At AT scale, the dome field F1 puts the lab's missed morning at_metal boxes on top of their frames: 26/31 (0.84) are in the top-5 with R_est (0.81 with R_true). 0.66 of all 44 morning missed AT boxes are within top-k. Over the 47 frames with AT misses (all sessions), a median of 5 non-box maxima rank above the frame's median missed AT box (F1, R_est). But F1 ranks the morning AT boxes the lab finds poorly (0.26 in top-k). It does nothing for the noon or afternoon misses (0/3 and 0/15 in top-k). Missed AP boxes are rarely on top in any field: top-k share ≤ 0.12, and at most 0.38 in the top-10, for F6. F2/F3/F4 rank the found boxes well (F4: 0.84 in top-k) and the missed ones poorly (0.15–0.18). The thermal field F5 is poor for missed boxes (AT 0.16, AP 0.02).
3. At the lab's objects (P: L_sensor in [-6,3]; 825 mines vs 43,716 non-mines; [L_sensor] held-out log-loss 0.06318), the best single e is F2max: +2.72 mnats/object (R_est), +2.78 (R_true). F1AT gives +1.14. Gains do not hold across sessions. Nested selection on the training sessions picks a different field in each rotation and loses: best1 -0.71, best2 -0.24 mnats (R_est); -1.41 and -1.09 (R_true). With mine = label 2 only, the best single is F1AT at +2.5 mnats (R_est and R_true), and nested selection gives -0.69 (best1) and +0.50 (best2) with R_est.
4. In the count, the nested choices do not beat the lab. The minimum total over t is 303 and 305 (R_est best1, best2) and 294 and 298 (R_true), against 282 for lab L at t = 0.5 (113/77/92). They trade misses for false answers: at t = 0, 62/49/287 against 91/62/138. A fixed F1AT term, chosen after seeing table 1.M (optimistic) with weights 0.23–0.40 fitted on the other sessions, gives a minimum total of 255 at t = 1.25 (113/74/68), against 282. It also gives 143 misses at 129 false, against 153 at 138 for lab L, and 177 misses at 80 false, against 190 at 92. F6max gives 284 (R_est) and 279 (R_true); the other fixed choices give 290–308.
5. The gain from F1AT mostly removes false answers: 92 → 68, with morning 45 → 33 and afternoon 38 → 28. AT misses barely move: 77 → 74, morning 56 → 55. Every one of the 31 missed morning at_metal boxes has a lab object inside it (label 2, L -5.3 to -0.04), and for the 26 boxes in the F1 top-5 the object sits within 4.5 px of the box's F1 maximum, with e_F1AT 5.6–7.5. At the held-out weight, L' reaches ≥ 0 for only 7 of the 31.
6. Recomputed independently (`P2_scale_verify.py`, own greedy matcher and plain Newton-IRLS logistic): F1 top-5 share 26/31 = 0.84; lab L at t = 0.5: 113/77/92 = 282; L'(F1AT, R_est): minimum total 255 at t = 1.25 (113/74/68), with the same held-out weights (0.337/0.228/0.396).

## Definitions, and where they differ from the brief
- R_est = 75th percentile (numpy linear interpolation) of r over objects with L >= 0 if there are at least 3, else the median; no frame had none. R_true is as briefed.
- Factor set: AT uses {0.8, 1, 1.25}·R; AP uses {0.3, 0.45, 0.65}·R, min 1.5. Responses are combined by the **max of robust z-scores**, where z = (v − median)/(1.4826·MAD) over every 3rd pixel of the frame. F6 = z(F1 combined) + z(F2 combined), a field of its own with its own maxima. It is not a sum of evidences.
- F1 is the P1 statistic, computed exactly as in `P1_radial.sym_map`: RGB smoothed by a Gaussian of 0.7 px, integer radius round(ρ), but min 2 instead of P1's 3 (so AP scales are possible), eps = 2 grey levels. Computed by cumulative 1-px ring sums. It equals P1's `sym_map` to 5 digits at 8 test points. F2–F5 use `whiten` and `thermal_scalar` from `operators/final/model.py`. F2 and F4 use Fourier-domain Gaussians: within 0.2% (F2) of scipy.ndimage; F4 equals a direct mask computation. F3 and F5 equal direct masks to 4 digits. Disc: d ≤ ρ; annulus: 1.3ρ < d ≤ 2ρ; ring: |d − ρ| ≤ 1. Reflect padding.
- F5 deviation: there is **no 6-px max filter on the map**. A max filter creates flat plateaus with ill-defined maxima. Instead, maxima are taken on the unfiltered |disc − annulus| map, and the 6-px registration tolerance is applied at matching: box ±6 px; lab-object radius max(6, 0.6ρ0).
- Local maxima: v equals the maximum over a disc of radius ρ0 (AT: ρ0 = R; AP: ρ0 = max(0.45R, 1.5)); one pixel is kept per plateau. Evidence e = −ln(rank/N), rank 1 = highest.
- Box rank: rank of the highest maximum within the box ±2 px (F5 ±6). A box with no maximum gets rank 10^6 (at most 4% of boxes). k = number of boxes of the same class group (AT or AP) in the frame. "Found / missed" follows the lab's L >= 0 and `P2_panel.match`. The at_metal morning missed set has 31 boxes, not about 27.
- Rivals: for each frame and class group with missed boxes, med = median rank of the missed boxes. The count is the number of maxima ranked above med that lie within tol of no box of any class.
- Lab objects: e = evidence of the best maximum within max(2, 0.6ρ0) of the object (F5: max(6, 0.6ρ0)), 0 if there is none; e_max = max over the AT and AP classes. Logistic: L2 1e-4 on standardised features, as in `P2_body_analyse.py`. Nested best1 and best2: greedy forward selection over 18 features (6 fields × {AT, AP, max}) by inner leave-one-session-out log-loss on the two training sessions.
- Count: L' = L + Σ w_k(e_k − m_k), with w_k = β_k/β_{L_sensor} from the fit on the other two sessions (population A), applied to all objects. Answers are L' ≥ t, t = −1..4 in steps of 0.25. "Misses at ~90 / ~138 F" is the threshold whose false count is nearest. Besides the nested choices, a few **fixed** choices were added; they were chosen after looking at the tables, so they are optimistic. Weights are still fitted held out.
- Contact sheet: the crop spans all boxes and the top-10 maxima plus 25 px, so it is often almost the whole frame. Yellow circles have radius R_est and show the rank. In f0014 the missed box holds no F1 maximum (rank 10^6).

## What failed / caveats
- The first run of the fields had float noise in the wrapped FFT coordinate grid. It flipped pixels at exactly integer radii in and out of discs and annuli (about 1% on F3/F5, more at ρ = 1.5). It was fixed by rounding the grid, and everything was recomputed from scratch.
- The nested field selection is unstable: a different field wins in each rotation. The held-out gains of single fields change sign between sessions. The one result below 282 (F1AT, 255) uses a field picked after seeing the box tables. It is a diagnostic, not a held-out result.
- R_true depends on hand-drawn box sizes; for frames without AT boxes it uses the AP/0.45 rule.

## 0. Baseline: 217 frames; L >= 0 gives AP missed 91, AT missed 62, answers on no box 138 (target 91/62/138)

### Scale ratio R_est / R_true by session
| session | frames | skipped (no L>=0 object) | q10 | q25 | median | q75 | q90 | share in [1/1.25, 1.25] | frames with <3 answered objects (median used) |
|---|---|---|---|---|---|---|---|---|---|
| morning | 75 | 0 | 0.83 | 0.87 | 0.95 | 1.06 | 1.18 | 0.93 | 2 |
| noon | 83 | 0 | 0.79 | 0.92 | 1.01 | 1.12 | 1.21 | 0.82 | 9 |
| afternoon | 59 | 0 | 0.91 | 0.94 | 1.06 | 1.22 | 1.40 | 0.71 | 9 |
| all | 217 | 0 | 0.83 | 0.91 | 1.00 | 1.13 | 1.26 | 0.83 | 20 |

### 1.AT (AT boxes at AT scale), scale R_est. Cell: n: share top-k / top-2k / top-10 / median rank (k = number of AT boxes in the frame)
| field | morning found | morning MISSED | noon found | noon MISSED | afternoon found | afternoon MISSED | all found | all MISSED |
|---|---|---|---|---|---|---|---|---|
| F1 dome | 535: 0.26 / 0.34 / 0.29 / 50 | 44: 0.66 / 0.66 / 0.64 / 3 | 480: 0.77 / 0.89 / 0.81 / 4 | 3: 0.00 / 0.33 / 0.33 / 106 | 287: 0.68 / 0.79 / 0.73 / 4 | 15: 0.00 / 0.00 / 0.07 / 51 | 1302: 0.54 / 0.64 / 0.58 / 7 | 62: 0.47 / 0.48 / 0.48 / 14 |
| F2 blob | 535: 0.41 / 0.50 / 0.43 / 16 | 44: 0.16 / 0.36 / 0.18 / 53 | 480: 0.67 / 0.83 / 0.78 / 5 | 3: 0.00 / 0.00 / 0.00 / 124 | 287: 0.69 / 0.81 / 0.79 / 4 | 15: 0.27 / 0.40 / 0.53 / 10 | 1302: 0.57 / 0.69 / 0.64 / 6 | 62: 0.18 / 0.35 / 0.26 / 47 |
| F3 disc | 535: 0.45 / 0.56 / 0.47 / 12 | 44: 0.16 / 0.30 / 0.16 / 63 | 480: 0.69 / 0.84 / 0.79 / 5 | 3: 0.00 / 0.00 / 0.00 / 84 | 287: 0.71 / 0.83 / 0.79 / 4 | 15: 0.13 / 0.27 / 0.33 / 83 | 1302: 0.60 / 0.72 / 0.66 / 5 | 62: 0.15 / 0.27 / 0.19 / 64 |
| F4 rim | 535: 0.73 / 0.81 / 0.75 / 5 | 44: 0.18 / 0.30 / 0.18 / 66 | 480: 0.94 / 0.98 / 0.96 / 4 | 3: 0.00 / 0.00 / 0.00 / 73 | 287: 0.86 / 0.94 / 0.91 / 4 | 15: 0.07 / 0.13 / 0.20 / 92 | 1302: 0.84 / 0.90 / 0.86 / 4 | 62: 0.15 / 0.24 / 0.18 / 68 |
| F5 therm | 535: 0.83 / 0.89 / 0.84 / 5 | 44: 0.16 / 0.20 / 0.20 / 247 | 480: 0.35 / 0.38 / 0.37 / 49 | 3: 0.33 / 0.33 / 0.33 / 371 | 287: 0.44 / 0.54 / 0.51 / 10 | 15: 0.13 / 0.20 / 0.20 / 48 | 1302: 0.57 / 0.63 / 0.59 / 7 | 62: 0.16 / 0.21 / 0.21 / 226 |
| F6 F1+F2 | 535: 0.52 / 0.66 / 0.55 / 9 | 44: 0.45 / 0.66 / 0.43 / 13 | 480: 0.81 / 0.94 / 0.89 / 4 | 3: 0.00 / 0.33 / 0.33 / 183 | 287: 0.79 / 0.90 / 0.86 / 4 | 15: 0.13 / 0.47 / 0.53 / 9 | 1302: 0.68 / 0.82 / 0.74 / 5 | 62: 0.35 / 0.60 / 0.45 / 13 |
Median number of AT-scale maxima per frame: F1 1081, F2 642, F3 621, F4 912, F5 506, F6 954; share of boxes with no maximum in the box: F1 0.00, F2 0.01, F3 0.01, F4 0.01, F5 0.02, F6 0.00

### 1.AT (AT boxes at AT scale), scale R_true. Cell: n: share top-k / top-2k / top-10 / median rank (k = number of AT boxes in the frame)
| field | morning found | morning MISSED | noon found | noon MISSED | afternoon found | afternoon MISSED | all found | all MISSED |
|---|---|---|---|---|---|---|---|---|
| F1 dome | 535: 0.27 / 0.34 / 0.29 / 58 | 44: 0.64 / 0.66 / 0.64 / 2 | 480: 0.76 / 0.85 / 0.79 / 4 | 3: 0.00 / 0.33 / 0.33 / 106 | 287: 0.59 / 0.69 / 0.63 / 5 | 15: 0.07 / 0.07 / 0.13 / 146 | 1302: 0.52 / 0.60 / 0.55 / 7 | 62: 0.47 / 0.50 / 0.50 / 10 |
| F2 blob | 535: 0.40 / 0.50 / 0.44 / 17 | 44: 0.14 / 0.27 / 0.14 / 57 | 480: 0.70 / 0.85 / 0.80 / 5 | 3: 0.00 / 0.00 / 0.00 / 145 | 287: 0.70 / 0.81 / 0.79 / 4 | 15: 0.53 / 0.73 / 0.80 / 4 | 1302: 0.58 / 0.70 / 0.65 / 6 | 62: 0.23 / 0.37 / 0.29 / 34 |
| F3 disc | 535: 0.44 / 0.58 / 0.46 / 13 | 44: 0.11 / 0.25 / 0.16 / 74 | 480: 0.73 / 0.85 / 0.79 / 4 | 3: 0.00 / 0.00 / 0.00 / 103 | 287: 0.72 / 0.84 / 0.79 / 4 | 15: 0.53 / 0.73 / 0.80 / 4 | 1302: 0.61 / 0.74 / 0.66 / 5 | 62: 0.21 / 0.35 / 0.31 / 35 |
| F4 rim | 535: 0.73 / 0.81 / 0.75 / 5 | 44: 0.14 / 0.23 / 0.11 / 69 | 480: 0.95 / 0.99 / 0.95 / 4 | 3: 0.00 / 0.00 / 0.00 / 84 | 287: 0.86 / 0.95 / 0.92 / 4 | 15: 0.53 / 0.60 / 0.60 / 5 | 1302: 0.84 / 0.91 / 0.86 / 4 | 62: 0.23 / 0.31 / 0.23 / 34 |
| F5 therm | 535: 0.82 / 0.89 / 0.84 / 4 | 44: 0.18 / 0.23 / 0.23 / 216 | 480: 0.35 / 0.39 / 0.38 / 43 | 3: 0.33 / 0.33 / 0.33 / 376 | 287: 0.42 / 0.53 / 0.49 / 11 | 15: 0.13 / 0.13 / 0.13 / 254 | 1302: 0.56 / 0.63 / 0.59 / 7 | 62: 0.18 / 0.21 / 0.21 / 237 |
| F6 F1+F2 | 535: 0.52 / 0.64 / 0.56 / 8 | 44: 0.57 / 0.73 / 0.55 / 10 | 480: 0.81 / 0.94 / 0.87 / 4 | 3: 0.00 / 0.33 / 0.33 / 178 | 287: 0.76 / 0.89 / 0.84 / 4 | 15: 0.40 / 0.67 / 0.67 / 4 | 1302: 0.68 / 0.81 / 0.74 / 5 | 62: 0.50 / 0.69 / 0.56 / 9 |
Median number of AT-scale maxima per frame: F1 903, F2 552, F3 525, F4 775, F5 465, F6 803; share of boxes with no maximum in the box: F1 0.01, F2 0.01, F3 0.01, F4 0.00, F5 0.01, F6 0.00

### 1.AP (AP boxes at AP scale), scale R_est. Cell: n: share top-k / top-2k / top-10 / median rank (k = number of AP boxes in the frame)
| field | morning found | morning MISSED | noon found | noon MISSED | afternoon found | afternoon MISSED | all found | all MISSED |
|---|---|---|---|---|---|---|---|---|
| F1 dome | 26: 0.00 / 0.00 / 0.00 / 376 | 21: 0.00 / 0.00 / 0.00 / 955 | 175: 0.30 / 0.40 / 0.45 / 17 | 48: 0.04 / 0.08 / 0.15 / 89 | 107: 0.22 / 0.36 / 0.39 / 28 | 22: 0.14 / 0.36 / 0.45 / 15 | 308: 0.25 / 0.35 / 0.39 / 39 | 91: 0.05 / 0.13 / 0.19 / 100 |
| F2 blob | 26: 0.35 / 0.54 / 0.69 / 4 | 21: 0.10 / 0.10 / 0.52 / 9 | 175: 0.42 / 0.67 / 0.71 / 6 | 48: 0.06 / 0.12 / 0.21 / 20 | 107: 0.38 / 0.64 / 0.76 / 5 | 22: 0.09 / 0.14 / 0.27 / 18 | 308: 0.40 / 0.65 / 0.72 / 5 | 91: 0.08 / 0.12 / 0.30 / 19 |
| F3 disc | 26: 0.35 / 0.50 / 0.73 / 5 | 21: 0.10 / 0.10 / 0.43 / 14 | 175: 0.51 / 0.75 / 0.85 / 5 | 48: 0.02 / 0.10 / 0.29 / 23 | 107: 0.36 / 0.61 / 0.68 / 5 | 22: 0.00 / 0.14 / 0.18 / 66 | 308: 0.44 / 0.68 / 0.78 / 5 | 91: 0.03 / 0.11 / 0.30 / 28 |
| F4 rim | 26: 0.42 / 0.58 / 0.81 / 3 | 21: 0.10 / 0.10 / 0.38 / 16 | 175: 0.58 / 0.73 / 0.81 / 4 | 48: 0.04 / 0.12 / 0.23 / 24 | 107: 0.36 / 0.60 / 0.67 / 5 | 22: 0.00 / 0.14 / 0.27 / 47 | 308: 0.49 / 0.67 / 0.76 / 4 | 91: 0.04 / 0.12 / 0.27 / 33 |
| F5 therm | 26: 0.31 / 0.35 / 0.46 / 11 | 21: 0.00 / 0.00 / 0.10 / 266 | 175: 0.13 / 0.19 / 0.21 / 92 | 48: 0.02 / 0.04 / 0.06 / 347 | 107: 0.14 / 0.18 / 0.24 / 243 | 22: 0.05 / 0.05 / 0.05 / 666 | 308: 0.15 / 0.20 / 0.24 / 99 | 91: 0.02 / 0.03 / 0.07 / 321 |
| F6 F1+F2 | 26: 0.23 / 0.38 / 0.46 / 12 | 21: 0.10 / 0.10 / 0.10 / 65 | 175: 0.54 / 0.77 / 0.84 / 4 | 48: 0.10 / 0.17 / 0.38 / 12 | 107: 0.47 / 0.73 / 0.82 / 4 | 22: 0.18 / 0.32 / 0.59 / 8 | 308: 0.49 / 0.72 / 0.80 / 4 | 91: 0.12 / 0.19 / 0.36 / 14 |
Median number of AP-scale maxima per frame: F1 4884, F2 3038, F3 3126, F4 3346, F5 1748, F6 4434; share of boxes with no maximum in the box: F1 0.00, F2 0.00, F3 0.01, F4 0.00, F5 0.03, F6 0.00

### 1.AP (AP boxes at AP scale), scale R_true. Cell: n: share top-k / top-2k / top-10 / median rank (k = number of AP boxes in the frame)
| field | morning found | morning MISSED | noon found | noon MISSED | afternoon found | afternoon MISSED | all found | all MISSED |
|---|---|---|---|---|---|---|---|---|
| F1 dome | 26: 0.00 / 0.00 / 0.04 / 185 | 21: 0.00 / 0.00 / 0.00 / 824 | 175: 0.33 / 0.43 / 0.48 / 12 | 48: 0.02 / 0.04 / 0.12 / 182 | 107: 0.27 / 0.39 / 0.44 / 25 | 22: 0.14 / 0.36 / 0.45 / 11 | 308: 0.28 / 0.38 / 0.43 / 24 | 91: 0.04 / 0.11 / 0.18 / 235 |
| F2 blob | 26: 0.35 / 0.54 / 0.69 / 4 | 21: 0.10 / 0.10 / 0.52 / 7 | 175: 0.41 / 0.68 / 0.71 / 6 | 48: 0.08 / 0.15 / 0.25 / 20 | 107: 0.42 / 0.67 / 0.79 / 5 | 22: 0.05 / 0.05 / 0.36 / 13 | 308: 0.41 / 0.67 / 0.73 / 5 | 91: 0.08 / 0.11 / 0.34 / 18 |
| F3 disc | 26: 0.35 / 0.50 / 0.81 / 4 | 21: 0.10 / 0.14 / 0.57 / 10 | 175: 0.47 / 0.72 / 0.82 / 5 | 48: 0.04 / 0.15 / 0.35 / 15 | 107: 0.33 / 0.64 / 0.74 / 5 | 22: 0.05 / 0.09 / 0.23 / 49 | 308: 0.41 / 0.68 / 0.79 / 5 | 91: 0.05 / 0.13 / 0.37 / 15 |
| F4 rim | 26: 0.46 / 0.58 / 0.85 / 3 | 21: 0.10 / 0.10 / 0.43 / 19 | 175: 0.54 / 0.75 / 0.79 / 4 | 48: 0.06 / 0.08 / 0.21 / 22 | 107: 0.42 / 0.64 / 0.71 / 5 | 22: 0.00 / 0.05 / 0.27 / 43 | 308: 0.49 / 0.70 / 0.77 / 4 | 91: 0.05 / 0.08 / 0.27 / 24 |
| F5 therm | 26: 0.27 / 0.42 / 0.46 / 13 | 21: 0.00 / 0.00 / 0.10 / 231 | 175: 0.12 / 0.14 / 0.16 / 100 | 48: 0.00 / 0.00 / 0.06 / 352 | 107: 0.13 / 0.16 / 0.23 / 240 | 22: 0.05 / 0.05 / 0.05 / 612 | 308: 0.14 / 0.17 / 0.21 / 111 | 91: 0.01 / 0.01 / 0.07 / 326 |
| F6 F1+F2 | 26: 0.23 / 0.38 / 0.62 / 8 | 21: 0.10 / 0.10 / 0.10 / 62 | 175: 0.53 / 0.75 / 0.82 / 4 | 48: 0.08 / 0.19 / 0.38 / 14 | 107: 0.50 / 0.73 / 0.82 / 4 | 22: 0.14 / 0.41 / 0.59 / 7 | 308: 0.50 / 0.71 / 0.81 / 4 | 91: 0.10 / 0.22 / 0.36 / 15 |
Median number of AP-scale maxima per frame: F1 4100, F2 2392, F3 2485, F4 2861, F5 1467, F6 3566; share of boxes with no maximum in the box: F1 0.00, F2 0.01, F3 0.01, F4 0.00, F5 0.04, F6 0.00

### 1.M at_metal boxes in morning frames missed by the lab (AT scale): share in top-5 / top-10 (n)
| field | R_est top-5 | R_est top-10 | R_true top-5 | R_true top-10 | found at_metal morning, R_true top-5 / top-10 |
|---|---|---|---|---|---|
| F1 dome | 0.84 (31) | 0.84 | 0.81 (31) | 0.84 | 0.35 / 0.37 (68) |
| F2 blob | 0.06 (31) | 0.16 | 0.03 (31) | 0.13 | 0.57 / 0.75 (68) |
| F3 disc | 0.06 (31) | 0.16 | 0.06 (31) | 0.16 | 0.57 / 0.72 (68) |
| F4 rim | 0.03 (31) | 0.23 | 0.03 (31) | 0.13 | 0.40 / 0.74 (68) |
| F5 therm | 0.00 (31) | 0.03 | 0.00 (31) | 0.03 | 0.19 / 0.69 (68) |
| F6 F1+F2 | 0.26 (31) | 0.52 | 0.32 (31) | 0.68 | 0.40 / 0.62 (68) |

## 2. Rivals: per frame (and class group) with missed boxes, number of maxima not within tol of any box that rank above the median rank of the missed boxes of that frame; median (mean) over frames
| field | scale | AT: frames | AT rivals median (mean) | AP: frames | AP rivals median (mean) |
|---|---|---|---|---|---|
| F1 dome | R_est | 47 | 5.0 (92.3) | 74 | 149.5 (608.8) |
| F1 dome | R_true | 47 | 5.0 (145.3) | 74 | 231.5 (644.3) |
| F2 blob | R_est | 47 | 36.0 (100.5) | 74 | 9.5 (77.1) |
| F2 blob | R_true | 47 | 36.0 (92.6) | 74 | 7.0 (72.4) |
| F3 disc | R_est | 47 | 57.0 (100.0) | 74 | 16.0 (133.0) |
| F3 disc | R_true | 47 | 47.0 (105.2) | 74 | 7.0 (91.9) |
| F4 rim | R_est | 47 | 73.0 (158.3) | 74 | 14.5 (117.3) |
| F4 rim | R_true | 47 | 64.0 (132.7) | 74 | 12.5 (103.4) |
| F5 therm | R_est | 47 | 234.0 (283.7) | 74 | 300.5 (502.4) |
| F5 therm | R_true | 47 | 227.0 (295.2) | 74 | 307.5 (461.9) |
| F6 F1+F2 | R_est | 47 | 5.0 (54.4) | 74 | 11.5 (117.4) |
| F6 F1+F2 | R_true | 47 | 3.0 (56.7) | 74 | 10.0 (106.0) |

## 3. Lab objects, scale R_est, population A (mine = label 2|1): n mine 825, non-mine 43716
dll = held-out-session log-loss gain vs [L_sensor] in milli-nats/object (positive = better); AUC_e = AUC of e alone in P; AUC_ho = held-out AUC of the logistic score.
| model | AUC_e | ll | dll | AUC_ho | dll morning | dll noon | dll afternoon |
|---|---|---|---|---|---|---|---|
| [L_sensor] | 0.834 | 0.06318 | 0 | 0.8183 | 0 | 0 | 0 |
| + e_F1AT | 0.704 | 0.06204 | +1.14 | 0.8209 | +1.63 | +2.07 | -0.57 |
| + e_F1AP | 0.646 | 0.06286 | +0.31 | 0.8153 | -3.37 | +1.89 | +1.78 |
| + e_F1max | 0.709 | 0.06200 | +1.17 | 0.8216 | -1.26 | +2.48 | +1.80 |
| + e_F2AT | 0.647 | 0.06383 | -0.66 | 0.8172 | +0.85 | +0.51 | -3.64 |
| + e_F2AP | 0.707 | 0.06182 | +1.35 | 0.8313 | -3.05 | +4.00 | +2.11 |
| + e_F2max | 0.779 | 0.06046 | +2.72 | 0.8413 | +1.17 | +5.00 | +1.20 |
| + e_F3AT | 0.627 | 0.06382 | -0.65 | 0.8156 | +0.10 | +0.19 | -2.47 |
| + e_F3AP | 0.662 | 0.06287 | +0.31 | 0.8214 | -0.24 | +1.78 | -1.11 |
| + e_F3max | 0.724 | 0.06242 | +0.75 | 0.8249 | +1.43 | +2.36 | -2.03 |
| + e_F4AT | 0.626 | 0.06366 | -0.49 | 0.8163 | -0.68 | -0.01 | -0.93 |
| + e_F4AP | 0.656 | 0.06346 | -0.29 | 0.8140 | -1.76 | +0.93 | -0.47 |
| + e_F4max | 0.735 | 0.06306 | +0.11 | 0.8181 | +0.03 | +1.28 | -1.35 |
| + e_F5AT | 0.581 | 0.06344 | -0.27 | 0.8179 | -0.54 | -0.11 | -0.22 |
| + e_F5AP | 0.648 | 0.06250 | +0.67 | 0.8258 | +1.70 | +0.75 | -0.41 |
| + e_F5max | 0.660 | 0.06269 | +0.49 | 0.8257 | +1.38 | +0.46 | -0.34 |
| + e_F6AT | 0.736 | 0.06255 | +0.62 | 0.8244 | +2.98 | +1.98 | -3.43 |
| + e_F6AP | 0.699 | 0.06254 | +0.64 | 0.8243 | -5.72 | +3.79 | +2.61 |
| + e_F6max | 0.778 | 0.06124 | +1.93 | 0.8362 | -2.10 | +4.71 | +2.16 |
| + best1 nested [['F6AP'], ['F2max'], ['F6AT']] | - | 0.06389 | -0.71 | 0.8199 | -5.72 | +5.00 | -3.43 |
| + best2 nested [['F6AP', 'F5max'], ['F2max', 'F4AP'], ['F6AT', 'F5AP']] | - | 0.06341 | -0.24 | 0.8260 | -2.72 | +4.15 | -3.64 |
| L (lab final, reference AUC in P) | 0.906 | | | | | | |

## 3. Lab objects, scale R_est, population B (mine = label 2): n mine 391, non-mine 43716
dll = held-out-session log-loss gain vs [L_sensor] in milli-nats/object (positive = better); AUC_e = AUC of e alone in P; AUC_ho = held-out AUC of the logistic score.
| model | AUC_e | ll | dll | AUC_ho | dll morning | dll noon | dll afternoon |
|---|---|---|---|---|---|---|---|
| [L_sensor] | 0.962 | 0.02160 | 0 | 0.9593 | 0 | 0 | 0 |
| + e_F1AT | 0.848 | 0.01909 | +2.51 | 0.9782 | +5.35 | +2.18 | +0.22 |
| + e_F1AP | 0.675 | 0.02122 | +0.38 | 0.9627 | -0.61 | +0.85 | +0.69 |
| + e_F1max | 0.813 | 0.01999 | +1.60 | 0.9753 | +2.39 | +1.62 | +0.83 |
| + e_F2AT | 0.751 | 0.02139 | +0.21 | 0.9639 | +1.58 | +0.53 | -1.52 |
| + e_F2AP | 0.734 | 0.02130 | +0.30 | 0.9673 | -1.84 | +1.90 | +0.22 |
| + e_F2max | 0.856 | 0.02023 | +1.37 | 0.9720 | +0.58 | +3.02 | -0.04 |
| + e_F3AT | 0.746 | 0.02146 | +0.13 | 0.9618 | +1.20 | +0.32 | -1.13 |
| + e_F3AP | 0.735 | 0.02116 | +0.43 | 0.9662 | -0.28 | +1.80 | -0.69 |
| + e_F3max | 0.851 | 0.02031 | +1.28 | 0.9701 | +1.66 | +2.76 | -1.02 |
| + e_F4AT | 0.751 | 0.02168 | -0.08 | 0.9604 | +0.35 | -0.20 | -0.33 |
| + e_F4AP | 0.716 | 0.02156 | +0.04 | 0.9621 | -1.78 | +1.31 | +0.09 |
| + e_F4max | 0.863 | 0.02057 | +1.02 | 0.9674 | +0.53 | +2.01 | +0.19 |
| + e_F5AT | 0.653 | 0.02158 | +0.02 | 0.9599 | +0.21 | -0.03 | -0.11 |
| + e_F5AP | 0.716 | 0.02110 | +0.49 | 0.9630 | +1.34 | +0.44 | -0.26 |
| + e_F5max | 0.729 | 0.02120 | +0.40 | 0.9625 | +1.07 | +0.31 | -0.12 |
| + e_F6AT | 0.885 | 0.01998 | +1.62 | 0.9768 | +5.42 | +2.07 | -2.62 |
| + e_F6AP | 0.738 | 0.02128 | +0.32 | 0.9661 | -2.64 | +2.06 | +0.86 |
| + e_F6max | 0.877 | 0.02000 | +1.59 | 0.9783 | +0.31 | +3.29 | +0.59 |
| + best1 nested [['F6AP'], ['F1AT'], ['F6AT']] | - | 0.02229 | -0.69 | 0.9683 | -2.64 | +2.18 | -2.62 |
| + best2 nested [['F6AP', 'F1AT'], ['F1AT', 'F5max'], ['F6AT', 'F5AP']] | - | 0.02109 | +0.50 | 0.9777 | +0.84 | +2.60 | -2.60 |
| L (lab final, reference AUC in P) | 0.982 | | | | | | |

## 3. Lab objects, scale R_true, population A (mine = label 2|1): n mine 825, non-mine 43716
dll = held-out-session log-loss gain vs [L_sensor] in milli-nats/object (positive = better); AUC_e = AUC of e alone in P; AUC_ho = held-out AUC of the logistic score.
| model | AUC_e | ll | dll | AUC_ho | dll morning | dll noon | dll afternoon |
|---|---|---|---|---|---|---|---|
| [L_sensor] | 0.834 | 0.06318 | 0 | 0.8183 | 0 | 0 | 0 |
| + e_F1AT | 0.708 | 0.06207 | +1.10 | 0.8210 | +1.37 | +2.51 | -1.01 |
| + e_F1AP | 0.661 | 0.06243 | +0.74 | 0.8216 | -2.63 | +2.33 | +1.89 |
| + e_F1max | 0.718 | 0.06155 | +1.62 | 0.8265 | -0.64 | +2.99 | +1.99 |
| + e_F2AT | 0.642 | 0.06381 | -0.64 | 0.8173 | +1.03 | +0.58 | -3.85 |
| + e_F2AP | 0.716 | 0.06139 | +1.78 | 0.8334 | -3.69 | +5.12 | +2.66 |
| + e_F2max | 0.779 | 0.06040 | +2.78 | 0.8415 | -0.86 | +5.91 | +2.15 |
| + e_F3AT | 0.619 | 0.06357 | -0.40 | 0.8173 | +0.62 | +0.30 | -2.28 |
| + e_F3AP | 0.686 | 0.06184 | +1.34 | 0.8295 | -1.11 | +3.58 | +0.75 |
| + e_F3max | 0.740 | 0.06150 | +1.68 | 0.8325 | +0.03 | +4.00 | +0.21 |
| + e_F4AT | 0.639 | 0.06329 | -0.12 | 0.8181 | +0.27 | +0.09 | -0.77 |
| + e_F4AP | 0.658 | 0.06332 | -0.15 | 0.8167 | -2.93 | +1.72 | +0.06 |
| + e_F4max | 0.747 | 0.06269 | +0.49 | 0.8223 | -1.27 | +2.33 | -0.25 |
| + e_F5AT | 0.579 | 0.06338 | -0.21 | 0.8181 | -0.31 | -0.01 | -0.37 |
| + e_F5AP | 0.655 | 0.06238 | +0.79 | 0.8266 | +1.77 | +0.81 | -0.17 |
| + e_F5max | 0.662 | 0.06257 | +0.61 | 0.8263 | +1.58 | +0.57 | -0.29 |
| + e_F6AT | 0.737 | 0.06276 | +0.42 | 0.8245 | +2.90 | +2.22 | -4.35 |
| + e_F6AP | 0.714 | 0.06184 | +1.33 | 0.8299 | -5.78 | +5.02 | +3.32 |
| + e_F6max | 0.786 | 0.06056 | +2.61 | 0.8409 | -2.65 | +5.95 | +3.28 |
| + best1 nested [['F6AP'], ['F3max'], ['F6AT']] | - | 0.06459 | -1.41 | 0.8187 | -5.78 | +4.00 | -4.35 |
| + best2 nested [['F6AP', 'F1AP'], ['F3max', 'F5AP'], ['F6AT', 'F5AP']] | - | 0.06426 | -1.09 | 0.8257 | -5.52 | +4.57 | -4.29 |
| L (lab final, reference AUC in P) | 0.906 | | | | | | |

## 3. Lab objects, scale R_true, population B (mine = label 2): n mine 391, non-mine 43716
dll = held-out-session log-loss gain vs [L_sensor] in milli-nats/object (positive = better); AUC_e = AUC of e alone in P; AUC_ho = held-out AUC of the logistic score.
| model | AUC_e | ll | dll | AUC_ho | dll morning | dll noon | dll afternoon |
|---|---|---|---|---|---|---|---|
| [L_sensor] | 0.962 | 0.02160 | 0 | 0.9593 | 0 | 0 | 0 |
| + e_F1AT | 0.836 | 0.01903 | +2.57 | 0.9771 | +5.45 | +2.94 | -0.67 |
| + e_F1AP | 0.690 | 0.02101 | +0.59 | 0.9666 | -0.06 | +0.99 | +0.69 |
| + e_F1max | 0.809 | 0.01973 | +1.87 | 0.9756 | +2.90 | +1.93 | +0.80 |
| + e_F2AT | 0.754 | 0.02134 | +0.26 | 0.9645 | +1.49 | +0.71 | -1.52 |
| + e_F2AP | 0.750 | 0.02103 | +0.56 | 0.9685 | -1.65 | +2.54 | +0.07 |
| + e_F2max | 0.859 | 0.02025 | +1.34 | 0.9725 | -0.01 | +3.44 | -0.12 |
| + e_F3AT | 0.733 | 0.02136 | +0.24 | 0.9626 | +0.95 | +0.51 | -0.79 |
| + e_F3AP | 0.741 | 0.02067 | +0.92 | 0.9694 | -0.11 | +2.64 | -0.36 |
| + e_F3max | 0.849 | 0.02016 | +1.44 | 0.9704 | +0.37 | +3.51 | -0.27 |
| + e_F4AT | 0.758 | 0.02135 | +0.25 | 0.9603 | +0.86 | -0.00 | -0.01 |
| + e_F4AP | 0.700 | 0.02167 | -0.08 | 0.9610 | -2.21 | +1.50 | -0.11 |
| + e_F4max | 0.858 | 0.02070 | +0.89 | 0.9624 | -0.65 | +2.44 | +0.33 |
| + e_F5AT | 0.653 | 0.02152 | +0.08 | 0.9600 | +0.46 | +0.12 | -0.33 |
| + e_F5AP | 0.725 | 0.02111 | +0.49 | 0.9630 | +1.33 | +0.42 | -0.24 |
| + e_F5max | 0.730 | 0.02119 | +0.40 | 0.9624 | +1.16 | +0.40 | -0.31 |
| + e_F6AT | 0.880 | 0.01999 | +1.61 | 0.9766 | +5.41 | +2.49 | -3.19 |
| + e_F6AP | 0.751 | 0.02099 | +0.60 | 0.9682 | -2.23 | +2.60 | +0.68 |
| + e_F6max | 0.879 | 0.01975 | +1.85 | 0.9785 | +0.26 | +3.89 | +0.67 |
| + best1 nested [['F6max'], ['F1AT'], ['F6AT']] | - | 0.02131 | +0.29 | 0.9760 | +0.26 | +2.94 | -3.19 |
| + best2 nested [['F6max', 'F5max'], ['F1AT', 'F5max'], ['F6AT', 'F5max']] | - | 0.02020 | +1.40 | 0.9796 | +3.13 | +3.48 | -3.00 |
| L (lab final, reference AUC in P) | 0.982 | | | | | | |

## 4. Threshold scan (answers = score >= t, t = -1..4 step 0.25). L' = L + sum w_k (e_k - m_k), w_k = beta_k/beta_Ls from the logistic fit on the other two sessions (population A), applied to all objects of frames with a scale.
| score | t=0 AP/AT/F | min total (AP/AT/F) | F at min by label 1 / 0 / -1 | misses at ~90 F | misses at ~138 F | morning t=0 ; at min | noon t=0 ; at min | afternoon t=0 ; at min |
|---|---|---|---|---|---|---|---|---|
| lab L | 91/62/138 | 282 at t=0.5 (113/77/92) | 48 / 37 / 5 | 190 at 92 (t=0.5) | 153 at 138 (t=0.0) | 21/44/67 ; 23/56/45 | 48/3/18 ; 62/3/9 | 22/15/53 ; 28/18/38 |
| L' R_est best1 | 62/49/287 | 303 at t=1.5 (111/89/103) | 38 / 51 / 13 | 219 at 89 (t=1.75) | 168 at 142 (t=1.0) | 17/37/128 ; 22/71/49 | 31/3/28 ; 62/3/6 | 14/9/131 ; 27/15/48 |
| L' R_est best2 | 63/38/372 | 305 at t=2.75 (142/107/56) | 27 / 19 / 9 | 228 at 82 (t=2.25) | 193 at 127 (t=1.5) | 16/28/155 ; 24/86/30 | 35/3/31 ; 83/3/0 | 12/7/186 ; 35/18/26 |
| L' R_true best1 | 63/46/311 | 294 at t=2.25 (135/101/58) | 26 / 25 / 6 | 218 at 84 (t=1.75) | 168 at 149 (t=1.0) | 15/35/130 ; 23/81/31 | 35/3/26 ; 77/3/3 | 13/8/155 ; 35/17/24 |
| L' R_true best2 | 61/43/369 | 298 at t=2.5 (132/108/58) | 23 / 28 / 6 | 218 at 88 (t=2.0) | 192 at 126 (t=1.5) | 14/34/137 ; 23/89/27 | 35/3/27 ; 77/4/2 | 12/6/205 ; 32/15/29 |
Fixed field choices (not nested: chosen by looking at the tables above, so optimistic; weights still fitted on the other two sessions):
| L' R_est fixed F1AT | 76/49/175 | 255 at t=1.25 (113/74/68) | 33 / 29 / 5 | 177 at 80 (t=1.0) | 143 at 129 (t=0.5) | 21/35/61 ; 23/55/33 | 40/3/24 ; 66/3/7 | 15/11/90 ; 24/16/28 |
| L' R_est fixed F2max | 55/47/317 | 292 at t=2.25 (124/95/73) | 42 / 23 / 7 | 209 at 88 (t=2.0) | 166 at 146 (t=1.25) | 10/35/145 ; 21/71/37 | 31/3/28 ; 76/3/3 | 14/9/144 ; 27/21/33 |
| L' R_est fixed F2max+F1AT | 52/44/355 | 293 at t=2.25 (121/89/83) | 42 / 30 / 10 | 210 at 83 (t=2.25) | 171 at 132 (t=1.5) | 10/34/144 ; 21/70/38 | 30/3/32 ; 75/3/3 | 12/7/179 ; 25/16/42 |
| L' R_est fixed F6max | 55/42/295 | 284 at t=1.5 (103/72/109) | 52 / 45 / 11 | 194 at 90 (t=1.75) | 161 at 138 (t=1.25) | 12/29/143 ; 21/55/56 | 30/3/30 ; 63/3/6 | 13/10/122 ; 19/14/47 |
| L' R_est fixed F6AT+F2max | 52/46/390 | 308 at t=2.75 (130/104/74) | 35 / 26 / 12 | 225 at 88 (t=2.5) | 174 at 150 (t=1.5) | 10/36/147 ; 24/83/30 | 30/3/31 ; 79/3/2 | 12/7/212 ; 27/18/42 |
| L' R_true fixed F1AT | 76/49/175 | 253 at t=1.0 (105/70/78) | 37 / 35 / 5 | 159 at 100 (t=0.75) | 133 at 148 (t=0.25) | 21/35/63 ; 22/53/35 | 41/3/23 ; 61/3/7 | 14/11/89 ; 22/14/36 |
| L' R_true fixed F2max | 54/44/330 | 294 at t=2.5 (128/100/66) | 40 / 19 / 6 | 209 at 92 (t=2.0) | 174 at 132 (t=1.5) | 10/31/149 ; 21/75/31 | 31/3/26 ; 78/3/2 | 13/10/155 ; 29/22/33 |
| L' R_true fixed F2max+F1AT | 52/41/358 | 290 at t=2.5 (126/95/69) | 40 / 22 / 6 | 203 at 96 (t=2.0) | 168 at 142 (t=1.5) | 10/31/149 ; 21/75/31 | 30/3/29 ; 78/3/3 | 12/7/180 ; 27/17/35 |
| L' R_true fixed F6max | 55/40/321 | 279 at t=2.0 (116/78/85) | 46 / 32 / 6 | 194 at 85 (t=2.0) | 151 at 147 (t=1.25) | 13/27/152 ; 23/60/42 | 28/3/30 ; 70/3/5 | 14/10/139 ; 23/15/38 |
| L' R_true fixed F6AT+F2max | 53/44/408 | 306 at t=2.75 (131/104/71) | 36 / 26 / 8 | 226 at 89 (t=2.5) | 193 at 138 (t=1.75) | 11/35/166 ; 24/83/29 | 31/3/27 ; 80/3/1 | 11/6/215 ; 27/18/41 |

Weights:
- R_est best1: morning: F6AP w=0.418 m=1.37; noon: F2max w=0.266 m=1.77; afternoon: F6AT w=0.480 m=0.64
- R_est best2: morning: F6AP w=0.434 m=1.37, F5max w=0.172 m=0.89; noon: F2max w=0.473 m=1.77, F4AP w=-0.264 m=1.61; afternoon: F6AT w=0.501 m=0.64, F5AP w=0.263 m=0.79
- R_true best1: morning: F6AP w=0.461 m=1.41; noon: F3max w=0.199 m=1.86; afternoon: F6AT w=0.477 m=0.66
- R_true best2: morning: F6AP w=0.601 m=1.41, F1AP w=-0.203 m=1.20; noon: F3max w=0.212 m=1.86, F5AP w=0.196 m=1.10; afternoon: F6AT w=0.490 m=0.66, F5AP w=0.250 m=0.83
- R_est fixed F1AT: morning: F1AT w=0.338; noon: F1AT w=0.228; afternoon: F1AT w=0.396
- R_est fixed F2max: morning: F2max w=0.476; noon: F2max w=0.266; afternoon: F2max w=0.442
- R_est fixed F2max+F1AT: morning: F2max w=0.465, F1AT w=0.041; noon: F2max w=0.233, F1AT w=0.120; afternoon: F2max w=0.387, F1AT w=0.226
- R_est fixed F6max: morning: F6max w=0.501; noon: F6max w=0.234; afternoon: F6max w=0.376
- R_est fixed F6AT+F2max: morning: F6AT w=-0.094, F2max w=0.504; noon: F6AT w=0.106, F2max w=0.234; afternoon: F6AT w=0.295, F2max w=0.373
- R_true fixed F1AT: morning: F1AT w=0.349; noon: F1AT w=0.218; afternoon: F1AT w=0.410
- R_true fixed F2max: morning: F2max w=0.543; noon: F2max w=0.277; afternoon: F2max w=0.447
- R_true fixed F2max+F1AT: morning: F2max w=0.544, F1AT w=-0.003; noon: F2max w=0.248, F1AT w=0.083; afternoon: F2max w=0.380, F1AT w=0.215
- R_true fixed F6max: morning: F6max w=0.559; noon: F6max w=0.276; afternoon: F6max w=0.410
- R_true fixed F6AT+F2max: morning: F6AT w=-0.170, F2max w=0.609; noon: F6AT w=0.063, F2max w=0.251; afternoon: F6AT w=0.264, F2max w=0.369

### 4b. Morning at_metal boxes missed by the lab: the lab object in the box (+-2 px) with the highest L, its e_F1AT (R_est) and L' (fixed F1AT)
| fid | box | F1 rank of box (R_est) | best lab object L | L_sensor | label | e_F1AT | L' F1AT | dist object - F1 max in box (px) |
|---|---|---|---|---|---|---|---|---|
| f0014 | [320, 394, 341, 421] | 1000000 | -5.27 | -6.15 | 2 | 0.00 | -5.52 | nan |
| f0021 | [0, 369, 14, 400] | 562 | -1.38 | -2.71 | 2 | 0.64 | -1.41 | 0.0 |
| f0030 | [299, 155, 324, 181] | 1 | -1.24 | -1.09 | 2 | 6.56 | 0.73 | 2.0 |
| f0031 | [118, 165, 143, 191] | 2 | -2.34 | -1.95 | 2 | 6.19 | -0.50 | 1.0 |
| f0034 | [417, 456, 433, 473] | 4 | -3.28 | -3.74 | 2 | 5.63 | -1.63 | 2.2 |
| f0035 | [373, 430, 390, 447] | 2 | -4.54 | -4.84 | 2 | 6.44 | -2.62 | 4.1 |
| f0036 | [346, 390, 362, 407] | 1 | -3.48 | -3.50 | 2 | 7.46 | -1.20 | 2.2 |
| f0037 | [156, 369, 175, 390] | 1 | -2.59 | -2.82 | 2 | 7.31 | -0.37 | 3.2 |
| f0038 | [304, 170, 319, 185] | 1 | -1.63 | -3.47 | 2 | 7.46 | 0.64 | 1.0 |
| f0040 | [123, 128, 140, 146] | 2 | -4.77 | -4.88 | 2 | 6.77 | -2.73 | 1.4 |
| f0041 | [161, 72, 175, 88] | 1 | -3.73 | -3.85 | 2 | 7.46 | -1.46 | 2.2 |
| f0042 | [91, 56, 108, 74] | 1 | -5.15 | -5.12 | 2 | 7.34 | -2.92 | 2.8 |
| f0042 | [0, 34, 5, 53] | 47 | -2.21 | -3.83 | 2 | 3.49 | -1.28 | 1.4 |
| f0043 | [435, 346, 451, 366] | 170 | -2.14 | -1.26 | 2 | 1.44 | -1.90 | 4.0 |
| f0044 | [500, 350, 511, 368] | 72 | -1.47 | -2.97 | 2 | 3.20 | -0.64 | 0.0 |
| f0045 | [245, 301, 263, 318] | 3 | -1.34 | -2.25 | 2 | 6.36 | 0.56 | 0.0 |
| f0046 | [230, 427, 246, 442] | 4 | -2.55 | -3.52 | 2 | 6.09 | -0.74 | 1.4 |
| f0047 | [182, 411, 198, 428] | 2 | -2.69 | -3.63 | 2 | 6.78 | -0.65 | 0.0 |
| f0048 | [208, 374, 225, 387] | 5 | -2.42 | -3.46 | 2 | 5.86 | -0.69 | 0.0 |
| f0049 | [165, 374, 177, 385] | 1 | -0.98 | -1.94 | 2 | 7.47 | 1.30 | 0.0 |
| f0057 | [224, 154, 247, 175] | 2 | -0.21 | 1.19 | 2 | 6.30 | 1.67 | 1.4 |
| f0059 | [327, 161, 351, 188] | 1 | -0.04 | 0.28 | 2 | 7.00 | 2.08 | 1.4 |
| f0061 | [331, 436, 348, 454] | 1 | -4.15 | -4.15 | 2 | 7.22 | -1.96 | 3.6 |
| f0062 | [223, 390, 242, 406] | 2 | -3.32 | -3.38 | 2 | 6.62 | -1.33 | 4.5 |
| f0063 | [45, 357, 61, 373] | 1 | -2.45 | -3.33 | 2 | 7.46 | -0.19 | 1.4 |
| f0064 | [491, 237, 511, 260] | 3 | -4.37 | -5.76 | 2 | 6.24 | -2.51 | 1.4 |
| f0066 | [268, 323, 282, 336] | 3 | -3.14 | -4.17 | 2 | 6.38 | -1.24 | 1.0 |
| f0067 | [216, 305, 231, 321] | 3 | -3.55 | -3.55 | 2 | 6.37 | -1.64 | 0.0 |
| f0068 | [251, 234, 265, 249] | 2 | -2.60 | -3.71 | 2 | 6.79 | -0.55 | 0.0 |
| f0069 | [420, 409, 433, 423] | 2 | -2.56 | -3.59 | 2 | 6.80 | -0.51 | 1.0 |
| f0070 | [192, 339, 209, 356] | 3 | -0.97 | -2.23 | 2 | 6.37 | 0.93 | 0.0 |
Boxes without any lab object inside: 0; with one: 31, of which L'(F1AT) >= 0: 7

## 5. Contact sheet /tmp/p2/scale/sheet.png: field F1 (dome), frames ['f0014', 'f0031', 'f0036', 'f0040', 'f0043', 'f0046', 'f0049', 'f0061']

## Checks output
```
405,396 F1 0.01902 vs 0.01902 | F2 0.3864 vs 0.3857 | F3 0.5295 vs 0.5295 | F4 0.0209 vs 0.0209 | F5 1.843 vs 1.843
259,191 F1 0.03952 vs 0.03952 | F2 0.5367 vs 0.5375 | F3 0.6869 vs 0.6869 | F4 0.0596 vs 0.0596 | F5 5.308 vs 5.308
172,62 F1 0.16687 vs 0.16687 | F2 0.6844 vs 0.6842 | F3 0.7595 vs 0.7595 | F4 0.0715 vs 0.0715 | F5 3.126 vs 3.126
72,49 F1 0.02002 vs 0.02002 | F2 0.3966 vs 0.3971 | F3 0.4371 vs 0.4371 | F4 0.0529 vs 0.0529 | F5 1.286 vs 1.286
115,495 F1 0.08792 vs 0.08792 | F2 0.1664 vs 0.1664 | F3 0.2803 vs 0.2803 | F4 0.0650 vs 0.0650 | F5 5.150 vs 5.150
319,551 F1 0.06042 vs 0.06042 | F2 0.2765 vs 0.2778 | F3 0.3106 vs 0.3106 | F4 0.0485 vs 0.0485 | F5 9.127 vs 9.127
256,379 F1 0.09420 vs 0.09420 | F2 0.3697 vs 0.3705 | F3 0.3895 vs 0.3895 | F4 0.0739 vs 0.0739 | F5 1.270 vs 1.270
457,448 F1 0.02351 vs 0.02351 | F2 0.7947 vs 0.7941 | F3 0.8445 vs 0.8445 | F4 0.0917 vs 0.0917 | F5 21.107 vs 21.107
(a) morning missed at_metal: 31, in top-5 F1 (R_est): 26 = 0.84
(b) lab L at t=0.5: AP/AT/F = 113/77/92 total 282
   held-out 0: w = 0.337
   held-out 1: w = 0.228
   held-out 2: w = 0.396
(c) L'(F1AT, R_est), Newton-IRLS weights: minimum total 255 at t=1.25 (AP/AT/F (np.int64(113), np.int64(74), np.int64(68)))
```
