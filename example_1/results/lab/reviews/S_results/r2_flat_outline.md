# r2 flat outline: shape of the image's own bright body under large painted strokes

Script: reviews/S_scripts/r2_flat_outline.py (stroke list, area, H, ring base and target rule copied verbatim from reviews/S_scripts/r2_flat_strokes.py). Data: data/w01..w38 only. Per-stroke values: reviews/S_results/r2_flat_outline.csv (groups T, F, N in that order; F in table-2a order). Run with python3 (without -I; skimage is in user site-packages).

## 1. Count check

Strokes kept (area >= 0.1 mm2, ring >= 10 px): 783. Area >= 1.5 mm2: 181; in target T = 26; outside = 155 (F, H < 0.8: 25; N, H >= 0.8: 130). Expected 181: 26 / 155 (25 / 130): reproduced.

## 2. Definitions as implemented

- g = ln(raw+1) unsmoothed; base = median of Gaussian(sigma 1)-smoothed g on the H ring (as in H); H as in r2_flat_strokes.
- window = stroke bbox padded by round(1.5 mm / pixel size) px, clipped to the image; body = 8-connected component of {g >= base + H/2} containing the stroke pixel of maximal g. Solidity = pixel area / pixel area of convex hull image (skimage).
- lobes: h_maxima(h = 0.15 H) of Gaussian(sigma 1)-smoothed g, pixels outside the body set below the body minimum (so the body's highest maximum is always counted), 8-connected components inside the body.
- distance transform computed with the window border treated as background (array zero-padded).
- centre_dip = (max g in body - median g over core) / H, core = EDT >= 0.6 max EDT. rim_fraction = share of body pixels with g >= body 90th percentile that have EDT < 0.5 max EDT.

## 3. Group quartiles and AUC

AUC = P(measure_T > measure_other) + 0.5 P(tie).

| measure | T q25/q50/q75 (n=26) | F q25/q50/q75 (n=25) | N q25/q50/q75 (n=130) | AUC T vs F | AUC T vs F+N |
|---|---|---|---|---|---|
| paint_solidity | 0.80/0.86/0.90 | 0.88/0.93/0.94 | 0.90/0.93/0.95 | 0.27 | 0.22 |
| body_area_mm2 | 0.80/1.00/1.82 | 1.29/1.52/2.63 | 1.54/2.44/3.82 | 0.30 | 0.24 |
| body_touches_window | 0.00/0.00/0.00 | 0.00/0.00/0.00 | 0.00/0.00/0.00 | 0.46 | 0.46 |
| body_solidity | 0.65/0.76/0.82 | 0.69/0.88/0.95 | 0.86/0.94/0.96 | 0.31 | 0.16 |
| body_over_paint | 0.37/0.50/0.67 | 0.66/0.72/0.81 | 0.72/0.80/0.88 | 0.25 | 0.20 |
| lobes | 1.00/1.00/2.00 | 1.00/1.00/2.00 | 1.00/1.00/1.00 | 0.55 | 0.65 |
| centre_dip | 0.04/0.11/0.16 | 0.10/0.22/0.34 | 0.01/0.09/0.18 | 0.30 | 0.50 |
| rim_fraction | 0.00/0.06/0.15 | 0.12/0.33/0.88 | 0.33/0.67/0.95 | 0.24 | 0.19 |

Bodies touching the window: T 0/26; F 2/25; N 10/130.

## 4. F strokes (numbering #1..#25 as table 2a of r2_flat_strokes.md)

| # | woman | image | (row, col) | area mm2 | H | paint sol | body mm2 | touch | body sol | body/paint | lobes | centre dip | rim frac |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | w03 | MLO prior | (1968, 958) | 2.42 | 0.40 | 0.96 | 4.67 | 1 | 0.60 | 1.93 | 3 | 0.22 | 0.35 |
| 2 | w09 | CC prior | (1099, 284) | 2.29 | 0.55 | 0.92 | 1.27 | 0 | 0.88 | 0.55 | 1 | 0.06 | 0.04 |
| 3 | w09 | MLO prior | (2019, 410) | 2.59 | 0.49 | 0.81 | 1.79 | 0 | 0.70 | 0.69 | 1 | 0.05 | 0.11 |
| 4 | w11 | CC recent | (2866, 953) | 1.53 | 0.76 | 0.97 | 1.12 | 0 | 0.86 | 0.73 | 1 | 0.10 | 0.00 |
| 5 | w14 | CC recent | (1988, 1089) | 1.88 | 0.19 | 0.89 | 1.52 | 0 | 0.56 | 0.81 | 6 | 0.46 | 0.22 |
| 6 | w15 | CC recent | (2140, 2899) | 1.92 | 0.51 | 0.86 | 0.89 | 0 | 0.67 | 0.46 | 1 | 0.26 | 0.00 |
| 7 | w15 | CC recent | (2975, 2804) | 1.89 | 0.44 | 0.78 | 0.24 | 0 | 0.67 | 0.12 | 1 | 0.48 | 0.00 |
| 8 | w15 | CC prior | (3159, 3137) | 3.27 | 0.73 | 0.85 | 2.47 | 0 | 0.69 | 0.75 | 3 | 0.36 | 0.88 |
| 9 | w18 | CC recent | (1307, 2077) | 5.65 | 0.66 | 0.94 | 4.77 | 0 | 0.96 | 0.84 | 1 | 0.19 | 1.00 |
| 10 | w18 | CC prior | (1541, 2903) | 6.97 | 0.52 | 0.88 | 4.71 | 0 | 0.97 | 0.68 | 1 | 0.22 | 1.00 |
| 11 | w19 | CC prior | (1984, 3018) | 3.66 | 0.76 | 0.96 | 2.54 | 0 | 0.96 | 0.69 | 1 | 0.13 | 0.98 |
| 12 | w26 | CC recent | (1333, 1333) | 1.69 | 0.43 | 0.90 | 2.89 | 1 | 0.65 | 1.71 | 3 | 0.30 | 0.33 |
| 13 | w26 | CC recent | (1361, 1306) | 2.88 | 0.37 | 0.84 | 2.63 | 0 | 0.75 | 0.91 | 2 | 0.34 | 0.65 |
| 14 | w26 | MLO prior | (1871, 1765) | 3.54 | 0.29 | 0.88 | 2.33 | 0 | 0.88 | 0.66 | 2 | 0.23 | 0.75 |
| 15 | w26 | MLO prior | (1903, 1775) | 2.31 | 0.28 | 0.92 | 1.35 | 0 | 0.91 | 0.58 | 1 | 0.10 | 0.11 |
| 16 | w27 | CC recent | (969, 2440) | 1.62 | 0.68 | 0.94 | 1.29 | 0 | 0.96 | 0.79 | 1 | 0.00 | 0.26 |
| 17 | w28 | MLO recent | (2844, 682) | 1.76 | 0.74 | 0.96 | 1.22 | 0 | 0.95 | 0.69 | 1 | 0.01 | 0.12 |
| 18 | w28 | MLO prior | (2632, 776) | 1.63 | 0.56 | 0.98 | 1.23 | 0 | 0.97 | 0.76 | 1 | 0.01 | 0.12 |
| 19 | w33 | CC recent | (1647, 2694) | 1.95 | 0.74 | 0.97 | 1.40 | 0 | 0.91 | 0.72 | 1 | 0.42 | 1.00 |
| 20 | w33 | CC prior | (1121, 2817) | 3.08 | 0.70 | 0.94 | 2.74 | 0 | 0.97 | 0.89 | 1 | 0.08 | 0.98 |
| 21 | w33 | CC prior | (1547, 2889) | 1.77 | 0.51 | 0.94 | 1.29 | 0 | 0.93 | 0.73 | 1 | 0.33 | 1.00 |
| 22 | w35 | CC prior | (2584, 3199) | 2.34 | 0.67 | 0.93 | 1.47 | 0 | 0.80 | 0.63 | 1 | 0.16 | 0.32 |
| 23 | w35 | MLO prior | (1804, 3075) | 4.22 | 0.79 | 0.94 | 2.98 | 0 | 0.87 | 0.71 | 3 | 0.36 | 0.74 |
| 24 | w35 | MLO prior | (3482, 3043) | 2.48 | 0.67 | 0.93 | 2.11 | 0 | 0.88 | 0.85 | 1 | 0.30 | 0.19 |
| 25 | w36 | MLO recent | (2473, 443) | 2.22 | 0.72 | 0.85 | 1.42 | 0 | 0.60 | 0.64 | 2 | 0.54 | 0.77 |

## 5. T strokes (order as table 2b of r2_flat_strokes.md)

| # | woman | image | (row, col) | area mm2 | H | paint sol | body mm2 | touch | body sol | body/paint | lobes | centre dip | rim frac |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | w01 | CC recent | (2142, 2951) | 2.58 | 1.06 | 0.84 | 1.04 | 0 | 0.81 | 0.40 | 1 | 0.03 | 0.00 |
| 2 | w01 | MLO recent | (1426, 2727) | 3.40 | 0.57 | 0.78 | 2.12 | 0 | 0.67 | 0.62 | 3 | 0.05 | 0.02 |
| 3 | w03 | CC recent | (1234, 289) | 2.72 | 0.31 | 0.77 | 0.87 | 0 | 0.54 | 0.32 | 2 | 0.24 | 0.16 |
| 4 | w03 | MLO recent | (1823, 1073) | 1.55 | 0.48 | 0.95 | 1.77 | 0 | 0.57 | 1.15 | 1 | 0.19 | 0.24 |
| 5 | w07 | CC recent | (1652, 260) | 3.13 | 0.34 | 0.86 | 0.22 | 0 | 0.94 | 0.07 | 1 | 0.05 | 0.00 |
| 6 | w08 | CC recent | (2795, 1206) | 1.93 | 0.82 | 0.91 | 1.01 | 0 | 0.82 | 0.53 | 1 | 0.11 | 0.05 |
| 7 | w08 | MLO recent | (2623, 1323) | 2.31 | 0.38 | 0.86 | 0.85 | 0 | 0.73 | 0.37 | 2 | 0.04 | 0.00 |
| 8 | w09 | CC recent | (865, 175) | 1.58 | 0.76 | 0.96 | 0.99 | 0 | 0.85 | 0.63 | 1 | 0.01 | 0.05 |
| 9 | w09 | CC recent | (917, 197) | 2.67 | 0.61 | 0.87 | 2.28 | 0 | 0.76 | 0.86 | 2 | 0.02 | 0.15 |
| 10 | w09 | MLO recent | (1994, 419) | 1.59 | 0.75 | 0.86 | 0.78 | 0 | 0.91 | 0.49 | 1 | 0.01 | 0.00 |
| 11 | w09 | MLO recent | (2029, 430) | 2.49 | 0.50 | 0.88 | 1.84 | 0 | 0.78 | 0.74 | 1 | 0.02 | 0.03 |
| 12 | w11 | CC recent | (2512, 831) | 3.63 | 0.26 | 0.66 | 0.71 | 0 | 0.64 | 0.20 | 2 | 0.26 | 0.41 |
| 13 | w15 | CC recent | (1423, 2487) | 3.40 | 0.80 | 0.58 | 0.20 | 0 | 0.82 | 0.06 | 1 | 0.20 | 0.00 |
| 14 | w17 | CC recent | (1686, 1511) | 2.02 | 0.88 | 0.81 | 0.97 | 0 | 0.43 | 0.48 | 3 | 0.17 | 0.09 |
| 15 | w18 | CC recent | (1438, 2048) | 9.82 | 1.13 | 0.81 | 8.08 | 0 | 0.76 | 0.82 | 2 | 0.11 | 0.94 |
| 16 | w18 | MLO recent | (1980, 2207) | 8.68 | 0.97 | 0.80 | 7.79 | 0 | 0.76 | 0.90 | 2 | 0.06 | 0.97 |
| 17 | w23 | CC recent | (1354, 2415) | 4.87 | 1.21 | 0.88 | 3.27 | 0 | 0.74 | 0.67 | 2 | 0.08 | 0.12 |
| 18 | w23 | CC recent | (1366, 2526) | 3.04 | 1.25 | 0.87 | 1.62 | 0 | 0.72 | 0.53 | 2 | 0.11 | 0.36 |
| 19 | w23 | MLO recent | (1768, 2186) | 2.37 | 1.27 | 0.96 | 1.60 | 0 | 0.86 | 0.68 | 1 | 0.11 | 0.27 |
| 20 | w23 | MLO recent | (1772, 2156) | 3.22 | 1.39 | 0.82 | 0.68 | 0 | 0.81 | 0.21 | 1 | 0.02 | 0.00 |
| 21 | w23 | MLO recent | (1840, 2094) | 3.57 | 1.47 | 0.80 | 3.07 | 0 | 0.63 | 0.86 | 7 | 0.11 | 0.08 |
| 22 | w23 | MLO recent | (1831, 2116) | 1.79 | 1.23 | 0.95 | 0.68 | 0 | 0.82 | 0.38 | 1 | 0.14 | 0.00 |
| 23 | w23 | MLO recent | (1890, 2105) | 1.55 | 0.48 | 0.93 | 0.61 | 0 | 0.51 | 0.39 | 4 | 0.74 | 0.00 |
| 24 | w25 | CC recent | (2343, 1119) | 3.04 | 1.07 | 0.57 | 0.92 | 0 | 0.82 | 0.30 | 1 | 0.11 | 0.00 |
| 25 | w28 | CC recent | (2148, 593) | 1.85 | 1.11 | 0.90 | 0.85 | 0 | 0.85 | 0.46 | 1 | 0.05 | 0.11 |
| 26 | w28 | MLO recent | (2236, 843) | 1.97 | 0.46 | 0.84 | 1.00 | 0 | 0.62 | 0.51 | 1 | 0.17 | 0.10 |

## 6. Deviations / failures

- Bodies touching the window border (area then truncated by the window): 12/181.
- Windows clipped by the image edge: 0.
- Strokes with no body (max g in stroke below base + H/2): 0.
- Bodies with lobes = 0: 0.
