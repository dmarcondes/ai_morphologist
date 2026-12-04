# S3 flowers2: bounding variants of the flower instrument (reviewer S, round 3)

Script `reviews/S3_flowers2_run.py` (imports `reviews/S3_flowers_run.py` for frames, placement, seeds, radii, implant, matching and evaluation; cache `/tmp/S3/flowers2/cache`); per frame x condition `reviews/S3_flowers2_frames.tsv` (column `ctrl` = which control a row is compared against).
Same 73 frames, same positions/jitter/radii as the first run (seed 1000 n + frame), n = 10 and 100. Operator `operators/final` run unchanged (6 processes).

- (A) desat40: Y = 192.225; colour = Y + 0.4 (c - Y) = (209.34, 195.34, 131.33) ~ (209, 195, 131). (A2) desat20 = (200.78, 193.78, 161.78) ~ (201, 194, 162). On original frames, control = original frames.
- (B) green: the lab's `vis_green` transform (`work/r2/tests/testsets.py`; per-frame channel mean mu, out = (0.75 mu_R + 0.9 d_B, 1.05 mu_G + 0.9 d_R, 0.6 mu_B + 0.9 d_G), d = x - mu; copied verbatim). It has no fixed offset: the offset depends on the frame mean. Computed in float, then rounded and clipped to uint8. **Clipping: 198 128 of 23 920 640 pixels (0.83 %) have >= 1 channel clipped; 224 246 channel values (109 984 below 0, 114 262 above 255); worst frame 5.36 %.** Saturated yellow (235,200,40) flowers implanted AFTER recolouring. Control = recoloured frames, no flowers. Example frame means: f0100 (150,146,131) -> (113,153,79).

**Sanity:** control on original frames = organiser_runs/round_3 on 73/73 frames (|diff| <= 1e-6); triple 31 AP missed, 17 AT missed, 47 answers on no box, identical to the first run.

## Reading

1. Desaturating to 40 % chroma (209,195,131) does not remove the effect: at n = 10, 70 % of flowers are answered (median log-odds 5.2), answers on no box go from 47 to 93 (+46); at n = 100, AP missed is 83 vs 31 (+52) and AT missed 30 vs 17 (+13).
2. At 20 % chroma (201,194,162) the flowers are mostly ignored (14 % answered at n = 10, FA -2). At n = 100 there is still a smaller cost: AP missed +13, AT +7, small AP missed +4.
3. Whether a desaturated flower is answered depends on its size, i.e. the frame scale. At 40 %: 41 % / 29 % / 99 % / 100 % answered for AT < 13 / 13-22 / 22-35 / > 35 px. At 20 %: 0 / 0 / 12 / 37 %. So the 2-4 px flowers that 4:2:0 would wash out most are the ones not answered.
4. Green background (B) makes it slightly worse than January. Recolouring alone costs little (control 33 / 19 / 53 vs 31 / 17 / 47). On top of that, n = 10 yellow: 97 % answered and FA +76 (vs +52 in January). n = 100: AP +79, AT +60, 4 frames with no answer, all 41 small AP missed.
5. B by scale (n = 10): 84 / 95 / 100 / 100 % answered. Unlike desaturated flowers, saturated yellow on green is answered even in small-scale frames.
6. Bound: the result from the first run holds for plausible May backgrounds. It weakens, but does not vanish, if the camera delivers small flowers at about 40 % chroma, and it largely disappears only at about 20 % chroma (except the residual n = 100 cost).

## Controls on the 73 frames

| control | split | frames | AP boxes | AP missed | AT boxes | AT missed | answers on no box | frames with no answer | small AP (half<6) | small AP missed |
|---|---|---|---|---|---|---|---|---|---|---|
| control | all | 73 | 124 | 31 | 470 | 17 | 47 | 0 | 41 | 14 |
| control | morning | 25 | 16 | 7 | 186 | 12 | 18 | 0 | 1 | 1 |
| control | noon | 28 | 70 | 16 | 170 | 2 | 6 | 0 | 29 | 11 |
| control | afternoon | 20 | 38 | 8 | 114 | 3 | 23 | 0 | 11 | 2 |
| green | all | 73 | 124 | 33 | 470 | 19 | 53 | 0 | 41 | 15 |
| green | morning | 25 | 16 | 8 | 186 | 14 | 22 | 0 | 1 | 1 |
| green | noon | 28 | 70 | 14 | 170 | 2 | 8 | 0 | 29 | 11 |
| green | afternoon | 20 | 38 | 11 | 114 | 3 | 23 | 0 | 11 | 3 |

## Split: all (diff vs own control: original frames for desat*, recoloured frames for green)

| condition | flowers placed (req) | flowers answered | share | AP missed (ctrl, diff) | AT missed (ctrl, diff) | FA not on flower (ctrl, diff) | small AP missed (ctrl, diff) | frames no answer (ctrl) |
|---|---|---|---|---|---|---|---|---|
| desat40 10 | 730 (730) | 515 | 0.705 | 22 (31, -9) | 18 (17, +1) | 93 (47, +46) | 13 (14, -1) | 0 (0) |
| desat40 100 | 7300 (7300) | 2 | 0.000 | 83 (31, +52) | 30 (17, +13) | 28 (47, -19) | 31 (14, +17) | 2 (0) |
| desat20 10 | 730 (730) | 103 | 0.141 | 27 (31, -4) | 21 (17, +4) | 45 (47, -2) | 13 (14, -1) | 1 (0) |
| desat20 100 | 7300 (7300) | 1 | 0.000 | 44 (31, +13) | 24 (17, +7) | 36 (47, -11) | 18 (14, +4) | 1 (0) |
| green 10 | 730 (730) | 707 | 0.968 | 29 (33, -4) | 22 (19, +3) | 129 (53, +76) | 15 (15, +0) | 0 (0) |
| green 100 | 7300 (7300) | 2 | 0.000 | 112 (33, +79) | 79 (19, +60) | 22 (53, -31) | 41 (15, +26) | 4 (0) |

## Split: morning (diff vs own control: original frames for desat*, recoloured frames for green)

| condition | flowers placed (req) | flowers answered | share | AP missed (ctrl, diff) | AT missed (ctrl, diff) | FA not on flower (ctrl, diff) | small AP missed (ctrl, diff) | frames no answer (ctrl) |
|---|---|---|---|---|---|---|---|---|
| desat40 10 | 250 (250) | 150 | 0.600 | 6 (7, -1) | 13 (12, +1) | 29 (18, +11) | 1 (1, +0) | 0 (0) |
| desat40 100 | 2500 (2500) | 1 | 0.000 | 10 (7, +3) | 15 (12, +3) | 11 (18, -7) | 1 (1, +0) | 0 (0) |
| desat20 10 | 250 (250) | 16 | 0.064 | 6 (7, -1) | 12 (12, +0) | 17 (18, -1) | 1 (1, +0) | 0 (0) |
| desat20 100 | 2500 (2500) | 0 | 0.000 | 9 (7, +2) | 13 (12, +1) | 16 (18, -2) | 1 (1, +0) | 0 (0) |
| green 10 | 250 (250) | 233 | 0.932 | 9 (8, +1) | 17 (14, +3) | 47 (22, +25) | 1 (1, +0) | 0 (0) |
| green 100 | 2500 (2500) | 0 | 0.000 | 12 (8, +4) | 37 (14, +23) | 13 (22, -9) | 1 (1, +0) | 0 (0) |

## Split: noon (diff vs own control: original frames for desat*, recoloured frames for green)

| condition | flowers placed (req) | flowers answered | share | AP missed (ctrl, diff) | AT missed (ctrl, diff) | FA not on flower (ctrl, diff) | small AP missed (ctrl, diff) | frames no answer (ctrl) |
|---|---|---|---|---|---|---|---|---|
| desat40 10 | 280 (280) | 193 | 0.689 | 14 (16, -2) | 2 (2, +0) | 33 (6, +27) | 11 (11, +0) | 0 (0) |
| desat40 100 | 2800 (2800) | 0 | 0.000 | 45 (16, +29) | 2 (2, +0) | 5 (6, -1) | 22 (11, +11) | 0 (0) |
| desat20 10 | 280 (280) | 9 | 0.032 | 16 (16, +0) | 2 (2, +0) | 7 (6, +1) | 11 (11, +0) | 0 (0) |
| desat20 100 | 2800 (2800) | 0 | 0.000 | 21 (16, +5) | 2 (2, +0) | 6 (6, +0) | 12 (11, +1) | 0 (0) |
| green 10 | 280 (280) | 274 | 0.979 | 15 (14, +1) | 2 (2, +0) | 47 (8, +39) | 12 (11, +1) | 0 (0) |
| green 100 | 2800 (2800) | 1 | 0.000 | 65 (14, +51) | 5 (2, +3) | 6 (8, -2) | 29 (11, +18) | 1 (0) |

## Split: afternoon (diff vs own control: original frames for desat*, recoloured frames for green)

| condition | flowers placed (req) | flowers answered | share | AP missed (ctrl, diff) | AT missed (ctrl, diff) | FA not on flower (ctrl, diff) | small AP missed (ctrl, diff) | frames no answer (ctrl) |
|---|---|---|---|---|---|---|---|---|
| desat40 10 | 200 (200) | 172 | 0.860 | 2 (8, -6) | 3 (3, +0) | 31 (23, +8) | 1 (2, -1) | 0 (0) |
| desat40 100 | 2000 (2000) | 1 | 0.001 | 28 (8, +20) | 13 (3, +10) | 12 (23, -11) | 8 (2, +6) | 2 (0) |
| desat20 10 | 200 (200) | 78 | 0.390 | 5 (8, -3) | 7 (3, +4) | 21 (23, -2) | 1 (2, -1) | 1 (0) |
| desat20 100 | 2000 (2000) | 1 | 0.001 | 14 (8, +6) | 9 (3, +6) | 14 (23, -9) | 5 (2, +3) | 1 (0) |
| green 10 | 200 (200) | 200 | 1.000 | 5 (11, -6) | 3 (3, +0) | 35 (23, +12) | 2 (3, -1) | 0 (0) |
| green 100 | 2000 (2000) | 1 | 0.001 | 35 (11, +24) | 37 (3, +34) | 3 (23, -20) | 11 (3, +8) | 3 (0) |

## Best returned row (log-odds) within r+2 px of each flower ("none" = no returned row there)

| condition | split | flowers | q50 | q90 | q99 | share >= 0 | share >= -1 | share >= -2 | share no row |
|---|---|---|---|---|---|---|---|---|---|
| desat40 10 | all | 730 | 5.17 | 15.09 | 21.05 | 0.705 | 0.736 | 0.756 | 0.044 |
| desat40 10 | morning | 250 | 2.38 | 10.92 | 20.98 | 0.600 | 0.628 | 0.652 | 0.072 |
| desat40 10 | noon | 280 | 7.07 | 15.26 | 20.94 | 0.689 | 0.700 | 0.707 | 0.050 |
| desat40 10 | afternoon | 200 | 8.14 | 16.08 | 21.74 | 0.860 | 0.920 | 0.955 | 0.000 |
| desat40 100 | all | 7300 | -14.42 | -4.91 | -2.60 | 0.000 | 0.001 | 0.004 | 0.495 |
| desat40 100 | morning | 2500 | -11.29 | -4.92 | -2.54 | 0.000 | 0.001 | 0.004 | 0.426 |
| desat40 100 | noon | 2800 | none | -4.93 | -2.87 | 0.000 | 0.000 | 0.001 | 0.554 |
| desat40 100 | afternoon | 2000 | -14.84 | -4.85 | -2.48 | 0.001 | 0.002 | 0.006 | 0.499 |
| desat20 10 | all | 730 | -7.70 | 2.49 | 12.20 | 0.141 | 0.173 | 0.200 | 0.404 |
| desat20 10 | morning | 250 | none | -1.89 | 6.31 | 0.064 | 0.080 | 0.104 | 0.584 |
| desat20 10 | noon | 280 | none | -2.12 | 4.04 | 0.032 | 0.071 | 0.096 | 0.500 |
| desat20 10 | afternoon | 200 | -2.72 | 7.84 | 13.76 | 0.390 | 0.430 | 0.465 | 0.045 |
| desat20 100 | all | 7300 | none | -5.15 | -3.01 | 0.000 | 0.001 | 0.002 | 0.583 |
| desat20 100 | morning | 2500 | none | -5.41 | -3.05 | 0.000 | 0.001 | 0.002 | 0.650 |
| desat20 100 | noon | 2800 | none | -5.25 | -3.33 | 0.000 | 0.001 | 0.002 | 0.670 |
| desat20 100 | afternoon | 2000 | -7.81 | -4.75 | -2.64 | 0.001 | 0.001 | 0.003 | 0.376 |
| green 10 | all | 730 | 13.52 | 21.07 | 25.39 | 0.968 | 0.977 | 0.984 | 0.001 |
| green 10 | morning | 250 | 11.72 | 21.13 | 24.52 | 0.932 | 0.948 | 0.960 | 0.004 |
| green 10 | noon | 280 | 16.40 | 21.39 | 27.46 | 0.979 | 0.986 | 0.993 | 0.000 |
| green 10 | afternoon | 200 | 12.58 | 19.77 | 21.89 | 1.000 | 1.000 | 1.000 | 0.000 |
| green 100 | all | 7300 | none | -5.56 | -3.04 | 0.000 | 0.001 | 0.004 | 0.665 |
| green 100 | morning | 2500 | none | -5.45 | -2.39 | 0.000 | 0.002 | 0.007 | 0.631 |
| green 100 | noon | 2800 | none | -5.54 | -3.16 | 0.000 | 0.000 | 0.004 | 0.729 |
| green 100 | afternoon | 2000 | none | -5.68 | -3.80 | 0.001 | 0.001 | 0.002 | 0.618 |

## Best returned row (log-odds) on boxed AP mines with half-size < 6 px

| condition | split | boxes | q50 | q90 | q99 | share >= 0 | share >= -1 | share >= -2 | share no row |
|---|---|---|---|---|---|---|---|---|---|
| control 0 | all | 41 | 1.84 | 7.01 | 11.84 | 0.659 | 0.805 | 0.878 | 0.000 |
| control 0 | morning | 1 | -1.99 | -1.99 | -1.99 | 0.000 | 0.000 | 1.000 | 0.000 |
| control 0 | noon | 29 | 0.84 | 7.77 | 11.84 | 0.621 | 0.793 | 0.862 | 0.000 |
| control 0 | afternoon | 11 | 2.87 | 4.65 | 10.77 | 0.818 | 0.909 | 0.909 | 0.000 |
| desat40 10 | all | 41 | 1.18 | 6.81 | 11.78 | 0.683 | 0.780 | 0.878 | 0.000 |
| desat40 10 | morning | 1 | -2.06 | -2.06 | -2.06 | 0.000 | 0.000 | 0.000 | 0.000 |
| desat40 10 | noon | 29 | 0.39 | 6.49 | 11.78 | 0.621 | 0.759 | 0.897 | 0.000 |
| desat40 10 | afternoon | 11 | 3.41 | 7.46 | 9.65 | 0.909 | 0.909 | 0.909 | 0.000 |
| desat40 100 | all | 41 | -2.48 | 0.88 | 5.26 | 0.244 | 0.317 | 0.439 | 0.098 |
| desat40 100 | morning | 1 | -2.51 | -2.51 | -2.51 | 0.000 | 0.000 | 0.000 | 0.000 |
| desat40 100 | noon | 29 | -2.17 | 3.11 | 5.26 | 0.241 | 0.345 | 0.483 | 0.069 |
| desat40 100 | afternoon | 11 | -4.31 | 0.55 | 0.75 | 0.273 | 0.273 | 0.364 | 0.182 |
| desat20 10 | all | 41 | 1.40 | 6.87 | 11.10 | 0.683 | 0.829 | 0.878 | 0.000 |
| desat20 10 | morning | 1 | -1.96 | -1.96 | -1.96 | 0.000 | 0.000 | 1.000 | 0.000 |
| desat20 10 | noon | 29 | 0.86 | 7.74 | 11.10 | 0.621 | 0.828 | 0.862 | 0.000 |
| desat20 10 | afternoon | 11 | 2.15 | 5.60 | 9.37 | 0.909 | 0.909 | 0.909 | 0.000 |
| desat20 100 | all | 41 | 0.44 | 6.92 | 11.38 | 0.561 | 0.732 | 0.805 | 0.024 |
| desat20 100 | morning | 1 | -1.85 | -1.85 | -1.85 | 0.000 | 0.000 | 1.000 | 0.000 |
| desat20 100 | noon | 29 | 0.78 | 7.27 | 11.38 | 0.586 | 0.828 | 0.862 | 0.000 |
| desat20 100 | afternoon | 11 | 0.35 | 3.50 | 8.81 | 0.545 | 0.545 | 0.636 | 0.091 |
| green 0 | all | 41 | 1.16 | 7.23 | 10.05 | 0.634 | 0.829 | 0.927 | 0.000 |
| green 0 | morning | 1 | -1.82 | -1.82 | -1.82 | 0.000 | 0.000 | 1.000 | 0.000 |
| green 0 | noon | 29 | 0.44 | 7.27 | 10.05 | 0.621 | 0.828 | 0.931 | 0.000 |
| green 0 | afternoon | 11 | 1.99 | 4.28 | 9.33 | 0.727 | 0.909 | 0.909 | 0.000 |
| green 10 | all | 41 | 1.32 | 7.40 | 13.02 | 0.634 | 0.854 | 0.927 | 0.024 |
| green 10 | morning | 1 | -2.28 | -2.28 | -2.28 | 0.000 | 0.000 | 0.000 | 0.000 |
| green 10 | noon | 29 | 0.77 | 8.63 | 13.02 | 0.586 | 0.862 | 0.966 | 0.000 |
| green 10 | afternoon | 11 | 2.85 | 7.25 | 10.10 | 0.818 | 0.909 | 0.909 | 0.091 |
| green 100 | all | 41 | -5.10 | -2.88 | -0.41 | 0.000 | 0.049 | 0.049 | 0.195 |
| green 100 | morning | 1 | none | none | none | 0.000 | 0.000 | 0.000 | 1.000 |
| green 100 | noon | 29 | -4.65 | -2.83 | -0.41 | 0.000 | 0.069 | 0.069 | 0.172 |
| green 100 | afternoon | 11 | -5.38 | -3.30 | -2.30 | 0.000 | 0.000 | 0.000 | 0.182 |

## Share of flowers answered by frame-scale class (n = 10)

| condition | AT <13 | AT 13-22 | AT 22-35 | AT >35 |
|---|---|---|---|---|
| desat40 10 | 29/70 = 0.414 (7 fr) | 69/240 = 0.287 (24 fr) | 207/210 = 0.986 (21 fr) | 210/210 = 1.000 (21 fr) |
| desat20 10 | 0/70 = 0.000 (7 fr) | 0/240 = 0.000 (24 fr) | 25/210 = 0.119 (21 fr) | 78/210 = 0.371 (21 fr) |
| green 10 | 59/70 = 0.843 (7 fr) | 228/240 = 0.950 (24 fr) | 210/210 = 1.000 (21 fr) | 210/210 = 1.000 (21 fr) |