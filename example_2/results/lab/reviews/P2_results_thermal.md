# P2 thermal: what the final operator does with a mine the thermal image shows and the visible image does not

Scripts (read-only use of the lab): `reviews/P2_thermal_common.py` (loading, operator by path, `match` copied from `reviews/P2_panel.py`),
`reviews/P2_thermal_run.py` (resumable workers: `check`, `A`, `B`; one npz per frame/variant in `/tmp/p2/thermal/{check,A,B}`),
`reviews/P2_thermal_analyse.py` (all tables -> `tables.md`, per-box `A_boxes.csv`), `reviews/P2_thermal_example.py` (-> `example.png`).
Operator: `operators/final/operator.py`, loaded by path, single-threaded. On this (shared, load ~30) machine it took 13-25 s per frame.

## Six-line summary
1. Check: the unmodified operator run here gives answers identical to `organiser_runs/round_2/outputs` on 10/10 frames (all rows, max |diff| 0); the organiser totals (AP missed 91, AT missed 62, false 138) are reproduced from the outputs.
2. Test A (visible covered, thermal untouched, 217 frames): recall AP 24/399 = 0.06 (unmodified 0.77), AT 467/1364 = 0.34 (unmodified 0.95); AT by session: morning 0.63, noon 0.10, afternoon 0.18; false answers 122 (0.56/frame) vs 138 (0.64/frame); total answers 613 vs 1748; 75/217 frames get no answer.
3. Test A by thermal contrast z of the real mine: recall 0.01 (z<1, n=586), 0.14 (1-2, n=259), 0.41 (2-4, n=564), 0.62 (4-8, n=339), 0.40 (>=8, n=15); at noon only 0.32 at z 4-8 (AT 0.41, AP 0/21). Of the 491 found, 299 scored >=3, 133 in [1,3), 59 in [0,1).
4. Test B (grey thermal, discs, visible untouched, 60 frames, 6 implants each): at R = R_AT answered 0/360 at c=+2 and 0/360 at c=-2, 2/360 at +4, 1/360 at -4, 65/360 = 0.18 at +8, 71/360 = 0.20 at -8 (afternoon 0.32-0.36, morning 0.07-0.12, noon 0.10-0.17); at R = 0.4 R_AT, 4 of 2160 implants answered (all at c=-8). The other answers change by at most +7 over 60 frames.
5. Scale: real January mines in the same grey images have c (disc mean - ring median, over s) median AT 6.9 morning / 0.4 noon / 3.6 afternoon, AP 1.5 / 2.0 / 1.0; nominal c=+4 discs measure 3.6 (R_AT) and 2.6 (0.4 R_AT) with the same estimator; so in the morning, where the median real AT mine (6.9) lies between the realised +4 and +8 discs, a thermal-only disc is answered 1 % (c=+4) to 12 % (c=+8) of the time, while real morning AT mines in Test A are answered 63 %.
6. In the pattern (box centre + d0 perpendicular to the nearest neighbour): answered 2/189 at c=+4 and 42/189 = 0.22 at c=+8 (random positions 2/360 and 65/360 = 0.18); median best score -4.4 / -2.0 in the pattern vs -7.1 / -4.2 off it. Second independent count of the Test A headline (separate code, Euclidean 2 px, class groups matched separately): AP 24/399, AT 467/1364, false 122, the same as the first count.

## Definitions (exact; where they differ from or make the brief more precise)
- **Error rule**: `match` from `reviews/P2_panel.py` (box enlarged by 2 px per axis, greedy by score, one-to-one). Answers = rows with score >= threshold (threshold 0.0 throughout).
- **Test A cover**: `cover()` of `work/r2/tests/testsets.py` called on all boxes with the harness's minefree seed (`default_rng(200000 + n)`), so the visible image equals the harness set `minefree`; the source rectangle is chosen as the harness does (border mismatch summed over rgb and lwir), then the ORIGINAL lwir is given to the operator (the cover would have changed a median of 21,800 lwir pixels per frame). The covered rectangle is the box enlarged to half-size max(2.2 h, h+10), so the shadow and surroundings are covered too. No cover failed; no frame needed the small rectangle.
- **Box size** S = sqrt(h w), h = y1-y0+1. Session by frame number as in the brief. Class group from the first two letters of the class.
- **z**: tau = `thermal_scalar` of `operators/final/model.py` on the original lwir. Numerator |mean of tau over the box - median of tau over the ring|; ring = the box rectangle scaled by 2.5 about its centre minus the box scaled by 1.5 (i.e. 0.25-0.75 box sizes beyond the box edge), excluding other boxes dilated by 2 px. Denominator 1.4826 MAD of h x w box means of tau on a 4-px grid, over window positions overlapping no box. This denominator includes the frame's large-scale gradient (vignetting), so z is conservative.
- **Test B frames**: every 4th frame of each session, with >= 1 AT box, first 20. Every 4th gives only 19 (morning) and 15 (afternoon) frames, so the rest was filled from every 4th frame starting at the session's 3rd frame: f0003 (morning), f0161, f0165, f0169, f0173, f0177 (afternoon). Noon: first 20 of 21.
- **Grey thermal**: `thermal('therm_arclen', lw, fid)` of the harness (grey = 255 x arc length along the session's palette curve), three equal uint8 channels. Visible image unchanged throughout Test B.
- **R_AT** = (median AT box size - 4)/2 per frame; small R = max(0.4 R_AT, 2). **s** = 1.4826 MAD of (grey - 31x31 median filter, reflect). Note: s is often a multiple of 1.48 (grey levels are integers): morning s from 1.48 to 8.9.
- **Implant**: indicator disc (distance <= R) blurred with Gaussian sigma 2 px, times A = c s, added to the grey float image, clipped to [0,255], rounded. Positions: uniform random (seed 500000 + n, up to 50,000 draws), Euclidean distance >= 3 R_AT to every box rectangle, >= 3 R_AT between implants and from the border, >= 2 R_AT from every baseline (grey, no implant) answer. All 60 frames got 6 positions (360). The same positions serve all 12 variants of a frame.
- **Answered**: an answer within R + 2 px (Euclidean) of the implant centre. **Best object**: highest score among all operator rows (any score) within R + 2 px; "no object" if none ([k] in the tables). **Other answers**: answers farther than R + 2 from every implant, minus the baseline answer count of the frame (summed over frames); also the change in boxes found.
- **Real c (scale)**: disc of radius max((S-4)/2, 1) at the box centre, mean of grey, minus median of grey over the same ring as for z, divided by the frame's s. Implants measured the same way (S = 2R+4): nominal +4 gives median 3.57 (R_AT) and 2.57 (0.4 R_AT).
- **Pattern implants**: d0 = median nearest-neighbour distance between centres of all boxes (AP and AT) of the frame; candidates box centre +- d0 x unit perpendicular to the direction to its nearest neighbour, kept if >= 0.7 d0 from every box rectangle, >= 2 R_AT inside the frame and >= 3 R_AT from other pattern implants; shuffled (seed 600000 + n), up to 4. No baseline-answer exclusion was applied, but none of the 189 positions had a baseline answer within R + 2. f0128 (1 box) and f0169 have no valid position: 189 implants in 58 frames.

## What failed / caveats
- Nothing crashed; all 217 + 900 runs present. A first analysis attempt on partial data crashed (empty session; fixed).
- `work/r2/tests/README.md` quotes dev errors 149/128/45 for an earlier operator; the delivered operator's organiser run is 91/62/138, which is what is used here as "unmodified".
- In Test A some hits may come from residual visible structure of the cover paste rather than from the thermal image; not separated.
- Test B uses the grey rendering (baseline on 60 frames: 424/467 boxes found, 25 false), not the palette image the operator was built on.

## Tables
## Check: unmodified operator vs organiser outputs (10 frames)

| frame | answers here | answers organiser | identical | max |diff| (all rows) | s |
|---|---|---|---|---|---|
| f0001 | 4 | 4 | True | 0.0 | 23.1 |
| f0023 | 11 | 11 | True | 0.0 | 16.8 |
| f0045 | 11 | 11 | True | 0.0 | 17.4 |
| f0067 | 11 | 11 | True | 0.0 | 16.1 |
| f0089 | 5 | 5 | True | 0.0 | 16.8 |
| f0111 | 7 | 7 | True | 0.0 | 17.5 |
| f0133 | 7 | 7 | True | 0.0 | 22.0 |
| f0155 | 8 | 8 | True | 0.0 | 12.9 |
| f0177 | 5 | 5 | True | 0.0 | 13.4 |
| f0199 | 13 | 13 | True | 0.0 | 13.7 |

## Test A: every box covered in the visible image only (217 frames, 1763 boxes)


### AP: recall Test A | unmodified (organiser run)

| session | <12 | 12-20 | 20-30 | >=30 | all |
|---|---|---|---|---|---|
| morning | 0.00 (0/2) \| 0.00 (0/2) | 0.19 (7/37) \| 0.49 (18/37) | 0.62 (5/8) \| 1.00 (8/8) | - | 0.26 (12/47) \| 0.55 (26/47) |
| noon | 0.00 (0/120) \| 0.66 (79/120) | 0.00 (0/77) \| 0.94 (72/77) | 0.00 (0/22) \| 0.91 (20/22) | 0.75 (3/4) \| 1.00 (4/4) | 0.01 (3/223) \| 0.78 (175/223) |
| afternoon | 0.00 (0/61) \| 0.74 (45/61) | 0.04 (2/50) \| 0.88 (44/50) | 0.35 (6/17) \| 1.00 (17/17) | 1.00 (1/1) \| 1.00 (1/1) | 0.07 (9/129) \| 0.83 (107/129) |
| all | 0.00 (0/183) \| 0.68 (124/183) | 0.05 (9/164) \| 0.82 (134/164) | 0.23 (11/47) \| 0.96 (45/47) | 0.80 (4/5) \| 1.00 (5/5) | 0.06 (24/399) \| 0.77 (308/399) |

### AT: recall Test A | unmodified (organiser run)

| session | <12 | 12-20 | 20-30 | >=30 | all |
|---|---|---|---|---|---|
| morning | 0.27 (3/11) \| 0.91 (10/11) | 0.46 (112/241) \| 0.87 (209/241) | 0.71 (169/237) \| 0.95 (226/237) | 0.88 (79/90) \| 1.00 (90/90) | 0.63 (363/579) \| 0.92 (535/579) |
| noon | 0.00 (0/3) \| 0.67 (2/3) | 0.03 (5/187) \| 0.99 (185/187) | 0.03 (5/162) \| 1.00 (162/162) | 0.31 (40/131) \| 1.00 (131/131) | 0.10 (50/483) \| 0.99 (480/483) |
| afternoon | 0.00 (0/53) \| 0.79 (42/53) | 0.02 (2/114) \| 0.98 (112/114) | 0.25 (19/77) \| 0.99 (76/77) | 0.57 (33/58) \| 0.98 (57/58) | 0.18 (54/302) \| 0.95 (287/302) |
| all | 0.04 (3/67) \| 0.81 (54/67) | 0.22 (119/542) \| 0.93 (506/542) | 0.41 (193/476) \| 0.97 (464/476) | 0.54 (152/279) \| 1.00 (278/279) | 0.34 (467/1364) \| 0.95 (1302/1364) |

### Answers on no box (false answers)

| session | frames | FA Test A | FA/frame A | FA unmodified | FA/frame unmod | answers A | answers unmod | frames with 0 answers A |
|---|---|---|---|---|---|---|---|---|
| morning | 75 | 67 | 0.89 | 67 | 0.89 | 442 | 628 | 3 |
| noon | 83 | 27 | 0.33 | 18 | 0.22 | 80 | 673 | 47 |
| afternoon | 59 | 28 | 0.47 | 53 | 0.90 | 91 | 447 | 25 |
| all | 217 | 122 | 0.56 | 138 | 0.64 | 613 | 1748 | 75 |

FA per frame, Test A: distribution [134, 53, 22, 7, 1] (index = FA count)

### Scores of the boxes found in Test A

| group | session | [0,1) | [1,3) | >=3 |
|---|---|---|---|---|
| AP | morning | 2 | 4 | 6 |
| AP | noon | 0 | 0 | 3 |
| AP | afternoon | 0 | 6 | 3 |
| AP | all | 2 | 10 | 12 |
| AT | morning | 44 | 86 | 233 |
| AT | noon | 7 | 15 | 28 |
| AT | afternoon | 6 | 22 | 26 |
| AT | all | 57 | 123 | 287 |
| all | morning | 46 | 90 | 239 |
| all | noon | 7 | 15 | 31 |
| all | afternoon | 6 | 28 | 29 |
| all | all | 59 | 133 | 299 |

### Test A recall by thermal contrast z of the box (tau = thermal_scalar, original lwir)

| group | session | <1 | 1-2 | 2-4 | 4-8 | >=8 | all |
|---|---|---|---|---|---|---|---|
| AP | morning | 0.03 (1/31) | 0.43 (3/7) | 0.83 (5/6) | 1.00 (3/3) | - | 0.26 (12/47) |
| AP | noon | 0.00 (0/91) | 0.00 (0/54) | 0.05 (3/57) | 0.00 (0/21) | - | 0.01 (3/223) |
| AP | afternoon | 0.00 (0/82) | 0.00 (0/12) | 0.11 (2/19) | 0.44 (7/16) | - | 0.07 (9/129) |
| AP | all | 0.00 (1/204) | 0.04 (3/73) | 0.12 (10/82) | 0.25 (10/40) | - | 0.06 (24/399) |
| AT | morning | 0.02 (2/86) | 0.48 (28/58) | 0.70 (200/284) | 0.88 (129/147) | 1.00 (4/4) | 0.63 (363/579) |
| AT | noon | 0.01 (3/225) | 0.05 (4/76) | 0.10 (9/91) | 0.41 (33/81) | 0.10 (1/10) | 0.10 (50/483) |
| AT | afternoon | 0.00 (0/71) | 0.02 (1/52) | 0.13 (14/107) | 0.54 (38/71) | 1.00 (1/1) | 0.18 (54/302) |
| AT | all | 0.01 (5/382) | 0.18 (33/186) | 0.46 (223/482) | 0.67 (200/299) | 0.40 (6/15) | 0.34 (467/1364) |
| all | morning | 0.03 (3/117) | 0.48 (31/65) | 0.71 (205/290) | 0.88 (132/150) | 1.00 (4/4) | 0.60 (375/626) |
| all | noon | 0.01 (3/316) | 0.03 (4/130) | 0.08 (12/148) | 0.32 (33/102) | 0.10 (1/10) | 0.08 (53/706) |
| all | afternoon | 0.00 (0/153) | 0.02 (1/64) | 0.13 (16/126) | 0.52 (45/87) | 1.00 (1/1) | 0.15 (63/431) |
| all | all | 0.01 (6/586) | 0.14 (36/259) | 0.41 (233/564) | 0.62 (210/339) | 0.40 (6/15) | 0.28 (491/1763) |

Same bins, unmodified operator (for reference):

| group | <1 | 1-2 | 2-4 | 4-8 | >=8 |
|---|---|---|---|---|---|
| AP | 0.74 (150/204) | 0.74 (54/73) | 0.87 (71/82) | 0.82 (33/40) | - |
| AT | 0.88 (338/382) | 0.96 (179/186) | 0.98 (472/482) | 1.00 (298/299) | 1.00 (15/15) |
| all | 0.83 (488/586) | 0.90 (233/259) | 0.96 (543/564) | 0.98 (331/339) | 1.00 (15/15) |

z quantiles (all boxes) 10/25/50/75/90 %: [0.2, 0.61, 2.11, 3.54, 5.16]

Second count (separate code, Euclidean 2 px, per class group matched separately): AP 24/399, AT 467/1364, FA 122
First count: AP 24/399, AT 467/1364, FA 122

## Test B: synthetic thermal discs on the grey (arc-length) thermal image, visible image unchanged

60 frames with baseline (0 missing). Frames per session: morning 20, noon 20, afternoon 20
Baseline (grey thermal, no implants): answers 449, boxes found 424/467, FA 25

R_AT (px) quantiles 0/25/50/75/100 per session; s (grey levels) quantiles:
- morning: R_AT [4.9, 8.1, 10.6, 14.4, 23.0]; s [1.48, 4.08, 5.93, 7.41, 8.9]
- noon: R_AT [6.0, 7.9, 11.3, 16.7, 22.5]; s [5.93, 8.9, 11.86, 17.42, 35.58]
- afternoon: R_AT [1.9, 7.6, 11.7, 18.2, 25.5]; s [1.48, 7.41, 7.41, 8.9, 13.34]

### R = R_AT: share of implants answered (n) / median best score at implant (nan = no object; median over implants with an object; [k without object])

| session | c=-8 | c=-4 | c=-2 | c=+2 | c=+4 | c=+8 |
|---|---|---|---|---|---|---|
| morning | 0.07 (8/120) / -6.33 [11] | 0.00 (0/120) / -7.86 [23] | 0.00 (0/120) / -7.64 [35] | 0.00 (0/120) / -7.25 [32] | 0.01 (1/120) / -7.85 [16] | 0.12 (15/120) / -5.41 [5] |
| noon | 0.17 (20/120) / -4.24 [10] | 0.00 (0/120) / -7.55 [17] | 0.00 (0/120) / -7.85 [25] | 0.00 (0/120) / -7.81 [31] | 0.00 (0/120) / -7.28 [21] | 0.10 (12/120) / -4.66 [14] |
| afternoon | 0.36 (43/120) / -1.16 [20] | 0.01 (1/120) / -6.17 [23] | 0.00 (0/120) / -7.20 [30] | 0.00 (0/120) / -7.08 [36] | 0.01 (1/120) / -5.92 [25] | 0.32 (38/120) / -1.37 [14] |
| all | 0.20 (71/360) / -4.22 [41] | 0.00 (1/360) / -7.34 [63] | 0.00 (0/360) / -7.59 [90] | 0.00 (0/360) / -7.32 [99] | 0.01 (2/360) / -7.13 [62] | 0.18 (65/360) / -4.18 [33] |

Change in the other answers (answers not within R+2 of an implant) vs baseline, summed over frames; and change in boxes found:

| session | c=-8 | c=-4 | c=-2 | c=+2 | c=+4 | c=+8 |
|---|---|---|---|---|---|---|
| morning | +0 answers, +0 boxes (20 fr) | +1 answers, -1 boxes (20 fr) | +2 answers, +0 boxes (20 fr) | +2 answers, +2 boxes (20 fr) | +0 answers, +0 boxes (20 fr) | -1 answers, +0 boxes (20 fr) |
| noon | +0 answers, +1 boxes (20 fr) | +0 answers, +1 boxes (20 fr) | +0 answers, +0 boxes (20 fr) | -2 answers, +0 boxes (20 fr) | -2 answers, +0 boxes (20 fr) | +1 answers, +2 boxes (20 fr) |
| afternoon | +2 answers, +0 boxes (20 fr) | +0 answers, +0 boxes (20 fr) | +0 answers, +0 boxes (20 fr) | +0 answers, +0 boxes (20 fr) | +0 answers, +0 boxes (20 fr) | +7 answers, +3 boxes (20 fr) |
| all | +2 answers, +1 boxes (60 fr) | +1 answers, +0 boxes (60 fr) | +2 answers, +0 boxes (60 fr) | +0 answers, +2 boxes (60 fr) | -2 answers, +0 boxes (60 fr) | +7 answers, +5 boxes (60 fr) |

### R = max(0.4 R_AT, 2): share of implants answered (n) / median best score at implant (nan = no object; median over implants with an object; [k without object])

| session | c=-8 | c=-4 | c=-2 | c=+2 | c=+4 | c=+8 |
|---|---|---|---|---|---|---|
| morning | 0.00 (0/120) / -11.72 [48] | 0.00 (0/120) / -10.04 [75] | 0.00 (0/120) / -9.12 [91] | 0.00 (0/120) / -9.71 [82] | 0.00 (0/120) / -10.30 [74] | 0.00 (0/120) / -12.32 [40] |
| noon | 0.00 (0/120) / -9.70 [61] | 0.00 (0/120) / -10.11 [68] | 0.00 (0/120) / -9.34 [78] | 0.00 (0/120) / -9.23 [79] | 0.00 (0/120) / -9.23 [75] | 0.00 (0/120) / -9.17 [63] |
| afternoon | 0.03 (4/120) / -8.30 [46] | 0.00 (0/120) / -9.33 [59] | 0.00 (0/120) / -8.21 [82] | 0.00 (0/120) / -9.29 [82] | 0.00 (0/120) / -9.41 [62] | 0.00 (0/120) / -9.12 [43] |
| all | 0.01 (4/360) / -10.03 [155] | 0.00 (0/360) / -9.76 [202] | 0.00 (0/360) / -8.71 [251] | 0.00 (0/360) / -9.46 [243] | 0.00 (0/360) / -9.62 [211] | 0.00 (0/360) / -10.06 [146] |

Change in the other answers (answers not within R+2 of an implant) vs baseline, summed over frames; and change in boxes found:

| session | c=-8 | c=-4 | c=-2 | c=+2 | c=+4 | c=+8 |
|---|---|---|---|---|---|---|
| morning | +0 answers, -1 boxes (20 fr) | +2 answers, +0 boxes (20 fr) | +2 answers, +0 boxes (20 fr) | +0 answers, +0 boxes (20 fr) | +2 answers, +2 boxes (20 fr) | +0 answers, +0 boxes (20 fr) |
| noon | +0 answers, +1 boxes (20 fr) | +0 answers, +0 boxes (20 fr) | +1 answers, +0 boxes (20 fr) | -2 answers, +0 boxes (20 fr) | -2 answers, +0 boxes (20 fr) | -1 answers, +0 boxes (20 fr) |
| afternoon | +1 answers, +0 boxes (20 fr) | +0 answers, +0 boxes (20 fr) | +0 answers, +0 boxes (20 fr) | +0 answers, +0 boxes (20 fr) | +0 answers, +0 boxes (20 fr) | +1 answers, +0 boxes (20 fr) |
| all | +1 answers, +0 boxes (60 fr) | +2 answers, +0 boxes (60 fr) | +3 answers, +0 boxes (60 fr) | -2 answers, +0 boxes (60 fr) | +0 answers, +2 boxes (60 fr) | +0 answers, +0 boxes (60 fr) |

### Scale: c of the real boxed mines in the grey image ((disc mean - ring median)/s), quantiles 5/25/50/75/95 %

| session | group | n | q05 | q25 | q50 | q75 | q95 | share |c|>=2 | share |c|>=4 |
|---|---|---|---|---|---|---|---|---|---|
| morning | AP | 18 | -3.8 | -1.3 | 1.5 | 10.3 | 22.8 | 0.67 | 0.50 |
| morning | AT | 152 | 0.7 | 4.7 | 6.9 | 9.5 | 16.2 | 0.91 | 0.82 |
| noon | AP | 47 | -3.5 | -0.8 | 2.0 | 5.0 | 9.0 | 0.60 | 0.32 |
| noon | AT | 118 | -2.7 | -1.3 | 0.4 | 3.6 | 9.7 | 0.51 | 0.20 |
| afternoon | AP | 39 | -0.9 | -0.1 | 1.0 | 4.3 | 10.8 | 0.41 | 0.31 |
| afternoon | AT | 93 | -0.4 | 1.9 | 3.6 | 5.7 | 8.1 | 0.74 | 0.42 |
| all | AP | 104 | -2.9 | -0.4 | 1.5 | 5.2 | 11.4 | 0.54 | 0.35 |
| all | AT | 363 | -1.9 | 0.9 | 4.1 | 7.4 | 13.4 | 0.74 | 0.52 |

Realised c of the nominal c=+4 implants, same estimator (blur and clipping lower it): R1: median 3.57, q10 2.10, q90 5.45 (n=360); R04: median 2.57, q10 0.82, q90 4.96 (n=360)

### Pattern implants (R = R_AT, at box centre + d0 * perpendicular to the nearest neighbour)

| session | c | implants | frames | answered | share | answered among those with no baseline answer there | median best score [no object] |
|---|---|---|---|---|---|---|---|
| morning | +4 | 67 | 20 | 1 | 0.01 | 1/67 | -4.34 [10] |
| noon | +4 | 57 | 19 | 0 | 0.00 | 0/57 | -4.16 [15] |
| afternoon | +4 | 65 | 19 | 1 | 0.02 | 1/65 | -4.46 [18] |
| all | +4 | 189 | 58 | 2 | 0.01 | 2/189 | -4.37 [43] |
| morning | +8 | 67 | 20 | 13 | 0.19 | 13/67 | -2.83 [6] |
| noon | +8 | 57 | 19 | 8 | 0.14 | 8/57 | -2.52 [10] |
| afternoon | +8 | 65 | 19 | 21 | 0.32 | 21/65 | -1.13 [13] |
| all | +8 | 189 | 58 | 42 | 0.22 | 42/189 | -1.99 [29] |

For comparison, random (off-pattern) implants R = R_AT: c=+4: 2/360, c=+8: 65/360
