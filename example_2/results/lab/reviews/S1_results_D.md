# S1-D: what residual visible/thermal misregistration costs the final operator (217 frames)

Scripts: `reviews/S1_D_run.py` (per-frame statistics once, then all variants; per-frame pickles in `/tmp/S1/D_frames/`, merged in `/tmp/S1/D_raw.pkl`), `reviews/S1_D_analyze.py` (tables -> `/tmp/S1/D_tables.txt`, `/tmp/S1/D_variants.tsv`). Matcher: `S1_C_common.match`.

## Error counts (threshold 0)

| variant | AP missed | AT missed | false | total | morning / noon / afternoon |
|---|---|---|---|---|---|
| base (my re-implementation of detect, t=0) | **149** | **128** | **45** | 322 | 138 / 98 / 86 |
| oracle t* (box-based, +-12) | 147 | 112 | 56 | 315 | 133 / 98 / 84 |
| shift10 (lab `register`, max_shift=10) | 149 | 120 | 51 | 320 | 135 / 98 / 87 |
| two-pass t_hat (visible-confident objects) | 147 | 111 | 55 | 313 | 135 / 96 / 82 |
| wideTh (no shift, h_Th = max(h,6)) | 145 | 113 | 78 | 336 | 144 / 97 / 95 |
| (visible only, first pass of two-pass) | 106 | 217 | 161 | 484 | 283 / 103 / 98 |

The baseline reproduces the official 149/128/45 exactly. shift10 also matches the lab's own `variants.tsv` row (149/120/51, 135/98/87).
Reading: even the oracle shift only recovers 16 AT, gives back 11 false alarms, and saves 7 errors net (2%). So misregistration costs the operator about 5-9 errors out of 322. The target-free two-pass gets the whole oracle gain (-9 net). Widening the window recovers as many AT but adds 33 false alarms.

Missed by class (morning/noon/afternoon), and false by session:

| variant | ap_plastic | ap_metal | at_plastic | at_metal | false |
|---|---|---|---|---|---|
| n targets | 25/168/83 | 22/55/46 | 480/425/275 | 99/58/27 | |
| base | 14/49/29 | 9/33/15 | 41/4/27 | 50/5/1 | 24/7/14 |
| oracle | 15/47/29 | 8/33/15 | 35/4/18 | 48/6/1 | 27/8/21 |
| shift10 | 14/48/29 | 9/33/16 | 38/4/22 | 50/5/1 | 24/8/19 |
| twopass | 15/47/29 | 9/32/15 | 35/4/17 | 49/5/1 | 27/8/20 |
| wideTh | 14/47/28 | 8/33/15 | 32/4/25 | 46/5/1 | 44/8/26 |

Reading: the whole gain is AT plastic (morning -6, afternoon -9/-10). No shift helps AP (about 125 AP missed in noon/afternoon stay missed) or morning AT metal (about 50 missed).

## D1. Evidence of the best candidate on each target (baseline; max log-odds among candidates within box+2 px)

| class | session | found n: med u_V, u_Th | missed n: med u_V, u_Th |
|---|---|---|---|
| ap_plastic | morning | 11: 12.0, 4.2 | 14: 4.1, 0.0 |
| ap_plastic | noon | 119: 14.1, 0.1 | 49: 4.5, 0.0 |
| ap_plastic | afternoon | 54: 13.9, 0.0 | 29: 6.1, 0.0 |
| ap_metal | morning | 13: 9.0, 2.5 | 9: 2.2, 0.2 |
| ap_metal | noon | 22: 16.7, 0.0 | 33: 6.6, 0.0 |
| ap_metal | afternoon | 31: 10.5, 2.7 | 15: 7.4, 0.0 |
| at_plastic | morning | 439: 10.5, 8.9 | 41: 0.9, 5.7 |
| at_plastic | noon | 421: 20.8, 1.7 | 4: 4.0, 0.0 |
| at_plastic | afternoon | 248: 15.4, 2.9 | 27: 4.8, 0.0 |
| at_metal | morning | 49: 6.6, 7.1 | 50: 4.5, 0.1 |
| at_metal | noon | 53: 15.7, 3.6 | 5: 7.1, 0.2 |
| at_metal | afternoon | 26: 13.2, 2.3 | 1: 6.0, 0.8 |

Every target has at least one candidate on it. Reading: found targets are carried by u_V. Thermal evidence is about 0 for AP at noon and afternoon, whether found or missed. Missed targets mostly have weak u_V (median 1-7 nats). Only morning AT plastic misses have real thermal evidence (5.7) and fail on the visible side.

## D2. Oracle shift t* (+-12 px, lab Th, radii within x1.6 of half-size; 202 frames with >=3 boxes, 15 frames t*=0)

cheb = max(|dy|,|dx|): this is the quantity that counts against the square max-window of half-width h (h = 1,2,3,8 for bands 0-3).

| group | n | median abs(t*) | IQR | at +-12 limit | cheb > h of AT band | cheb > h of AP band | median (dy,dx) |
|---|---|---|---|---|---|---|---|
| morning | 73 | 2.2 | 1.4-4.1 | 0% | 14% | 33% (n=33) | (0,-1) |
| noon | 75 | 4.5 | 3.0-6.2 | 3% | 43% | 77% (n=71) | (-1,-2) |
| afternoon | 54 | 5.1 | 3.6-7.1 | 0% | 62% (n=53) | 76% (n=46) | (+2,-5) |
| s<20 px | 67 | 4.2 | 2.2-6.3 | 0% | 57% | 84% | (0,-3) |
| 20<=s<28 | 68 | 3.9 | 2.2-5.4 | 1% | 46% | 70% | (0,-1) |
| s>=28 | 67 | 4.0 | 2.2-5.0 | 1% | 9% | 54% | (+1,-1) |
| all | 202 | 4.0 | 2.2-5.8 | 1% | 37% | 67% | (0,-2) |

Agreement with A_shift.pkl: within 1 px (cheb) in 48% of frames and within 2 px in 76%. Restricted to frames where A is not at its +-6 limit: 54% and 80%. Correlations: dy 0.78, dx 0.72. With +-12, only 3%/11%/24% of morning/noon/afternoon frames go beyond 6 px (A had 11/28/37% at its limit), so A's limit hits were mostly not real shifts beyond 6 px.
Reading: the shift is larger than the AP window in about 3/4 of noon/afternoon frames, and larger than the AT window in 43-62% of them (small-scale frames). But since thermal AP evidence is about 0 even after the shift (below), being out of the window does not cost AP detections.

u_Th read at the box centre (lab window, box band): share >= 3 nats / >= 6 nats.

| class | session | n | no shift | LOO shift | t* (in-sample) |
|---|---|---|---|---|---|
| ap_plastic | morning | 25 | 36/8 | 32/8 | 36/8 |
| ap_plastic | noon | 168 | 11/2 | 14/2 | 15/2 |
| ap_plastic | afternoon | 83 | 11/5 | 16/5 | 16/6 |
| ap_metal | morning | 22 | 36/32 | 50/27 | 50/36 |
| ap_metal | noon | 55 | 0/0 | 0/0 | 0/0 |
| ap_metal | afternoon | 46 | 33/20 | 37/22 | 37/22 |
| at_plastic | morning | 480 | 90/68 | 91/72 | 91/72 |
| at_plastic | noon | 425 | 39/25 | 41/28 | 41/28 |
| at_plastic | afternoon | 275 | 43/24 | 61/35 | 62/35 |
| at_metal | morning | 99 | 54/37 | 56/38 | 56/38 |
| at_metal | noon | 58 | 50/21 | 59/24 | 59/26 |
| at_metal | afternoon | 27 | 30/11 | 52/30 | 52/30 |

Reading: the shift matters for afternoon AT (plastic 43 -> 61% at >= 3 nats; metal 30 -> 52%) and noon AT metal. For AP it adds at most about 5 points: the thermal AP signal is missing, not misplaced. LOO and in-sample t* are almost identical (median cheb(t_loo - t*) = 0), so t* is not an overfit to the box being scored.

## D3. Target-free shifts vs t* (202 frames with >=3 boxes)

| estimator | within 2 px of t* | median abs(t - t*) | returns (0,0) | errors (AP/AT/false) |
|---|---|---|---|---|
| shift10 (lab register, z>=6 gate) | 60% (m 67, n 64, a 46) | 2.2 | 59% (m 73, n 43, a 65) | 149/120/51 |
| shift10, frames where t != 0 (n=82) | 93% | 1.0 | - | |
| two-pass t_hat (198/217 frames with >=3 objects) | 75% (m 75, n 67, a 85) | 1.4 | 7% | 147/111/55 |
| wideTh h_Th=max(h,6) | - | - | - | 145/113/78 |

Reading: the lab's register is accurate when it fires (93% within 2 px), but its z-gate leaves 59% of frames unshifted. That is why it gets only half of the oracle AT gain. The two-pass estimate is non-zero in 93% of frames and matches the oracle's error counts (313 vs 315 total).

## D4. Is the shift a property of the frame or of the height?

| session | consecutive pairs | median abs(d dy) / abs(d dx) | median abs(d t) | random pairs in session | corr(abs(t*), s) Pearson / Spearman |
|---|---|---|---|---|---|
| morning | 70 | 2.0 / 1.0 | 2.2 | 3.6 | 0.35 / 0.29 |
| noon | 70 | 3.0 / 2.0 | 5.4 | 5.7 | -0.14 / -0.10 |
| afternoon | 49 | 2.0 / 2.0 | 3.0 | 4.1 | -0.36 / -0.44 |
| all | | | | | -0.06 / -0.08 (dy vs s 0.11, dx vs s 0.30) |

Reading: from one frame to the next the shift changes by 2-5 px, only a little less than between random frames of the same session (at noon, no less at all). Its link to height/scale s is weak and changes sign between sessions. So the shift is mainly per-frame (timing/attitude), with a session offset (afternoon dx about -5). It is not a fixed function of height, and has to be estimated frame by frame.

## Deviations / definitions used
- Box centre = rounded box midpoint. Half-size = 0.5*sqrt(h*w). Box band = the band its half-size falls in (lab's `digitize` on band start radii). t* ties go to the smallest abs(t). Points shifted outside the frame contribute 0.
- LOO: t from the other boxes with the same rule (needs >=3 other boxes, else 0). u_Th "with shift" is read with the unshifted frame's Th law at c+t. This is equivalent to re-fitting the law on the translated Th except for edge-padding effects on the peak law.
- Two-pass: the object's band is taken from its extent (`objects` column 3; it starts as the founder radius). Translation of Th uses the lab's mechanics (edge pad, out(x)=Th(x+t)).
- For the per-frame "AT/AP band", the band of the median half-size of that class in the frame is used. "Larger than h" uses cheb(t*) > h. Size groups are terciles of C_scale `s` (one frame has no s).
- The detection variants reuse the same V/Th statistics and the same V law. A Th law is recomputed whenever Th is translated. wideTh reuses the base Th law and only changes the evidence window.
