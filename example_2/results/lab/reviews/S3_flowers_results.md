# S3 flowers: spring clutter implanted in the visible image (reviewer S, round 3)

Script `reviews/S3_flowers_run.py` (run / report / figure); per frame x condition `reviews/S3_flowers_frames.tsv`;
example `reviews/S3_flowers_example.png` (f0100, noon, AT 31.4 px, r 2.10 px, 100 yellow: no flower answered; 4 of 5 AP boxes missed vs 0 in the control).

Set-up: every third frame (f0001, f0004, ..., f0217; 73 frames: 25 morning, 28 noon, 20 afternoon). Flower = disc of radius
r = max(1, AT/15) px (4 cm), 8x8-supersampled coverage blurred by Gaussian sigma 0.7, alpha-blended into rgb only, colour
yellow (235,200,40) or white (240,240,230) times jitter U[0.8,1]. Centres uniform, >= 1 AT from every box, >= 3r apart,
>= 2 px inside; seed 1000 n + frame number (yellow and white share positions). All requested flowers fitted in every frame
(placed = requested everywhere). Operator `operators/final` run unchanged (4 processes).
Flower answered = an answer (score >= threshold) within r+2 px of its centre. "FA not on flower" = answers not matched to
a box (PROBLEM.md rule, `S3_view.match`) and not within r+2 px of a flower. Small AP = boxed AP with half of larger side < 6 px.

**Sanity check:** control (n = 0) reproduces `organiser_runs/round_3/outputs` on 73/73 frames (same rows, |diff| <= 1e-6, same threshold).
**Control triple (73 frames): AP missed 31/124, AT missed 17/470, answers on no box 47; 0 frames without answer.**

## Reading

1. White clover heads are essentially never answered (3, 7, 2, 2 flowers at n = 10/30/100/300; best nearby row median: no row at all, q99 <= -0.35), and leave the triple at control level (AP +1..+5, AT -1..+5, FA -3..-7).
2. Yellow dandelions at low density ARE answered as mines: n = 10 -> 730/730 answered, median log-odds 13 (higher than the small AP mines, median 1.8). FA not on flower also doubles (47 -> 99), while AP misses drop (31 -> 21).
3. Per frame the response is all-or-nothing: at n = 30, 56 frames answer all 30 flowers, 12 answer none, 5 partially (81 % overall); at n >= 100, 0 frames answer all of them, and 71 (n = 100) / 65 (n = 300) answer none.
4. When the flowers stop being answered, they still hurt: at n = 100 yellow, AP missed 113 vs 31 (+82), AT missed 61 vs 17 (+44); 4 frames have no answer at all.
5. Small AP mines (41 boxes): best nearby score falls from median 1.84 (66 % >= 0) in the control to -2.25 (32 %) at n = 30, and -5.05 (0 %) at n = 100 yellow; all 41 are missed at n >= 100 (control 14).
6. The damage is concentrated where small AP are: noon (+50 AP missed at n = 100) and the 13-35 px scale classes; the small-scale afternoon frames (AT < 13) lose AT mines (+28 at n = 30-100, 3 frames empty).
7. Reading: the operator calibrates evidence against the frame's own candidates. A few yellow dots are the most extreme visible objects in a frame and become top-ranked "mines"; many dots become the background law and push the real mines' tails below threshold.
8. Either way a May field with a few to a few hundred dandelions per frame (n = 100 ~ 1 per 3300 px) breaks the operator: false alarms at 10-30, lost AP (and some AT) mines at >= 30.
9. Thermal is untouched by construction, so the operator's visible-only evidence is sufficient to declare a mine at a thermally invisible dot, and sufficient to suppress true mines.
10. Not measured: real flowers have petals/texture and leaves; colours other than these two; densities between 30 and 100 (the transition).

## Control (n = 0) on the 73 frames

| split | frames | AP boxes | AP missed | AT boxes | AT missed | answers on no box | frames with no answer | small AP (half<6) | small AP missed |
|---|---|---|---|---|---|---|---|---|---|
| all | 73 | 124 | 31 | 470 | 17 | 47 | 0 | 41 | 14 |
| morning | 25 | 16 | 7 | 186 | 12 | 18 | 0 | 1 | 1 |
| noon | 28 | 70 | 16 | 170 | 2 | 6 | 0 | 29 | 11 |
| afternoon | 20 | 38 | 8 | 114 | 3 | 23 | 0 | 11 | 2 |
| AT <13 | 7 | 6 | 2 | 54 | 1 | 9 | 0 | 3 | 1 |
| AT 13-22 | 24 | 38 | 15 | 208 | 12 | 16 | 0 | 26 | 12 |
| AT 22-35 | 21 | 46 | 7 | 130 | 3 | 15 | 0 | 12 | 1 |
| AT >35 | 21 | 34 | 7 | 78 | 1 | 7 | 0 | 0 | 0 |

## Split: all

| condition | flowers placed (req) | flowers answered | share | AP missed (ctrl, diff) | AT missed (ctrl, diff) | FA not on flower (ctrl, diff) | small AP missed (ctrl, diff) | frames no answer (ctrl) |
|---|---|---|---|---|---|---|---|---|
| yellow 10 | 730 (730) | 730 | 1.000 | 21 (31, -10) | 19 (17, +2) | 99 (47, +52) | 13 (14, -1) | 0 (0) |
| yellow 30 | 2190 (2190) | 1773 | 0.810 | 56 (31, +25) | 47 (17, +30) | 98 (47, +51) | 28 (14, +14) | 3 (0) |
| yellow 100 | 7300 (7300) | 2 | 0.000 | 113 (31, +82) | 61 (17, +44) | 24 (47, -23) | 41 (14, +27) | 4 (0) |
| yellow 300 | 21900 (21900) | 15 | 0.001 | 97 (31, +66) | 47 (17, +30) | 15 (47, -32) | 41 (14, +27) | 2 (0) |
| white 10 | 730 (730) | 3 | 0.004 | 32 (31, +1) | 16 (17, -1) | 44 (47, -3) | 14 (14, +0) | 0 (0) |
| white 30 | 2190 (2190) | 7 | 0.003 | 35 (31, +4) | 18 (17, +1) | 42 (47, -5) | 13 (14, -1) | 0 (0) |
| white 100 | 7300 (7300) | 2 | 0.000 | 32 (31, +1) | 17 (17, +0) | 40 (47, -7) | 13 (14, -1) | 0 (0) |
| white 300 | 21900 (21900) | 2 | 0.000 | 36 (31, +5) | 22 (17, +5) | 43 (47, -4) | 15 (14, +1) | 1 (0) |

## Split: morning

| condition | flowers placed (req) | flowers answered | share | AP missed (ctrl, diff) | AT missed (ctrl, diff) | FA not on flower (ctrl, diff) | small AP missed (ctrl, diff) | frames no answer (ctrl) |
|---|---|---|---|---|---|---|---|---|
| yellow 10 | 250 (250) | 250 | 1.000 | 6 (7, -1) | 15 (12, +3) | 33 (18, +15) | 1 (1, +0) | 0 (0) |
| yellow 30 | 750 (750) | 750 | 1.000 | 8 (7, +1) | 13 (12, +1) | 47 (18, +29) | 1 (1, +0) | 0 (0) |
| yellow 100 | 2500 (2500) | 0 | 0.000 | 12 (7, +5) | 23 (12, +11) | 14 (18, -4) | 1 (1, +0) | 1 (0) |
| yellow 300 | 7500 (7500) | 8 | 0.001 | 11 (7, +4) | 25 (12, +13) | 10 (18, -8) | 1 (1, +0) | 0 (0) |
| white 10 | 250 (250) | 0 | 0.000 | 7 (7, +0) | 11 (12, -1) | 19 (18, +1) | 1 (1, +0) | 0 (0) |
| white 30 | 750 (750) | 0 | 0.000 | 7 (7, +0) | 13 (12, +1) | 16 (18, -2) | 1 (1, +0) | 0 (0) |
| white 100 | 2500 (2500) | 0 | 0.000 | 6 (7, -1) | 12 (12, +0) | 16 (18, -2) | 1 (1, +0) | 0 (0) |
| white 300 | 7500 (7500) | 1 | 0.000 | 6 (7, -1) | 12 (12, +0) | 19 (18, +1) | 1 (1, +0) | 0 (0) |

## Split: noon

| condition | flowers placed (req) | flowers answered | share | AP missed (ctrl, diff) | AT missed (ctrl, diff) | FA not on flower (ctrl, diff) | small AP missed (ctrl, diff) | frames no answer (ctrl) |
|---|---|---|---|---|---|---|---|---|
| yellow 10 | 280 (280) | 280 | 1.000 | 13 (16, -3) | 2 (2, +0) | 33 (6, +27) | 11 (11, +0) | 0 (0) |
| yellow 30 | 840 (840) | 665 | 0.792 | 29 (16, +13) | 3 (2, +1) | 33 (6, +27) | 20 (11, +9) | 0 (0) |
| yellow 100 | 2800 (2800) | 1 | 0.000 | 66 (16, +50) | 3 (2, +1) | 6 (6, +0) | 29 (11, +18) | 0 (0) |
| yellow 300 | 8400 (8400) | 2 | 0.000 | 56 (16, +40) | 3 (2, +1) | 2 (6, -4) | 29 (11, +18) | 0 (0) |
| white 10 | 280 (280) | 3 | 0.011 | 17 (16, +1) | 2 (2, +0) | 6 (6, +0) | 11 (11, +0) | 0 (0) |
| white 30 | 840 (840) | 6 | 0.007 | 20 (16, +4) | 2 (2, +0) | 5 (6, -1) | 11 (11, +0) | 0 (0) |
| white 100 | 2800 (2800) | 1 | 0.000 | 17 (16, +1) | 2 (2, +0) | 5 (6, -1) | 11 (11, +0) | 0 (0) |
| white 300 | 8400 (8400) | 0 | 0.000 | 20 (16, +4) | 2 (2, +0) | 5 (6, -1) | 12 (11, +1) | 0 (0) |

## Split: afternoon

| condition | flowers placed (req) | flowers answered | share | AP missed (ctrl, diff) | AT missed (ctrl, diff) | FA not on flower (ctrl, diff) | small AP missed (ctrl, diff) | frames no answer (ctrl) |
|---|---|---|---|---|---|---|---|---|
| yellow 10 | 200 (200) | 200 | 1.000 | 2 (8, -6) | 2 (3, -1) | 33 (23, +10) | 1 (2, -1) | 0 (0) |
| yellow 30 | 600 (600) | 358 | 0.597 | 19 (8, +11) | 31 (3, +28) | 18 (23, -5) | 7 (2, +5) | 3 (0) |
| yellow 100 | 2000 (2000) | 1 | 0.001 | 35 (8, +27) | 35 (3, +32) | 4 (23, -19) | 11 (2, +9) | 3 (0) |
| yellow 300 | 6000 (6000) | 5 | 0.001 | 30 (8, +22) | 19 (3, +16) | 3 (23, -20) | 11 (2, +9) | 2 (0) |
| white 10 | 200 (200) | 0 | 0.000 | 8 (8, +0) | 3 (3, +0) | 19 (23, -4) | 2 (2, +0) | 0 (0) |
| white 30 | 600 (600) | 1 | 0.002 | 8 (8, +0) | 3 (3, +0) | 21 (23, -2) | 1 (2, -1) | 0 (0) |
| white 100 | 2000 (2000) | 1 | 0.001 | 9 (8, +1) | 3 (3, +0) | 19 (23, -4) | 1 (2, -1) | 0 (0) |
| white 300 | 6000 (6000) | 1 | 0.000 | 10 (8, +2) | 8 (3, +5) | 19 (23, -4) | 2 (2, +0) | 1 (0) |

## Split: AT <13

| condition | flowers placed (req) | flowers answered | share | AP missed (ctrl, diff) | AT missed (ctrl, diff) | FA not on flower (ctrl, diff) | small AP missed (ctrl, diff) | frames no answer (ctrl) |
|---|---|---|---|---|---|---|---|---|
| yellow 10 | 70 (70) | 70 | 1.000 | 2 (2, +0) | 0 (1, -1) | 12 (9, +3) | 1 (1, +0) | 0 (0) |
| yellow 30 | 210 (210) | 60 | 0.286 | 6 (2, +4) | 28 (1, +27) | 1 (9, -8) | 3 (1, +2) | 3 (0) |
| yellow 100 | 700 (700) | 0 | 0.000 | 6 (2, +4) | 29 (1, +28) | 0 (9, -9) | 3 (1, +2) | 3 (0) |
| yellow 300 | 2100 (2100) | 0 | 0.000 | 6 (2, +4) | 17 (1, +16) | 2 (9, -7) | 3 (1, +2) | 2 (0) |
| white 10 | 70 (70) | 0 | 0.000 | 2 (2, +0) | 1 (1, +0) | 8 (9, -1) | 1 (1, +0) | 0 (0) |
| white 30 | 210 (210) | 0 | 0.000 | 2 (2, +0) | 2 (1, +1) | 8 (9, -1) | 1 (1, +0) | 0 (0) |
| white 100 | 700 (700) | 0 | 0.000 | 2 (2, +0) | 1 (1, +0) | 9 (9, +0) | 1 (1, +0) | 0 (0) |
| white 300 | 2100 (2100) | 0 | 0.000 | 2 (2, +0) | 7 (1, +6) | 8 (9, -1) | 1 (1, +0) | 1 (0) |

## Split: AT 13-22

| condition | flowers placed (req) | flowers answered | share | AP missed (ctrl, diff) | AT missed (ctrl, diff) | FA not on flower (ctrl, diff) | small AP missed (ctrl, diff) | frames no answer (ctrl) |
|---|---|---|---|---|---|---|---|---|
| yellow 10 | 240 (240) | 240 | 1.000 | 13 (15, -2) | 16 (12, +4) | 35 (16, +19) | 12 (12, +0) | 0 (0) |
| yellow 30 | 720 (720) | 455 | 0.632 | 34 (15, +19) | 15 (12, +3) | 34 (16, +18) | 24 (12, +12) | 0 (0) |
| yellow 100 | 2400 (2400) | 2 | 0.001 | 38 (15, +23) | 21 (12, +9) | 11 (16, -5) | 26 (12, +14) | 0 (0) |
| yellow 300 | 7200 (7200) | 11 | 0.002 | 38 (15, +23) | 19 (12, +7) | 5 (16, -11) | 26 (12, +14) | 0 (0) |
| white 10 | 240 (240) | 0 | 0.000 | 15 (15, +0) | 12 (12, +0) | 17 (16, +1) | 12 (12, +0) | 0 (0) |
| white 30 | 720 (720) | 0 | 0.000 | 14 (15, -1) | 13 (12, +1) | 17 (16, +1) | 11 (12, -1) | 0 (0) |
| white 100 | 2400 (2400) | 1 | 0.000 | 14 (15, -1) | 12 (12, +0) | 14 (16, -2) | 11 (12, -1) | 0 (0) |
| white 300 | 7200 (7200) | 1 | 0.000 | 15 (15, +0) | 11 (12, -1) | 20 (16, +4) | 12 (12, +0) | 0 (0) |

## Split: AT 22-35

| condition | flowers placed (req) | flowers answered | share | AP missed (ctrl, diff) | AT missed (ctrl, diff) | FA not on flower (ctrl, diff) | small AP missed (ctrl, diff) | frames no answer (ctrl) |
|---|---|---|---|---|---|---|---|---|
| yellow 10 | 210 (210) | 210 | 1.000 | 4 (7, -3) | 3 (3, +0) | 31 (15, +16) | 0 (1, -1) | 0 (0) |
| yellow 30 | 630 (630) | 629 | 0.998 | 13 (7, +6) | 4 (3, +1) | 36 (15, +21) | 1 (1, +0) | 0 (0) |
| yellow 100 | 2100 (2100) | 0 | 0.000 | 43 (7, +36) | 5 (3, +2) | 11 (15, -4) | 12 (1, +11) | 0 (0) |
| yellow 300 | 6300 (6300) | 4 | 0.001 | 39 (7, +32) | 8 (3, +5) | 5 (15, -10) | 12 (1, +11) | 0 (0) |
| white 10 | 210 (210) | 0 | 0.000 | 8 (7, +1) | 2 (3, -1) | 12 (15, -3) | 1 (1, +0) | 0 (0) |
| white 30 | 630 (630) | 0 | 0.000 | 9 (7, +2) | 2 (3, -1) | 11 (15, -4) | 1 (1, +0) | 0 (0) |
| white 100 | 2100 (2100) | 0 | 0.000 | 7 (7, +0) | 3 (3, +0) | 12 (15, -3) | 1 (1, +0) | 0 (0) |
| white 300 | 6300 (6300) | 1 | 0.000 | 9 (7, +2) | 3 (3, +0) | 10 (15, -5) | 2 (1, +1) | 0 (0) |

## Split: AT >35

| condition | flowers placed (req) | flowers answered | share | AP missed (ctrl, diff) | AT missed (ctrl, diff) | FA not on flower (ctrl, diff) | small AP missed (ctrl, diff) | frames no answer (ctrl) |
|---|---|---|---|---|---|---|---|---|
| yellow 10 | 210 (210) | 210 | 1.000 | 2 (7, -5) | 0 (1, -1) | 21 (7, +14) | 0 (0, +0) | 0 (0) |
| yellow 30 | 630 (630) | 629 | 0.998 | 3 (7, -4) | 0 (1, -1) | 27 (7, +20) | 0 (0, +0) | 0 (0) |
| yellow 100 | 2100 (2100) | 0 | 0.000 | 26 (7, +19) | 6 (1, +5) | 2 (7, -5) | 0 (0, +0) | 1 (0) |
| yellow 300 | 6300 (6300) | 0 | 0.000 | 14 (7, +7) | 3 (1, +2) | 3 (7, -4) | 0 (0, +0) | 0 (0) |
| white 10 | 210 (210) | 3 | 0.014 | 7 (7, +0) | 1 (1, +0) | 7 (7, +0) | 0 (0, +0) | 0 (0) |
| white 30 | 630 (630) | 7 | 0.011 | 10 (7, +3) | 1 (1, +0) | 6 (7, -1) | 0 (0, +0) | 0 (0) |
| white 100 | 2100 (2100) | 1 | 0.000 | 9 (7, +2) | 1 (1, +0) | 5 (7, -2) | 0 (0, +0) | 0 (0) |
| white 300 | 6300 (6300) | 0 | 0.000 | 10 (7, +3) | 1 (1, +0) | 5 (7, -2) | 0 (0, +0) | 0 (0) |

## Best returned row (log-odds) within r+2 px of each flower (all frames; "none" = no returned row there)

| condition | flowers | q50 | q90 | q99 | share >= 0 | share >= -1 | share >= -2 | share no row |
|---|---|---|---|---|---|---|---|---|
| yellow 10 | 730 | 13.06 | 21.37 | 24.00 | 1.000 | 1.000 | 1.000 | 0.000 |
| yellow 30 | 2190 | 7.90 | 17.26 | 20.03 | 0.810 | 0.815 | 0.822 | 0.021 |
| yellow 100 | 7300 | none | -5.36 | -2.97 | 0.000 | 0.001 | 0.003 | 0.635 |
| yellow 300 | 21900 | none | -5.19 | -2.85 | 0.001 | 0.001 | 0.004 | 0.537 |
| white 10 | 730 | none | -3.90 | -0.35 | 0.004 | 0.015 | 0.036 | 0.615 |
| white 30 | 2190 | none | -4.32 | -1.40 | 0.003 | 0.006 | 0.018 | 0.628 |
| white 100 | 7300 | none | -5.44 | -3.14 | 0.000 | 0.001 | 0.003 | 0.685 |
| white 300 | 21900 | none | -5.90 | -3.71 | 0.000 | 0.000 | 0.001 | 0.728 |

### by session / scale class (yellow 100 and white 100)

| condition | split | flowers | q50 | q90 | q99 | share >= 0 | share >= -1 | share >= -2 | share no row |
|---|---|---|---|---|---|---|---|---|---|
| yellow 100 | morning | 2500 | none | -5.12 | -2.55 | 0.000 | 0.001 | 0.006 | 0.552 |
| yellow 100 | noon | 2800 | none | -5.40 | -3.07 | 0.000 | 0.000 | 0.001 | 0.721 |
| yellow 100 | afternoon | 2000 | none | -5.52 | -3.41 | 0.001 | 0.001 | 0.002 | 0.619 |
| yellow 100 | <13 | 700 | -14.03 | -5.56 | -2.94 | 0.000 | 0.000 | 0.003 | 0.334 |
| yellow 100 | 13-22 | 2400 | none | -5.47 | -2.76 | 0.001 | 0.003 | 0.005 | 0.609 |
| yellow 100 | 22-35 | 2100 | none | -5.90 | -3.31 | 0.000 | 0.000 | 0.001 | 0.803 |
| yellow 100 | >35 | 2100 | none | -5.03 | -3.20 | 0.000 | 0.000 | 0.001 | 0.598 |
| white 100 | morning | 2500 | none | -7.47 | -3.73 | 0.000 | 0.000 | 0.000 | 0.850 |
| white 100 | noon | 2800 | none | -5.00 | -2.94 | 0.000 | 0.001 | 0.005 | 0.580 |
| white 100 | afternoon | 2000 | none | -5.43 | -3.00 | 0.001 | 0.002 | 0.003 | 0.625 |
| white 100 | <13 | 700 | none | -6.25 | -3.11 | 0.000 | 0.001 | 0.001 | 0.744 |
| white 100 | 13-22 | 2400 | none | -7.53 | -3.98 | 0.000 | 0.000 | 0.001 | 0.810 |
| white 100 | 22-35 | 2100 | none | -5.22 | -2.75 | 0.000 | 0.000 | 0.005 | 0.691 |
| white 100 | >35 | 2100 | none | -4.86 | -2.90 | 0.000 | 0.001 | 0.003 | 0.516 |

## Best returned row (log-odds) on boxed AP mines with half-size < 6 px

| condition | split | boxes | q50 | q90 | q99 | share >= 0 | share >= -1 | share >= -2 | share no row |
|---|---|---|---|---|---|---|---|---|---|
| control 0 | all | 41 | 1.84 | 7.01 | 11.84 | 0.659 | 0.805 | 0.878 | 0.000 |
| control 0 | morning | 1 | -1.99 | -1.99 | -1.99 | 0.000 | 0.000 | 1.000 | 0.000 |
| control 0 | noon | 29 | 0.84 | 7.77 | 11.84 | 0.621 | 0.793 | 0.862 | 0.000 |
| control 0 | afternoon | 11 | 2.87 | 4.65 | 10.77 | 0.818 | 0.909 | 0.909 | 0.000 |
| control 0 | <13 | 3 | 1.84 | 2.09 | 2.09 | 0.667 | 0.667 | 0.667 | 0.000 |
| control 0 | 13-22 | 26 | 0.18 | 6.77 | 10.77 | 0.538 | 0.731 | 0.846 | 0.000 |
| control 0 | 22-35 | 12 | 4.25 | 8.06 | 11.84 | 0.917 | 1.000 | 1.000 | 0.000 |
| control 0 | >35 | - | - | - | - | - | - | - | - |
| yellow 10 | all | 41 | 1.34 | 7.65 | 11.29 | 0.683 | 0.878 | 0.927 | 0.024 |
| yellow 30 | all | 41 | -2.25 | 3.18 | 6.87 | 0.317 | 0.390 | 0.463 | 0.098 |
| yellow 100 | all | 41 | -5.05 | -2.80 | -1.05 | 0.000 | 0.000 | 0.049 | 0.244 |
| yellow 300 | all | 41 | -4.20 | -2.52 | -0.35 | 0.000 | 0.024 | 0.073 | 0.146 |
| white 10 | all | 41 | 1.90 | 7.12 | 10.77 | 0.659 | 0.829 | 0.854 | 0.000 |
| white 30 | all | 41 | 1.91 | 7.03 | 12.63 | 0.683 | 0.854 | 0.902 | 0.000 |
| white 100 | all | 41 | 1.44 | 6.69 | 11.09 | 0.683 | 0.854 | 0.878 | 0.000 |
| white 300 | all | 41 | 1.07 | 6.70 | 11.52 | 0.634 | 0.780 | 0.854 | 0.000 |
