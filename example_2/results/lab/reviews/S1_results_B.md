# S1-B: visible image at the targets (217 frames, 1763 boxes, operator round 1: 1486 found, 45 false alarms)

Scripts: reviews/S1_B_compute.py (measurements -> /tmp/S1/B_raw.pkl), S1_B_report.py (tables, TSV, figure), S1_B_explore.py (level choice). Per-target rows: /tmp/S1/B_targets.tsv. Figure: /tmp/S1/B_shadow_examples.png. Angles: image coords, atan2(dy,dx): 0=right, 90=down, 180=left, 270=up.

Deviations / choices: (1) shadow pixels = (b_s > Otsu_b) AND (L_s < Otsu_L) on the sigma=2 smoothed maps; (2) rim percentile (ii) uses the target's majority phase (annulus shadow share >= 0.5 -> shadow distribution); percentiles compare a ring MEAN with the per-pixel law, so they are biased upward vs a single pixel; (3) shadow vector: sector mean of in-frame pixels, empty sectors contribute 0, Z = (2/16) sum d_k e^{i theta_k}; amplitude / (1.4826 MAD of L over the frame); (4) hot vector: first harmonic of (thermal_scalar - disc mean) over rho in (0,1.5r], no re-registration of LWIR (a few px of offset can bias it for small r); (5) frame consensus = direction of the sum of unit vectors of all usable boxed targets; the class test uses leave-one-out (>=3 others); (6) green vegetation needs more than ExG (see B3); target neighbourhoods (box dilated by half its size) are excluded from the vegetation pixels; (7) B3 per-class rows with n<3 omitted (in the TSV); the 'all' rows include them.

## B1 illumination phases

Otsu separability eta (median [q25, q75]); reference: a single Gaussian gives eta = 2/pi = 0.637, a uniform 0.75.

| session | frames | eta_b | eta_L | min eta_b | max eta_b |
|---|---|---|---|---|---|
| morning | 75 | 0.719 [0.705, 0.734] | 0.708 [0.702, 0.713] | 0.654 | 0.777 |
| noon | 83 | 0.585 [0.546, 0.611] | 0.605 [0.596, 0.621] | 0.383 | 0.641 |
| afternoon | 59 | 0.534 [0.502, 0.560] | 0.634 [0.624, 0.651] | 0.312 | 0.589 |

Reading: eta = 2/pi = 0.637 is what Otsu gives on a single Gaussian, so >0.65 means a genuinely two-phase blue chromaticity; all 75 morning frames are above it (min 0.654), no noon/afternoon frame is (max 0.641), so the level 0.65 is a clean split.

Morning targets by class and phase of the annulus rho in [1,2]r: n | found | recall

| class | shadow n | found | recall | mixed n | found | recall | sunlit n | found | recall | all n | found | recall |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ap_plastic | 0 | - | - | 6 | 0 | 0.00 | 19 | 11 | 0.58 | 25 | 11 | 0.44 |
| ap_metal | 0 | - | - | 6 | 5 | 0.83 | 16 | 8 | 0.50 | 22 | 13 | 0.59 |
| at_plastic | 42 | 40 | 0.95 | 119 | 108 | 0.91 | 319 | 291 | 0.91 | 480 | 439 | 0.91 |
| at_metal | 9 | 7 | 0.78 | 19 | 6 | 0.32 | 71 | 36 | 0.51 | 99 | 49 | 0.49 |
| all | 51 | 47 | 0.92 | 150 | 119 | 0.79 | 425 | 346 | 0.81 | 626 | 512 | 0.82 |

Frame-wide shadow share (labelled morning frames): median 0.315 [q25 0.280, q75 0.346]. Targets: mean annulus shadow share 0.331, share of targets "in shadow" 0.081, "mixed" 0.240, "sunlit" 0.679.

Reading: mines are NOT preferentially sunlit: the mean annulus shadow share (0.33) equals the frame share (0.32); the 0.6/0.4 cut on a 2r annulus simply makes "in shadow" rare (8%). The few in-shadow targets are found at 0.92; no AP mine has >60% shadow around it. The morning misses are AP and at_metal (recall 0.44-0.59) in every phase.

Rim contrast of morning targets (ring rho in [0.8,1.2]r, mean |grad L| at sigma=1), median percentile.

| phase | found? | n | (i) vs whole frame | (ii) vs same phase | (iii) log(L+8) vs frame |
|---|---|---|---|---|---|
| shadow | found | 47 | 61.3 | 76.5 | 77.8 |
| shadow | missed | 4 | 49.9 | 66.9 | 72.4 |
| mixed | found | 119 | 63.2 | 69.4 | 73.8 |
| mixed | missed | 31 | 56.2 | 64.1 | 74.8 |
| sunlit | found | 346 | 64.6 | 57.3 | 69.0 |
| sunlit | missed | 79 | 65.1 | 58.2 | 73.6 |

Reading: in shadow, the rim is weak against the whole frame (i ~50-61st pct) but stronger within its own phase (ii) and in log(L+8) (iii); the missed in-shadow targets (n=4 only) are ~10 points lower on (i) and (ii). For sunlit targets found and missed have the same rim percentiles, so rim contrast does not explain the sunlit misses.

## B2 cast shadow

Usable targets (annulus >=70% inside): 1707 of 1763. Shadow amplitude / robust std(L), median by session: morning 0.18, noon 0.21, afternoon 0.18.

Frames with >=4 usable targets: resultant length of unit shadow directions (random = same n / same weights, uniform directions, 4000 draws per frame).

| session | frames | med Rbar | med Rbar random | share Rbar>0.7 | random | med Rbar_w | random | share Rbar_w>0.7 | random | consensus dir (circ. mean of frame dirs, R across frames) |
|---|---|---|---|---|---|---|---|---|---|---|
| morning | 68 | 0.60 | 0.30 | 0.19 | 0.03 | 0.69 | 0.35 | 0.47 | 0.06 | 43 deg (R=0.45) |
| noon | 71 | 0.30 | 0.28 | 0.03 | 0.02 | 0.30 | 0.33 | 0.04 | 0.04 | 172 deg (R=0.55) |
| afternoon | 51 | 0.31 | 0.32 | 0.06 | 0.05 | 0.41 | 0.36 | 0.10 | 0.09 | 139 deg (R=0.26) |

Reading: only the morning has a coherent cast-shadow direction (median Rbar 0.60 vs 0.30 random; amplitude-weighted 0.69, 47% of frames >0.7 vs 6% random). Noon/afternoon are indistinguishable from random. The morning consensus varies between frames (R=0.45 across frames: heading changes), mean ~43 deg = dark side down-right. The figure shows that part of the measured "dark side" is the blue tuft-shadow patch the mine sits next to, not only its own cast shadow.

Share of targets whose shadow direction is within 45 deg of the consensus of the OTHER usable targets of the frame (>=3 others); random = 0.25. "strong" = frames whose others have Rbar>=0.7. n in brackets.

| class | session | all frames | strong-consensus frames | med amplitude |
|---|---|---|---|---|
| ap_plastic | morning | 0.29 (24) | 0.33 (6) | 0.30 |
| ap_plastic | noon | 0.21 (160) | 0.00 (1) | 0.15 |
| ap_plastic | afternoon | 0.20 (80) | 0.14 (7) | 0.14 |
| ap_metal | morning | 0.39 (18) | 0.00 (3) | 0.22 |
| ap_metal | noon | 0.06 (53) | 1.00 (1) | 0.37 |
| ap_metal | afternoon | 0.36 (42) | 0.40 (5) | 0.17 |
| at_plastic | morning | 0.54 (454) | 0.28 (109) | 0.18 |
| at_plastic | noon | 0.21 (397) | 0.56 (9) | 0.22 |
| at_plastic | afternoon | 0.19 (253) | 0.15 (13) | 0.20 |
| at_metal | morning | 0.89 (91) | 0.86 (7) | 0.11 |
| at_metal | noon | 0.07 (54) | - (0) | 0.16 |
| at_metal | afternoon | 0.36 (25) | - (0) | 0.16 |

Reading: in the morning at_metal (0.89) and at_plastic (0.54) agree with the other targets far above 0.25; AP mines (0.29, 0.39; n=24, 18) are close to random -> the AP cast shadow is not reliably visible. At noon/afternoon nothing agrees systematically (0.06-0.36). Amplitudes are small (0.1-0.3 robust std of L): the cast shadow is weaker than the tuft/shadow texture.

Angle (hot direction - shadow direction), wrapped, targets with r>=6 and both defined; bins of 45 deg centred on 0, 45, ..., 180 (=opposite). Last column: share within 45 deg of opposite (|diff|>=135; random 0.25).

| session | n | +0 | +45 | +90 | +135 | +180 | -135 | -90 | -45 | opp. share |
|---|---|---|---|---|---|---|---|---|---|---|
| morning | 592 | 25 | 37 | 75 | 147 | 134 | 84 | 48 | 42 | 0.46 |
| noon | 567 | 108 | 57 | 65 | 56 | 68 | 59 | 63 | 91 | 0.24 |
| afternoon | 305 | 41 | 36 | 30 | 37 | 52 | 43 | 32 | 34 | 0.34 |

Reading: morning: the hot side is roughly opposite the shadow (|diff|>=135 for 46% vs 25% random; mode at +135..180), i.e. the sunlit side is warmer. Noon: no relation (slight excess near 0). Afternoon: weak (0.34).

Operator false alarms (score >= threshold, matching no box). Shadow at r in {4,7,11} (largest amplitude kept); deviation from the frame consensus of its boxed targets (unit vectors, all usable boxed targets; Rbar of that consensus shown).

| frame | y | x | score | r | shadow dir | dev (deg) | amplitude | frame Rbar (n) |
|---|---|---|---|---|---|---|---|---|
| f0006 | 55 | 49 | 4.36 | 7 | 18 | 39 | 0.64 | 0.47 (6) |
| f0006 | 467 | 483 | 0.11 | 7 | 261 | 78 | 0.28 | 0.47 (6) |
| f0009 | 94 | 5 | 0.64 | 4 | 154 | 78 | 0.24 | 0.70 (5) |
| f0014 | 406 | 188 | 0.60 | 11 | 48 | 14 | 0.47 | 0.60 (7) |
| f0020 | 379 | 453 | 1.42 | 11 | 56 | 9 | 0.32 | 0.59 (11) |
| f0026 | 112 | 45 | 1.52 | 7 | 308 | 63 | 0.31 | 0.76 (7) |
| f0032 | 43 | 276 | 4.14 | 7 | 216 | 14 | 0.33 | 0.67 (7) |
| f0043 | 30 | 482 | 12.25 | 11 | 155 | 69 | 0.19 | 0.54 (5) |
| f0043 | 37 | 437 | 2.41 | 11 | 331 | 115 | 0.31 | 0.54 (5) |
| f0057 | 199 | 129 | 2.46 | 11 | 218 | 17 | 0.35 | 0.70 (12) |
| f0058 | 478 | 258 | 0.89 | 4 | 225 | 5 | 0.51 | 0.78 (8) |
| f0060 | 80 | 542 | 0.25 | 11 | 217 | 7 | 0.34 | 0.66 (6) |
| f0063 | 88 | 388 | 0.31 | 7 | 38 | 24 | 0.57 | 0.79 (7) |
| f0066 | 238 | 228 | 7.14 | 7 | 19 | 43 | 0.46 | 0.59 (10) |
| f0066 | 187 | 332 | 3.24 | 4 | 201 | 139 | 0.21 | 0.59 (10) |
| f0067 | 188 | 212 | 5.78 | 7 | 19 | 32 | 0.40 | 0.62 (11) |
| f0068 | 243 | 135 | 5.38 | 4 | 19 | 26 | 0.52 | 0.70 (11) |
| f0069 | 389 | 206 | 0.20 | 7 | 40 | 3 | 0.48 | 0.65 (9) |
| f0070 | 187 | 239 | 4.71 | 4 | 7 | 45 | 0.57 | 0.61 (11) |
| f0071 | 354 | 102 | 11.25 | 11 | 350 | 44 | 0.45 | 0.18 (5) |
| f0072 | 481 | 468 | 5.92 | 4 | 200 | 160 | 0.66 | 0.51 (6) |
| f0072 | 79 | 42 | 2.58 | 7 | 33 | 33 | 0.57 | 0.51 (6) |
| f0074 | 299 | 464 | 2.08 | 7 | 186 | 175 | 0.31 | 0.40 (5) |
| f0075 | 102 | 317 | 1.20 | 4 | 338 | 66 | 0.81 | 0.95 (3) |
| f0095 | 72 | 376 | 0.71 | 7 | 75 | 118 | 0.24 | 0.39 (7) |
| f0096 | 244 | 197 | 0.55 | 4 | 349 | 150 | 0.41 | 0.19 (4) |
| f0097 | 117 | 248 | 3.12 | 4 | 261 | 5 | 0.97 | 0.26 (4) |
| f0107 | 323 | 595 | 1.63 | 7 | 253 | 160 | 0.80 | 0.07 (9) |
| f0143 | 376 | 153 | 0.88 | 4 | 298 | 121 | 0.25 | 0.21 (10) |
| f0147 | 130 | 258 | 0.80 | 4 | 130 | 126 | 0.38 | 0.12 (11) |
| f0157 | 343 | 191 | 0.48 | 4 | 336 | 131 | 0.29 | 0.37 (9) |
| f0160 | 236 | 554 | 1.29 | 4 | 248 | 106 | 0.99 | 0.38 (6) |
| f0161 | 208 | 525 | 2.29 | 4 | 230 | 96 | 0.72 | 0.60 (5) |
| f0162 | 208 | 512 | 1.48 | 4 | 246 | 74 | 0.36 | 0.51 (5) |
| f0163 | 122 | 486 | 0.36 | 4 | 238 | 93 | 0.48 | 0.68 (5) |
| f0171 | 159 | 350 | 1.95 | 11 | 335 | 171 | 0.20 | 0.40 (5) |
| f0176 | 502 | 447 | 0.77 | 4 | 122 | 150 | 0.60 | 0.28 (6) |
| f0187 | 86 | 254 | 0.22 | 11 | 25 | 141 | 0.36 | 0.20 (10) |
| f0197 | 122 | 571 | 5.25 | 11 | 350 | 87 | 0.52 | 0.80 (4) |
| f0197 | 46 | 545 | 1.96 | 4 | 52 | 25 | 0.50 | 0.80 (4) |
| f0207 | 167 | 492 | 0.49 | 11 | 93 | 28 | 0.50 | 0.40 (5) |
| f0213 | 15 | 585 | 0.83 | 4 | 202 | 148 | 0.41 | 0.32 (8) |
| f0213 | 327 | 367 | 0.67 | 4 | 101 | 111 | 0.37 | 0.32 (8) |
| f0216 | 280 | 425 | 3.71 | 4 | 199 | 10 | 0.40 | 0.71 (4) |
| f0217 | 509 | 286 | 7.34 | 0 | nan | nan | nan | 0.44 (5) |

FA summary: median |dev| 72 deg, share within 45 deg 0.43 (n=44); median FA amplitude 0.41 vs boxed targets 0.19.

Reading: 15 of the 24 morning FAs have their dark side within 45 deg of the frame consensus (raised objects casting a shadow like the mines: stones/clods/unboxed mines?), vs 4 of 20 at noon/afternoon (where frames have no consensus, so the deviation is uninformative). FA amplitudes (median 0.41) are twice those of boxed targets (0.19). The f0217 FA is at the border (no usable annulus).

## B3 body colour

Rules (body = median RGB on rho<=0.6r, ground = median RGB on rho in [1.5,3]r, CIELAB; applied in this order): yellow b*>=25 and db>=12; blue/cyan b*<=-8 and db<=-8; green/olive da<=-4 and a*<=-3; pink/peach da>=3 and a*>=2.5 and dL>=10; white/pale dL>=12 and body chroma<12; dark/black dL<=-12; else sand/tan/grey. Targets with r>=4: 1707 of 1763.

| group | class | n | recall | med dL | med dC | med dE |
|---|---|---|---|---|---|---|
| yellow | at_plastic | 105 | 1.00 | 22.2 | 35.8 | 41.7 |
| yellow | all | 106 | 1.00 | 22.2 | 35.9 | 41.8 |
| blue/cyan | ap_plastic | 16 | 0.31 | -18.1 | 21.8 | 28.8 |
| blue/cyan | at_plastic | 96 | 0.98 | -1.9 | 26.4 | 30.3 |
| blue/cyan | all | 115 | 0.86 | -5.4 | 24.8 | 29.9 |
| green/olive | ap_plastic | 111 | 0.96 | 14.4 | 10.0 | 18.7 |
| green/olive | ap_metal | 8 | 0.75 | 8.8 | 7.9 | 16.3 |
| green/olive | at_plastic | 123 | 0.82 | -5.3 | 10.9 | 17.0 |
| green/olive | at_metal | 81 | 0.57 | 0.6 | 8.2 | 9.7 |
| green/olive | all | 323 | 0.80 | 3.9 | 9.5 | 16.0 |
| pink/peach | at_plastic | 197 | 1.00 | 24.5 | 8.8 | 26.7 |
| pink/peach | all | 200 | 1.00 | 24.5 | 8.8 | 26.7 |
| white/pale | ap_plastic | 17 | 0.82 | 21.9 | 3.6 | 22.6 |
| white/pale | ap_metal | 46 | 0.78 | 24.3 | 3.6 | 24.8 |
| white/pale | at_plastic | 337 | 0.94 | 22.4 | 4.4 | 23.5 |
| white/pale | at_metal | 15 | 0.93 | 14.5 | 4.6 | 15.0 |
| white/pale | all | 415 | 0.92 | 22.4 | 4.2 | 23.4 |
| dark/black | ap_plastic | 4 | 0.00 | -14.0 | 5.8 | 15.1 |
| dark/black | at_plastic | 10 | 0.50 | -21.8 | 8.9 | 23.2 |
| dark/black | all | 14 | 0.36 | -17.0 | 7.6 | 17.9 |
| sand/tan/grey | ap_plastic | 92 | 0.48 | 1.2 | 3.7 | 7.4 |
| sand/tan/grey | ap_metal | 51 | 0.41 | 6.7 | 2.2 | 7.7 |
| sand/tan/grey | at_plastic | 305 | 0.94 | 2.6 | 4.0 | 6.0 |
| sand/tan/grey | at_metal | 86 | 0.79 | 2.1 | 7.1 | 11.9 |
| sand/tan/grey | all | 534 | 0.79 | 2.6 | 4.2 | 7.5 |

Reading: the operator's weak groups are sand/tan/grey AP (recall 0.41-0.48, dE ~7.5), dark AP (0/4) and blue/cyan AP (0.31, n=16; these are dark teal, dL -18); at_metal is weak when green/olive (0.57). Bright or saturated bodies (yellow, pink, white) are found at 0.92-1.00.

Why not ExG alone: ExG>0.1 selects the morning blue-cyan shadows (Lab ~35,-11,-13) and near-black pixels (small R+G+B); requiring G to be the largest channel by >=6 and R+G+B>=120 removes both (checked on overlays of f0001, f0081, f0169; f0081 shows real green blades).
Green vegetation: ExG=(2G-R-B)/(R+G+B) > 0.08 AND G >= R+6 AND G >= B+6 AND R+G+B >= 120, outside target neighbourhoods; frame usable if >= 200 px. Usable frames: 80 (morning 41, noon 10, afternoon 29); pixel counts median 350, max 3333. Median green-pixel Lab over usable frames: [33.3 -7.   4.1].

| group | n targets in such frames | med dE to ground | med dE to green veg | share dE_veg < dE_ground/2 | share dE_veg < dE_ground |
|---|---|---|---|---|---|
| yellow | 28 | 41.9 | 54.8 | 0.00 | 0.00 |
| blue/cyan | 39 | 29.8 | 32.2 | 0.05 | 0.44 |
| green/olive | 129 | 17.3 | 24.0 | 0.12 | 0.19 |
| pink/peach | 69 | 28.2 | 50.7 | 0.00 | 0.00 |
| white/pale | 131 | 25.6 | 42.3 | 0.00 | 0.00 |
| dark/black | 6 | 16.4 | 12.0 | 0.17 | 1.00 |
| sand/tan/grey | 136 | 11.6 | 24.6 | 0.00 | 0.00 |
| all | 538 | 22.6 | 32.7 | 0.03 | 0.09 |

Reading: January has no lush vegetation: the strict-green pixels are sparse (median 350 px/frame, 80 frames >= 200 px) and are dark olive grass blades (median Lab 33,-7,4), darker than every body group. Against this green only the 6 dark/black bodies come closer than to the ground, and green/olive bodies only for 12% (dE_veg < dE_ground/2). This green is far from May foliage (brighter, a* much more negative), so the table understates the May loss; by colour alone, the green/olive bodies (and the teal AP) are the ones whose hue lies on the vegetation side of the ground (da <= -4), while sand/tan/grey are already camouflaged in January (dE 7.5).

## checks (patch values)

f0019 k=0 ap_plastic r=7.3 c=(384,212): annulus mean L right/down/left/up = [171.8 115.6 127.  145. ] -> shadow dir 126 deg amp 0.32; body RGB [ 70.  122.5 129. ] ground RGB [169. 161. 153.] -> blue/cyan dL -18.5 dC 22.3; shadow share 0.34 phase sunlit; rim pct 70/63/83
f0030 k=2 at_plastic r=12.0 c=(197,241): annulus mean L right/down/left/up = [122.7 162.9 128.9 128.5] -> shadow dir 277 deg amp 0.15; body RGB [232. 212. 204.] ground RGB [138. 144. 144.] -> pink/peach dL 27.0 dC 10.6; shadow share 0.18 phase sunlit; rim pct 68/61/76
f0169 k=1 at_plastic r=30.7 c=(334,414): annulus mean L right/down/left/up = [132.7 133.2  96.2 110.6] -> shadow dir 196 deg amp 0.28; body RGB [183. 180. 176.] ground RGB [113. 120. 112.] -> white/pale dL 23.8 dC 4.7; shadow share 0.63 phase ; rim pct 67/69/80

Check reading: the quadrant means agree with the harmonic (f0019 darkest down/left -> 126; f0169 darkest left -> 196); f0030 k=2 has a weak, spread dark side (amp 0.15, 277 deg, right and up both ~123-129), typical of the low-amplitude majority. Body/ground RGB match the group labels (teal AP, pale-peach AT, light-grey AT on a greenish ground -> white/pale).
