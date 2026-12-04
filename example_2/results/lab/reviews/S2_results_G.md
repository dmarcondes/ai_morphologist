# S2-G: "absorptance law" test (dark & warm = body, dark & cool = clutter)

Shift: S2-C stored frame shift, set to 0 for 23/217 frames where it was on the +-8 border; the same shift used for boxes and background. tau, z1, z2, normalisation as in reviews/S2_C_compute.py (normalisation recomputed per frame, own random draw). L = CIELAB L* of rgb. dL, dLb = mean L on disc r minus mean L on annulus 1.5r..2.5r; boxes r = sqrt(h*w)/2. "Near a box" = inside the box dilated by 1.5 x max(h,w) on each side. warm: z >= 1.5, cold: z <= -1.5.

## 1. Background Spearman(L, tau), per frame (pixels not near boxes, 20,000 per frame)

| session | sigma | frames | median | q1 | q3 | share > 0 |
|---|---|---|---|---|---|---|
| morning | 2 | 75 | +0.352 | +0.249 | +0.432 | 100% |
| morning | 4 | 75 | +0.372 | +0.262 | +0.460 | 100% |
| noon | 2 | 83 | -0.000 | -0.095 | +0.103 | 49% |
| noon | 4 | 83 | -0.017 | -0.138 | +0.142 | 41% |
| afternoon | 2 | 59 | +0.065 | -0.017 | +0.209 | 73% |
| afternoon | 4 | 59 | +0.001 | -0.101 | +0.175 | 51% |

Positive = brighter pixels are warmer (the canopy side of the hypothesis predicts positive).

## 2. Background compact visible anomalies (|dLb| > frame P95 for that r; 3000 centres/frame/r), shares within visible sign

Thermal class from zb (z1-type). n = anomalies (about 150 per frame and r).

| session | r | dark n | dark: warm | neutral | cold | bright n | bright: warm | neutral | cold |
|---|---|---|---|---|---|---|---|---|---|
| morning | 3 | 5138 | 10% | 68% | 22% | 6112 | 25% | 63% | 11% |
| morning | 5 | 4830 | 5% | 67% | 28% | 6420 | 38% | 56% | 5% |
| morning | 8 | 4899 | 2% | 66% | 32% | 6351 | 46% | 53% | 1% |
| morning | 12 | 5328 | 1% | 64% | 35% | 5922 | 48% | 52% | 1% |
| morning | all | 20195 | 5% | 66% | 29% | 24805 | 39% | 56% | 5% |
| noon | 3 | 7157 | 12% | 71% | 17% | 5293 | 12% | 71% | 17% |
| noon | 5 | 7135 | 13% | 71% | 16% | 5315 | 12% | 75% | 13% |
| noon | 8 | 7192 | 13% | 74% | 12% | 5258 | 9% | 81% | 10% |
| noon | 12 | 7440 | 15% | 76% | 9% | 5010 | 8% | 83% | 9% |
| noon | all | 28924 | 13% | 73% | 13% | 20876 | 10% | 77% | 12% |
| afternoon | 3 | 4943 | 7% | 72% | 21% | 3907 | 21% | 67% | 11% |
| afternoon | 5 | 4961 | 5% | 72% | 23% | 3889 | 28% | 67% | 5% |
| afternoon | 8 | 4990 | 4% | 73% | 23% | 3860 | 27% | 70% | 3% |
| afternoon | 12 | 5096 | 4% | 75% | 21% | 3754 | 25% | 73% | 2% |
| afternoon | all | 19990 | 5% | 73% | 22% | 15410 | 25% | 69% | 5% |

Same with z2-type thermal class (disc 2r vs 2.6r..4r):

| session | r | dark n | dark: warm | neutral | cold | bright n | bright: warm | neutral | cold |
|---|---|---|---|---|---|---|---|---|---|
| morning | 3 | 5138 | 9% | 75% | 15% | 6112 | 23% | 71% | 6% |
| morning | 5 | 4830 | 5% | 81% | 14% | 6420 | 28% | 70% | 2% |
| morning | 8 | 4899 | 4% | 84% | 12% | 6351 | 27% | 72% | 1% |
| morning | 12 | 5328 | 3% | 84% | 13% | 5922 | 23% | 75% | 1% |
| noon | 3 | 7157 | 11% | 75% | 14% | 5293 | 11% | 76% | 13% |
| noon | 5 | 7135 | 11% | 80% | 9% | 5315 | 9% | 81% | 10% |
| noon | 8 | 7192 | 12% | 79% | 9% | 5258 | 7% | 84% | 8% |
| noon | 12 | 7440 | 12% | 79% | 8% | 5010 | 4% | 90% | 6% |
| afternoon | 3 | 4943 | 7% | 77% | 16% | 3907 | 19% | 75% | 6% |
| afternoon | 5 | 4961 | 6% | 79% | 15% | 3889 | 19% | 77% | 4% |
| afternoon | 8 | 4990 | 6% | 82% | 12% | 3860 | 15% | 81% | 4% |
| afternoon | 12 | 5096 | 6% | 80% | 14% | 3754 | 12% | 84% | 4% |

## 3. Mines (boxes): same 2x3 table


### thermal class from z1, restricted to |dL| > frame/r-class P95 (like-for-like)

| session | class | dark n | dark: warm | neutral | cold | bright n | bright: warm | neutral | cold |
|---|---|---|---|---|---|---|---|---|---|
| morning | ap_plastic | 15 | 0% | 33% | 67% | 0 | - | - | - |
| morning | ap_metal | 1 | 100% | 0% | 0% | 0 | - | - | - |
| morning | at_plastic | 86 | 85% | 15% | 0% | 46 | 100% | 0% | 0% |
| morning | at_metal | 4 | 0% | 100% | 0% | 0 | - | - | - |
| morning | all | 106 | 70% | 21% | 9% | 46 | 100% | 0% | 0% |
| noon | ap_plastic | 16 | 75% | 12% | 12% | 46 | 48% | 35% | 17% |
| noon | ap_metal | 0 | - | - | - | 31 | 19% | 55% | 26% |
| noon | at_plastic | 24 | 75% | 25% | 0% | 232 | 14% | 42% | 44% |
| noon | at_metal | 0 | - | - | - | 6 | 33% | 33% | 33% |
| noon | all | 40 | 75% | 20% | 5% | 315 | 20% | 42% | 38% |
| afternoon | ap_plastic | 14 | 0% | 64% | 36% | 13 | 62% | 38% | 0% |
| afternoon | ap_metal | 4 | 100% | 0% | 0% | 16 | 12% | 88% | 0% |
| afternoon | at_plastic | 8 | 100% | 0% | 0% | 171 | 78% | 19% | 2% |
| afternoon | at_metal | 0 | - | - | - | 8 | 75% | 25% | 0% |
| afternoon | all | 26 | 46% | 35% | 19% | 208 | 72% | 26% | 2% |

### thermal class from z1, unrestricted

| session | class | dark n | dark: warm | neutral | cold | bright n | bright: warm | neutral | cold |
|---|---|---|---|---|---|---|---|---|---|
| morning | ap_plastic | 17 | 6% | 35% | 59% | 8 | 50% | 12% | 38% |
| morning | ap_metal | 6 | 83% | 17% | 0% | 16 | 81% | 12% | 6% |
| morning | at_plastic | 207 | 91% | 8% | 1% | 273 | 100% | 0% | 0% |
| morning | at_metal | 96 | 70% | 30% | 0% | 3 | 33% | 67% | 0% |
| morning | all | 326 | 80% | 16% | 4% | 300 | 97% | 2% | 1% |
| noon | ap_plastic | 46 | 78% | 15% | 7% | 122 | 62% | 24% | 14% |
| noon | ap_metal | 11 | 0% | 18% | 82% | 44 | 14% | 57% | 30% |
| noon | at_plastic | 150 | 78% | 21% | 1% | 275 | 21% | 40% | 39% |
| noon | at_metal | 5 | 60% | 40% | 0% | 53 | 23% | 23% | 55% |
| noon | all | 212 | 74% | 20% | 6% | 494 | 31% | 36% | 33% |
| afternoon | ap_plastic | 49 | 33% | 53% | 14% | 34 | 53% | 44% | 3% |
| afternoon | ap_metal | 22 | 73% | 27% | 0% | 24 | 21% | 75% | 4% |
| afternoon | at_plastic | 69 | 91% | 6% | 3% | 206 | 80% | 17% | 3% |
| afternoon | at_metal | 9 | 78% | 22% | 0% | 18 | 78% | 22% | 0% |
| afternoon | all | 149 | 68% | 26% | 6% | 282 | 71% | 26% | 3% |

### thermal class from z2, restricted to |dL| > frame/r-class P95 (like-for-like)

| session | class | dark n | dark: warm | neutral | cold | bright n | bright: warm | neutral | cold |
|---|---|---|---|---|---|---|---|---|---|
| morning | ap_plastic | 15 | 0% | 100% | 0% | 0 | - | - | - |
| morning | ap_metal | 1 | 100% | 0% | 0% | 0 | - | - | - |
| morning | at_plastic | 86 | 52% | 48% | 0% | 46 | 100% | 0% | 0% |
| morning | at_metal | 4 | 0% | 75% | 25% | 0 | - | - | - |
| morning | all | 106 | 43% | 56% | 1% | 46 | 100% | 0% | 0% |
| noon | ap_plastic | 16 | 38% | 62% | 0% | 46 | 30% | 65% | 4% |
| noon | ap_metal | 0 | - | - | - | 31 | 16% | 65% | 19% |
| noon | at_plastic | 24 | 38% | 58% | 4% | 232 | 7% | 90% | 3% |
| noon | at_metal | 0 | - | - | - | 6 | 0% | 83% | 17% |
| noon | all | 40 | 38% | 60% | 2% | 315 | 11% | 83% | 5% |
| afternoon | ap_plastic | 14 | 0% | 79% | 21% | 13 | 8% | 92% | 0% |
| afternoon | ap_metal | 4 | 100% | 0% | 0% | 16 | 6% | 94% | 0% |
| afternoon | at_plastic | 8 | 100% | 0% | 0% | 171 | 75% | 25% | 1% |
| afternoon | at_metal | 0 | - | - | - | 8 | 62% | 38% | 0% |
| afternoon | all | 26 | 46% | 42% | 12% | 208 | 65% | 35% | 0% |

### thermal class from z2, unrestricted

| session | class | dark n | dark: warm | neutral | cold | bright n | bright: warm | neutral | cold |
|---|---|---|---|---|---|---|---|---|---|
| morning | ap_plastic | 17 | 6% | 94% | 0% | 8 | 38% | 62% | 0% |
| morning | ap_metal | 6 | 83% | 17% | 0% | 16 | 31% | 69% | 0% |
| morning | at_plastic | 207 | 76% | 24% | 0% | 273 | 91% | 9% | 0% |
| morning | at_metal | 96 | 47% | 51% | 2% | 3 | 33% | 67% | 0% |
| morning | all | 326 | 64% | 36% | 1% | 300 | 86% | 14% | 0% |
| noon | ap_plastic | 46 | 50% | 46% | 4% | 122 | 30% | 65% | 5% |
| noon | ap_metal | 11 | 0% | 0% | 100% | 44 | 11% | 52% | 36% |
| noon | at_plastic | 150 | 59% | 37% | 4% | 275 | 11% | 86% | 4% |
| noon | at_metal | 5 | 0% | 100% | 0% | 53 | 2% | 77% | 21% |
| noon | all | 212 | 53% | 38% | 9% | 494 | 15% | 77% | 9% |
| afternoon | ap_plastic | 49 | 33% | 59% | 8% | 34 | 12% | 85% | 3% |
| afternoon | ap_metal | 22 | 64% | 36% | 0% | 24 | 8% | 92% | 0% |
| afternoon | at_plastic | 69 | 96% | 4% | 0% | 206 | 74% | 25% | 1% |
| afternoon | at_metal | 9 | 89% | 11% | 0% | 18 | 39% | 61% | 0% |
| afternoon | all | 149 | 70% | 28% | 3% | 282 | 59% | 40% | 1% |

Share of boxes passing the P95 |dL| cut, by session: morning 24% (n=626), noon 50% (n=706), afternoon 54% (n=431)

### by physical mine (site), unrestricted, z1 (counts dark-warm/dark-neutral/dark-cold | bright-warm/neutral/cold); median dL, z1, z2

| site | class | n | restricted n | dark W/N/C | bright W/N/C | med dL | med z1 | med z2 |
|---|---|---|---|---|---|---|---|---|
| morning:0 | at_plastic | 36 | 27 | 0/0/0 | 36/0/0 | +16.1 | +19.01 | +3.72 |
| morning:1 | at_plastic | 45 | 1 | 0/0/0 | 45/0/0 | +8.6 | +17.56 | +5.37 |
| morning:2 | at_plastic | 44 | 4 | 0/0/0 | 44/0/0 | +8.7 | +8.95 | +2.27 |
| morning:3 | at_plastic | 51 | 3 | 0/0/0 | 51/0/0 | +7.6 | +10.72 | +2.56 |
| morning:4 | at_plastic | 46 | 0 | 33/0/0 | 13/0/0 | -2.4 | +6.29 | +3.48 |
| morning:5 | at_plastic | 44 | 3 | 44/0/0 | 0/0/0 | -6.3 | +16.00 | +4.89 |
| morning:6 | at_plastic | 45 | 40 | 43/1/0 | 1/0/0 | -15.3 | +9.14 | +3.79 |
| morning:7 | at_plastic | 45 | 40 | 30/15/0 | 0/0/0 | -16.4 | +2.70 | -0.22 |
| morning:8 | at_plastic | 51 | 2 | 31/0/1 | 19/0/0 | -0.5 | +9.98 | +4.77 |
| morning:9 | at_plastic | 51 | 2 | 1/0/0 | 50/0/0 | +5.0 | +8.25 | +2.09 |
| morning:10 | at_metal | 50 | 3 | 22/27/0 | 0/1/0 | -11.3 | +0.86 | -0.11 |
| morning:11 | at_metal | 48 | 2 | 45/1/0 | 2/0/0 | -4.1 | +9.12 | +4.49 |
| morning:12 | ap_plastic | 15 | 15 | 0/5/10 | 0/0/0 | -23.8 | -1.84 | -0.74 |
| morning:13 | at_plastic | 2 | 2 | 0/0/0 | 2/0/0 | +28.0 | +19.87 | +7.34 |
| morning:14 | at_plastic | 1 | 0 | 0/0/1 | 0/0/0 | -10.1 | -3.66 | +0.62 |
| morning:15 | at_plastic | 3 | 1 | 0/0/0 | 2/1/0 | +13.4 | +6.44 | +1.24 |
| morning:16 | ap_metal | 4 | 1 | 4/0/0 | 0/0/0 | -4.8 | +31.22 | +7.16 |
| morning:17 | ap_plastic | 1 | 0 | 0/1/0 | 0/0/0 | -11.0 | +0.55 | +1.50 |
| morning:18 | ap_metal | 9 | 0 | 0/0/0 | 2/3/4 | +6.3 | -0.71 | +0.50 |
| morning:19 | at_plastic | 1 | 0 | 0/1/0 | 0/0/0 | -14.1 | +1.19 | +1.58 |
| morning:20 | at_plastic | 1 | 0 | 0/0/0 | 1/0/0 | +2.0 | +3.04 | +0.85 |
| morning:21 | ap_metal | 6 | 0 | 0/0/0 | 6/0/0 | +8.1 | +4.94 | +0.85 |
| morning:22 | ap_metal | 3 | 0 | 1/0/0 | 2/0/0 | +2.2 | +37.38 | +4.78 |
| morning:23 | at_metal | 1 | 1 | 0/1/0 | 0/0/0 | -12.3 | +1.38 | -2.87 |
| noon:0 | ap_metal | 27 | 23 | 0/0/0 | 5/15/7 | +8.6 | +0.02 | +0.60 |
| noon:1 | ap_plastic | 39 | 10 | 0/0/0 | 30/6/3 | +3.8 | +5.29 | +0.91 |
| noon:2 | ap_plastic | 30 | 16 | 21/4/3 | 1/0/1 | -6.6 | +6.88 | +1.34 |
| noon:3 | ap_plastic | 39 | 23 | 1/0/0 | 19/14/5 | +5.5 | +1.57 | +0.79 |
| noon:4 | ap_plastic | 39 | 5 | 13/1/0 | 19/1/5 | +1.5 | +7.22 | +1.60 |
| noon:5 | at_plastic | 36 | 36 | 0/0/0 | 1/20/15 | +11.2 | -1.21 | -0.61 |
| noon:6 | at_plastic | 41 | 41 | 0/0/0 | 0/9/32 | +17.5 | -3.02 | +0.55 |
| noon:7 | at_metal | 50 | 4 | 3/3/0 | 25/19/0 | +1.8 | +1.60 | +0.33 |
| noon:8 | at_plastic | 47 | 47 | 0/0/0 | 0/19/28 | +9.1 | -1.62 | -0.57 |
| noon:9 | at_plastic | 42 | 6 | 3/31/0 | 2/6/0 | -2.7 | +0.71 | -0.54 |
| noon:10 | at_plastic | 41 | 11 | 36/0/1 | 4/0/0 | -3.5 | +7.49 | +2.37 |
| noon:11 | at_plastic | 39 | 37 | 0/0/0 | 0/37/2 | +9.6 | -0.40 | -0.56 |
| noon:12 | at_plastic | 37 | 2 | 35/0/0 | 2/0/0 | -2.7 | +6.60 | +3.01 |
| noon:13 | at_plastic | 41 | 4 | 40/0/0 | 1/0/0 | -3.0 | +7.93 | +2.06 |
| noon:14 | at_plastic | 36 | 30 | 1/0/0 | 35/0/0 | +7.0 | +5.42 | +1.52 |
| noon:15 | ap_metal | 27 | 6 | 0/2/9 | 0/10/6 | +1.4 | -1.62 | -2.75 |
| noon:16 | at_plastic | 30 | 29 | 0/0/0 | 0/7/23 | +8.6 | -2.68 | -0.28 |
| noon:17 | at_metal | 30 | 3 | 0/0/0 | 0/0/30 | +2.5 | -4.12 | -1.19 |
| noon:18 | ap_plastic | 2 | 0 | 0/0/0 | 0/2/0 | +2.1 | +0.66 | -1.99 |
| noon:19 | at_plastic | 1 | 0 | 1/0/0 | 0/0/0 | -2.7 | +11.18 | +4.99 |
| noon:20 | ap_metal | 2 | 2 | 0/0/0 | 1/1/0 | +14.7 | +6.33 | -0.84 |
| afternoon:0 | ap_plastic | 13 | 8 | 0/9/2 | 1/1/0 | -6.6 | -0.42 | -0.64 |
| afternoon:1 | ap_plastic | 11 | 1 | 0/6/1 | 2/1/1 | -2.2 | -0.57 | +0.34 |
| afternoon:2 | ap_plastic | 20 | 9 | 0/0/0 | 5/15/0 | +5.0 | +0.89 | -0.53 |
| afternoon:3 | at_plastic | 14 | 0 | 12/1/0 | 1/0/0 | -1.6 | +5.64 | +3.98 |
| afternoon:4 | at_plastic | 21 | 21 | 0/0/0 | 1/19/1 | +11.2 | -0.32 | -0.26 |
| afternoon:5 | at_plastic | 20 | 0 | 5/0/0 | 14/1/0 | +0.8 | +4.55 | +2.98 |
| afternoon:6 | at_plastic | 20 | 0 | 16/0/0 | 3/0/1 | -2.0 | +4.05 | +4.22 |
| afternoon:7 | at_plastic | 22 | 22 | 0/0/0 | 20/1/1 | +16.7 | +8.80 | +4.02 |
| afternoon:8 | ap_metal | 14 | 1 | 3/7/1 | 3/0/0 | -2.6 | +1.46 | +0.54 |
| afternoon:9 | at_plastic | 28 | 28 | 0/0/0 | 27/1/0 | +10.5 | +12.71 | +6.39 |
| afternoon:10 | at_plastic | 22 | 22 | 0/0/0 | 18/4/0 | +12.3 | +3.43 | +3.69 |
| afternoon:11 | at_plastic | 31 | 29 | 0/0/0 | 27/4/0 | +7.0 | +3.08 | +1.76 |
| afternoon:12 | at_plastic | 30 | 8 | 28/1/1 | 0/0/0 | -4.3 | +7.85 | +4.80 |
| afternoon:13 | at_plastic | 31 | 31 | 0/0/0 | 29/1/1 | +13.1 | +10.21 | +3.74 |
| afternoon:14 | ap_plastic | 29 | 0 | 20/3/1 | 5/0/0 | -1.3 | +4.69 | +3.82 |
| afternoon:15 | at_metal | 32 | 12 | 0/1/0 | 24/6/1 | +4.3 | +2.45 | +0.23 |
| afternoon:16 | ap_metal | 13 | 4 | 13/0/0 | 0/0/0 | -5.5 | +13.86 | +5.87 |
| afternoon:17 | ap_plastic | 13 | 5 | 1/9/2 | 0/1/0 | -5.6 | +0.19 | -0.05 |
| afternoon:18 | ap_plastic | 1 | 1 | 0/0/0 | 0/1/0 | +10.2 | -0.11 | -0.57 |
| afternoon:19 | ap_plastic | 1 | 0 | 0/0/0 | 0/0/1 | +5.2 | -2.41 | -1.12 |
| afternoon:20 | ap_metal | 7 | 6 | 0/1/0 | 0/6/0 | +10.1 | -0.41 | -0.68 |

Boxes with no site: 91

### Spearman across physical mines of a session (one point per site, medians over its boxes; sites with >= 3 boxes)

| session | sites | rho(dL,z1) | p | rho(dL,z2) | p | sites dark&warm (z1>=1.5) | dark&cold | bright&warm | bright&cold |
|---|---|---|---|---|---|---|---|---|---|
| morning | 18 | +0.28 | 0.26 | +0.12 | 0.63 | 7 | 1 | 8 | 0 |
| noon | 18 | -0.68 | 0.00 | -0.47 | 0.05 | 4 | 0 | 5 | 5 |
| afternoon | 19 | +0.23 | 0.35 | +0.05 | 0.85 | 5 | 0 | 7 | 0 |

## 4. Worth in nats: ln[P(cell | mine) / P(cell | background anomaly)]

Mine side = restricted (like-for-like) boxes. Background P is r-matched: mixture over r in {3,5,8,12} of the session's background anomaly distributions, weighted by the mine boxes' r-class counts. Add-0.5 smoothing. "transfer" = P(cell|mine) from the two other sessions (pooled restricted boxes). 153 misses in errors.tsv, 0 not matched to a box.


### thermal class from z1

| session | cell | mines n | P mine | bg n | P bg | ln ratio | ln ratio (transfer) | all boxes n (unrestricted) | misses (all) |
|---|---|---|---|---|---|---|---|---|---|
| morning | dark/warm | 74 | 0.481 | 938 | 0.010 | +3.92 | +2.02 | 261 | 17 |
| morning | dark/neutral | 22 | 0.145 | 13352 | 0.294 | -0.71 | -2.30 | 53 | 26 |
| morning | dark/cold | 10 | 0.068 | 5905 | 0.149 | -0.79 | -2.46 | 12 | 11 |
| morning | bright/warm | 46 | 0.300 | 9769 | 0.251 | +0.18 | +0.36 | 291 | 7 |
| morning | bright/neutral | 0 | 0.003 | 13888 | 0.289 | -4.49 | +0.09 | 5 | 3 |
| morning | bright/cold | 0 | 0.003 | 1148 | 0.007 | -0.81 | +3.38 | 4 | 1 |
| noon | dark/warm | 30 | 0.085 | 3872 | 0.082 | +0.04 | +1.00 | 156 | 7 |
| noon | dark/neutral | 8 | 0.024 | 21168 | 0.436 | -2.91 | -1.68 | 43 | 3 |
| noon | dark/cold | 2 | 0.007 | 3884 | 0.068 | -2.27 | -0.53 | 13 | 4 |
| noon | bright/warm | 62 | 0.175 | 2145 | 0.038 | +1.51 | +2.58 | 152 | 18 |
| noon | bright/neutral | 132 | 0.370 | 16144 | 0.331 | +0.11 | -0.86 | 177 | 15 |
| noon | bright/cold | 121 | 0.339 | 2587 | 0.044 | +2.03 | -1.35 | 165 | 4 |
| afternoon | dark/warm | 12 | 0.053 | 1011 | 0.026 | +0.69 | +2.05 | 102 | 5 |
| afternoon | dark/neutral | 9 | 0.040 | 14628 | 0.415 | -2.34 | -1.94 | 38 | 7 |
| afternoon | dark/cold | 5 | 0.023 | 4351 | 0.124 | -1.68 | -1.62 | 9 | 2 |
| afternoon | bright/warm | 150 | 0.635 | 3917 | 0.114 | +1.72 | +0.62 | 201 | 7 |
| afternoon | bright/neutral | 54 | 0.230 | 10669 | 0.302 | -0.27 | -0.15 | 73 | 14 |
| afternoon | bright/cold | 4 | 0.019 | 824 | 0.018 | +0.04 | +2.57 | 8 | 2 |

Boxes in cells worth > +1 nat / < -1 nat (z1):

| session | worth from | box set | n boxes | in > +1 nat | in < -1 nat | misses in set | misses > +1 | misses < -1 |
|---|---|---|---|---|---|---|---|---|
| morning | own | restricted | 152 | 74 | 0 | 22 | 8 | 0 |
| morning | own | all boxes | 626 | 261 | 5 | 65 | 17 | 3 |
| morning | transfer | restricted | 152 | 74 | 32 | 22 | 8 | 14 |
| morning | transfer | all boxes | 626 | 265 | 65 | 65 | 18 | 37 |
| noon | own | restricted | 355 | 183 | 10 | 20 | 8 | 2 |
| noon | own | all boxes | 706 | 317 | 56 | 51 | 22 | 7 |
| noon | transfer | restricted | 355 | 92 | 129 | 20 | 7 | 3 |
| noon | transfer | all boxes | 706 | 308 | 208 | 51 | 25 | 7 |
| afternoon | own | restricted | 234 | 150 | 14 | 23 | 6 | 3 |
| afternoon | own | all boxes | 431 | 201 | 47 | 37 | 7 | 9 |
| afternoon | transfer | restricted | 234 | 16 | 14 | 23 | 2 | 3 |
| afternoon | transfer | all boxes | 431 | 110 | 47 | 37 | 7 | 9 |

### thermal class from z2

| session | cell | mines n | P mine | bg n | P bg | ln ratio | ln ratio (transfer) | all boxes n (unrestricted) | misses (all) |
|---|---|---|---|---|---|---|---|---|---|
| morning | dark/warm | 46 | 0.300 | 1078 | 0.017 | +2.89 | +1.02 | 208 | 12 |
| morning | dark/neutral | 59 | 0.384 | 16391 | 0.379 | +0.01 | -1.84 | 116 | 40 |
| morning | dark/cold | 1 | 0.010 | 2726 | 0.057 | -1.77 | -2.01 | 2 | 2 |
| morning | bright/warm | 46 | 0.300 | 6326 | 0.139 | +0.77 | +0.73 | 257 | 2 |
| morning | bright/neutral | 0 | 0.003 | 17883 | 0.401 | -4.82 | +0.35 | 43 | 9 |
| morning | bright/cold | 0 | 0.003 | 596 | 0.007 | -0.74 | +1.47 | 0 | 0 |
| noon | dark/warm | 15 | 0.043 | 3373 | 0.071 | -0.49 | +0.75 | 112 | 5 |
| noon | dark/neutral | 24 | 0.068 | 22589 | 0.461 | -1.91 | -0.93 | 81 | 4 |
| noon | dark/cold | 1 | 0.004 | 2962 | 0.054 | -2.56 | -1.54 | 19 | 5 |
| noon | bright/warm | 36 | 0.102 | 1672 | 0.027 | +1.31 | +2.83 | 72 | 14 |
| noon | bright/neutral | 263 | 0.736 | 17276 | 0.355 | +0.73 | -0.64 | 379 | 12 |
| noon | bright/cold | 16 | 0.046 | 1928 | 0.032 | +0.37 | -2.12 | 43 | 11 |
| afternoon | dark/warm | 12 | 0.053 | 1227 | 0.034 | +0.45 | +1.27 | 104 | 7 |
| afternoon | dark/neutral | 11 | 0.049 | 15881 | 0.451 | -2.23 | -1.01 | 41 | 5 |
| afternoon | dark/cold | 3 | 0.015 | 2882 | 0.081 | -1.70 | -2.80 | 4 | 2 |
| afternoon | bright/warm | 135 | 0.572 | 2526 | 0.069 | +2.12 | +0.85 | 166 | 7 |
| afternoon | bright/neutral | 72 | 0.306 | 12171 | 0.346 | -0.12 | +0.40 | 113 | 15 |
| afternoon | bright/cold | 1 | 0.006 | 713 | 0.019 | -1.08 | +0.55 | 3 | 1 |

Boxes in cells worth > +1 nat / < -1 nat (z2):

| session | worth from | box set | n boxes | in > +1 nat | in < -1 nat | misses in set | misses > +1 | misses < -1 |
|---|---|---|---|---|---|---|---|---|
| morning | own | restricted | 152 | 46 | 1 | 22 | 8 | 1 |
| morning | own | all boxes | 626 | 208 | 45 | 65 | 12 | 11 |
| morning | transfer | restricted | 152 | 46 | 60 | 22 | 8 | 14 |
| morning | transfer | all boxes | 626 | 208 | 118 | 65 | 12 | 42 |
| noon | own | restricted | 355 | 36 | 25 | 20 | 6 | 2 |
| noon | own | all boxes | 706 | 72 | 100 | 51 | 14 | 9 |
| noon | transfer | restricted | 355 | 36 | 17 | 20 | 6 | 5 |
| noon | transfer | all boxes | 706 | 72 | 62 | 51 | 14 | 16 |
| afternoon | own | restricted | 234 | 135 | 15 | 23 | 6 | 4 |
| afternoon | own | all boxes | 431 | 166 | 48 | 37 | 7 | 8 |
| afternoon | transfer | restricted | 234 | 12 | 14 | 23 | 1 | 3 |
| afternoon | transfer | all boxes | 431 | 104 | 45 | 37 | 7 | 7 |

## 5. Check by eye and summary

/tmp/S2/G/check_f0107.png (noon): the four dark AT plastic rings (dL -2.6..-3.7) are hot rings (z1 +5.3..+6.6); the black disc at_metal (dL +3.4) has z1 -7.8; at_plastic dL +12.7 has z1 -3.3. Within this noon frame, the labels agree with the law.

Summary. The canopy side holds in the morning (background corr(L,tau) +0.35, positive in 75/75 frames; dark anomalies: 5% warm / 29% cold; bright anomalies: 39% warm) and weakly in the afternoon (corr +0.07 at sigma 2, ~0 at sigma 4; dark anomalies 5% warm / 22% cold). At noon it does not hold (corr ~0, 41-49% positive; dark and bright anomalies are both about 10-13% warm and 12-13% cold).
The body side ("darker = warmer") holds across physical mines only at noon (rho(dL,z1) = -0.68, 18 sites; pale AT plastics noon:5,6,8,11,16 are cold or neutral, and dark ones are warm). In the morning and afternoon almost every mine is warm whatever its lightness (rho +0.28, +0.23, n.s.; bright restricted mines are 100% / 72% warm).
So "dark & warm" is a strong mine cell where the background rarely produces it (morning +3.9 nats own, +2.0 transfer; afternoon +0.7 / +2.05), but it holds only a minority of mines outside the morning (restricted: 74/152 morning, 30/355 noon, 12/234 afternoon), and at noon it is worth ~0 nats own. Most mines are "bright & warm" (worth +0.2 morning, +1.5 noon, +1.7 afternoon), or at noon "bright & cold" (+2.0 own, but -1.35 transfer). Morning dark & warm is dominated by two physical mines: of its 74 restricted boxes, 39 are morning:6 and 28 are morning:7 (3 morning:5, 1 morning:11, 1 morning:16, 2 with no site).
