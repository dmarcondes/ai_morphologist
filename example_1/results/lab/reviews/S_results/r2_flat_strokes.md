# r2 flat strokes: large painted strokes outside target regions with low height H

Script: reviews/S_scripts/r2_flat_strokes.py (computation of A, H, in/out copied verbatim from reviews/P2_height.py; P2_height.py not modified and not run). Data: data/w01..w38 only.

## 1. Reproduction check

All strokes kept by P's rules (area >= 0.1 mm2, ring >= 10 px): 783.

Area >= 1.5 mm2: target strokes (centroid in region_mask) n = 26, median H = 0.814; other strokes n = 155, median H = 1.378. P reports n 26 / 155, medians 0.81 / 1.38.

Other large strokes with H < 0.8: 25 (P: 25); of these on recent images: 11 of 9 women (P: eleven of nine women). Prior-image ones whose recent counterpart has a target region: w03 MLO prior, w09 CC prior, w09 MLO prior, w15 CC prior, w18 CC prior, w19 CC prior, w28 MLO prior.

Full size-class table as P prints it:

| size mm2 | target n | target H q25/50/75 | other n | other H q25/50/75 | AUC P(H_t < H_o) | other n same women | AUC same women |
|---|---|---|---|---|---|---|---|
| 0.1-0.3 | 103 | [0.29 0.37 0.51] | 156 | [0.36 0.5  0.67] | 0.63 | 110 | 0.58 |
| 0.3-0.7 | 77 | [0.4  0.59 0.73] | 153 | [0.4  0.61 0.89] | 0.54 | 99 | 0.48 |
| 0.7-1.5 | 32 | [0.47 0.75 0.93] | 81 | [0.46 0.93 1.24] | 0.64 | 62 | 0.64 |
| 1.5-3.0 | 15 | [0.48 0.75 0.97] | 85 | [0.86 1.34 1.45] | 0.79 | 58 | 0.82 |
| 3.0-99.0 | 11 | [0.69 1.07 1.23] | 70 | [1.22 1.51 1.81] | 0.81 | 32 | 0.78 |
| 1.5-99.0 | 26 | [0.49 0.81 1.12] | 155 | [1.   1.38 1.65] | 0.79 | 90 | 0.79 |

Columns below: Feret L = max Feret diameter, perp W = extent perpendicular to it (pixel-corner convex hull); major/minor = ellipse-moment axis lengths; dist = Euclidean distance from centroid to nearest region_mask pixel of the same image ("-" = no target region in this image; 0 = inside). "counterpart" = same view, other round.

## 2a. Area >= 1.5 mm2, centroid outside target regions, H < 0.8 (n = 25)

| # | woman | image | centroid (row, col) | area mm2 | H | Feret L mm | perp W mm | major mm | minor mm | dist to target mm | target in image | target in counterpart |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | w03 | MLO prior | (1968, 958) | 2.42 | 0.40 | 2.14 | 1.87 | 1.96 | 1.65 | - | n | y |
| 2 | w09 | CC prior | (1099, 284) | 2.29 | 0.55 | 2.06 | 1.72 | 1.86 | 1.61 | - | n | y |
| 3 | w09 | MLO prior | (2019, 410) | 2.59 | 0.49 | 2.64 | 1.95 | 2.71 | 1.57 | - | n | y |
| 4 | w11 | CC recent | (2866, 953) | 1.53 | 0.76 | 1.78 | 1.38 | 1.68 | 1.20 | 15.9 | y | n |
| 5 | w14 | CC recent | (1988, 1089) | 1.88 | 0.19 | 1.81 | 1.75 | 1.72 | 1.54 | 35.1 | y | n |
| 6 | w15 | CC recent | (2140, 2899) | 1.92 | 0.51 | 3.10 | 1.07 | 3.02 | 0.85 | 50.1 | y | n |
| 7 | w15 | CC recent | (2975, 2804) | 1.89 | 0.44 | 3.03 | 1.22 | 3.09 | 0.88 | 103.9 | y | n |
| 8 | w15 | CC prior | (3159, 3137) | 3.27 | 0.73 | 2.79 | 2.30 | 2.81 | 1.69 | - | n | y |
| 9 | w18 | CC recent | (1307, 2077) | 5.65 | 0.66 | 3.19 | 2.61 | 3.00 | 2.43 | 3.3 | y | n |
| 10 | w18 | CC prior | (1541, 2903) | 6.97 | 0.52 | 3.62 | 3.12 | 3.38 | 2.81 | - | n | y |
| 11 | w19 | CC prior | (1984, 3018) | 3.66 | 0.76 | 2.48 | 2.26 | 2.43 | 1.95 | - | n | y |
| 12 | w26 | CC recent | (1333, 1333) | 1.69 | 0.43 | 1.79 | 1.71 | 1.52 | 1.50 | - | n | n |
| 13 | w26 | CC recent | (1361, 1306) | 2.88 | 0.37 | 2.50 | 2.15 | 2.20 | 1.86 | - | n | n |
| 14 | w26 | MLO prior | (1871, 1765) | 3.54 | 0.29 | 2.66 | 2.19 | 2.38 | 1.97 | - | n | n |
| 15 | w26 | MLO prior | (1903, 1775) | 2.31 | 0.28 | 2.04 | 1.84 | 1.82 | 1.68 | - | n | n |
| 16 | w27 | CC recent | (969, 2440) | 1.62 | 0.68 | 1.67 | 1.58 | 1.58 | 1.35 | 66.6 | y | n |
| 17 | w28 | MLO recent | (2844, 682) | 1.76 | 0.74 | 1.74 | 1.60 | 1.58 | 1.44 | 34.3 | y | n |
| 18 | w28 | MLO prior | (2632, 776) | 1.63 | 0.56 | 1.71 | 1.57 | 1.57 | 1.37 | - | n | y |
| 19 | w33 | CC recent | (1647, 2694) | 1.95 | 0.74 | 1.82 | 1.62 | 1.70 | 1.48 | - | n | n |
| 20 | w33 | CC prior | (1121, 2817) | 3.08 | 0.70 | 2.24 | 2.00 | 2.11 | 1.88 | - | n | n |
| 21 | w33 | CC prior | (1547, 2889) | 1.77 | 0.51 | 1.69 | 1.55 | 1.61 | 1.42 | - | n | n |
| 22 | w35 | CC prior | (2584, 3199) | 2.34 | 0.67 | 2.05 | 1.61 | 1.95 | 1.55 | - | n | n |
| 23 | w35 | MLO prior | (1804, 3075) | 4.22 | 0.79 | 2.79 | 2.34 | 2.56 | 2.12 | - | n | n |
| 24 | w35 | MLO prior | (3482, 3043) | 2.48 | 0.67 | 2.16 | 1.69 | 2.12 | 1.52 | - | n | n |
| 25 | w36 | MLO recent | (2473, 443) | 2.22 | 0.72 | 2.17 | 1.66 | 2.14 | 1.46 | - | n | n |

## 2b. Area >= 1.5 mm2, centroid inside target regions (n = 26)

| # | woman | image | centroid (row, col) | area mm2 | H | Feret L mm | perp W mm | major mm | minor mm | dist to target mm | target in image | target in counterpart |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | w01 | CC recent | (2142, 2951) | 2.58 | 1.06 | 2.51 | 1.89 | 2.39 | 1.63 | 0.0 | y | n |
| 2 | w01 | MLO recent | (1426, 2727) | 3.40 | 0.57 | 2.91 | 2.00 | 3.00 | 1.72 | 0.0 | y | n |
| 3 | w03 | CC recent | (1234, 289) | 2.72 | 0.31 | 2.51 | 2.18 | 2.38 | 1.88 | 0.0 | y | n |
| 4 | w03 | MLO recent | (1823, 1073) | 1.55 | 0.48 | 1.60 | 1.53 | 1.49 | 1.38 | 0.0 | y | n |
| 5 | w07 | CC recent | (1652, 260) | 3.13 | 0.34 | 2.63 | 1.94 | 2.48 | 1.70 | 0.0 | y | n |
| 6 | w08 | CC recent | (2795, 1206) | 1.93 | 0.82 | 2.14 | 1.52 | 2.01 | 1.29 | 0.0 | y | n |
| 7 | w08 | MLO recent | (2623, 1323) | 2.31 | 0.38 | 2.47 | 1.71 | 2.39 | 1.34 | 0.0 | y | n |
| 8 | w09 | CC recent | (865, 175) | 1.58 | 0.76 | 1.90 | 1.27 | 1.87 | 1.10 | 0.0 | y | n |
| 9 | w09 | CC recent | (917, 197) | 2.67 | 0.61 | 2.35 | 2.03 | 2.18 | 1.76 | 0.0 | y | n |
| 10 | w09 | MLO recent | (1994, 419) | 1.59 | 0.75 | 1.88 | 1.33 | 1.88 | 1.20 | 0.0 | y | n |
| 11 | w09 | MLO recent | (2029, 430) | 2.49 | 0.50 | 2.24 | 1.95 | 2.10 | 1.70 | 0.0 | y | n |
| 12 | w11 | CC recent | (2512, 831) | 3.63 | 0.26 | 3.41 | 2.55 | 3.60 | 2.08 | 0.0 | y | n |
| 13 | w15 | CC recent | (1423, 2487) | 3.40 | 0.80 | 3.96 | 2.41 | 3.66 | 1.97 | 0.0 | y | n |
| 14 | w17 | CC recent | (1686, 1511) | 2.02 | 0.88 | 2.72 | 1.33 | 2.78 | 1.01 | 0.0 | y | n |
| 15 | w18 | CC recent | (1438, 2048) | 9.82 | 1.13 | 4.61 | 3.55 | 4.77 | 3.38 | 0.0 | y | n |
| 16 | w18 | MLO recent | (1980, 2207) | 8.68 | 0.97 | 4.54 | 3.01 | 4.94 | 2.60 | 0.0 | y | n |
| 17 | w23 | CC recent | (1354, 2415) | 4.87 | 1.21 | 3.72 | 2.11 | 3.53 | 1.85 | 0.0 | y | n |
| 18 | w23 | CC recent | (1366, 2526) | 3.04 | 1.25 | 2.55 | 1.93 | 2.43 | 1.77 | 0.0 | y | n |
| 19 | w23 | MLO recent | (1768, 2186) | 2.37 | 1.27 | 2.06 | 1.62 | 1.94 | 1.58 | 0.0 | y | n |
| 20 | w23 | MLO recent | (1772, 2156) | 3.22 | 1.39 | 3.41 | 1.76 | 3.21 | 1.55 | 0.0 | y | n |
| 21 | w23 | MLO recent | (1840, 2094) | 3.57 | 1.47 | 3.16 | 2.08 | 3.23 | 1.68 | 0.0 | y | n |
| 22 | w23 | MLO recent | (1831, 2116) | 1.79 | 1.23 | 2.19 | 1.28 | 2.23 | 1.05 | 0.0 | y | n |
| 23 | w23 | MLO recent | (1890, 2105) | 1.55 | 0.48 | 2.06 | 1.16 | 2.01 | 1.03 | 0.0 | y | n |
| 24 | w25 | CC recent | (2343, 1119) | 3.04 | 1.07 | 4.32 | 1.90 | 4.27 | 1.50 | 0.0 | y | n |
| 25 | w28 | CC recent | (2148, 593) | 1.85 | 1.11 | 1.98 | 1.47 | 1.96 | 1.24 | 0.0 | y | n |
| 26 | w28 | MLO recent | (2236, 843) | 1.97 | 0.46 | 2.04 | 1.81 | 1.97 | 1.49 | 0.0 | y | n |

## 2c. Area >= 1.5 mm2, outside target regions, H >= 0.8, count by woman (n = 130)

| woman | recent | prior | total |
|---|---|---|---|
| w07 | 2 | 2 | 4 |
| w08 | 3 | 2 | 5 |
| w10 | 2 | 4 | 6 |
| w17 | 4 | 4 | 8 |
| w18 | 12 | 10 | 22 |
| w19 | 3 | 3 | 6 |
| w20 | 1 | 2 | 3 |
| w23 | 5 | 2 | 7 |
| w25 | 2 | 2 | 4 |
| w26 | 0 | 2 | 2 |
| w27 | 5 | 4 | 9 |
| w28 | 5 | 4 | 9 |
| w33 | 5 | 4 | 9 |
| w34 | 0 | 2 | 2 |
| w35 | 3 | 0 | 3 |
| w36 | 2 | 2 | 4 |
| w37 | 2 | 1 | 3 |
| w38 | 12 | 12 | 24 |
| all | 68 | 62 | 130 |

## 3-4. Figures (reviews/S_fig/r2/flat/)

Each figure: panel 1 = 10 mm window, ln(raw+1), 1st-99.8th percentile of window, bicubic to 420 px, no overlay; panel 2 = same + 1-px cyan boundary of every painted stroke (mc_mask) in the window; panel 3 = 40 mm context, same display rule, yellow box = 10 mm window, green = region_mask outline. Centre = rounded float centroid. No flip/rotation.

| # | figure | sheet |
|---|---|---|
| 1 | flat_01_w03_MLO_prior_1968_958.png | sheet_1.png |
| 2 | flat_02_w09_CC_prior_1099_284.png | sheet_1.png |
| 3 | flat_03_w09_MLO_prior_2019_410.png | sheet_1.png |
| 4 | flat_04_w11_CC_recent_2866_953.png | sheet_1.png |
| 5 | flat_05_w14_CC_recent_1988_1089.png | sheet_1.png |
| 6 | flat_06_w15_CC_recent_2140_2899.png | sheet_2.png |
| 7 | flat_07_w15_CC_recent_2975_2804.png | sheet_2.png |
| 8 | flat_08_w15_CC_prior_3159_3137.png | sheet_2.png |
| 9 | flat_09_w18_CC_recent_1307_2077.png | sheet_2.png |
| 10 | flat_10_w18_CC_prior_1541_2903.png | sheet_2.png |
| 11 | flat_11_w19_CC_prior_1984_3018.png | sheet_3.png |
| 12 | flat_12_w26_CC_recent_1333_1333.png | sheet_3.png |
| 13 | flat_13_w26_CC_recent_1361_1306.png | sheet_3.png |
| 14 | flat_14_w26_MLO_prior_1871_1765.png | sheet_3.png |
| 15 | flat_15_w26_MLO_prior_1903_1775.png | sheet_3.png |
| 16 | flat_16_w27_CC_recent_969_2440.png | sheet_4.png |
| 17 | flat_17_w28_MLO_recent_2844_682.png | sheet_4.png |
| 18 | flat_18_w28_MLO_prior_2632_776.png | sheet_4.png |
| 19 | flat_19_w33_CC_recent_1647_2694.png | sheet_4.png |
| 20 | flat_20_w33_CC_prior_1121_2817.png | sheet_4.png |
| 21 | flat_21_w33_CC_prior_1547_2889.png | sheet_5.png |
| 22 | flat_22_w35_CC_prior_2584_3199.png | sheet_5.png |
| 23 | flat_23_w35_MLO_prior_1804_3075.png | sheet_5.png |
| 24 | flat_24_w35_MLO_prior_3482_3043.png | sheet_5.png |
| 25 | flat_25_w36_MLO_recent_2473_443.png | sheet_5.png |

Sheets: sheet_1.png 1280x2290, sheet_2.png 1280x2290, sheet_3.png 1280x2290, sheet_4.png 1280x2290, sheet_5.png 1280x2290

## 5. Problems

- flat_02: 40 mm window extends past the image edge (padded, shown at the low display level)
- flat_08: 40 mm window extends past the image edge (padded, shown at the low display level)
- flat_16: 40 mm window extends past the image edge (padded, shown at the low display level)
- flat_22: 40 mm window extends past the image edge (padded, shown at the low display level)
- flat_23: 40 mm window extends past the image edge (padded, shown at the low display level)
- flat_24: 40 mm window extends past the image edge (padded, shown at the low display level)
- Padded areas (outside the image) appear black in panel 3 (e.g. flat_08, right-hand strip).
- P says three of the 25 are prior counterparts of targets (w03 MLO, w09 CC, w09 MLO). By the image-level criterion used here (recent image of the same view has a non-empty region_mask), 7 prior strokes qualify: #1 w03 MLO prior, #2 w09 CC prior, #3 w09 MLO prior, #8 w15 CC prior, #10 w18 CC prior, #11 w19 CC prior, #18 w28 MLO prior. P's exact criterion for "counterpart" is not stated in P2_height.py; no positional matching between rounds was done here.
- Visual check (sheets 2 and 3 opened): in every figure inspected the listed stroke is at the centre of panels 1-2 and its cyan contour lies on a bright object. Where two listed strokes are within 10 mm of each other (#12/#13, #14/#15) both contours appear in each figure, the listed one being the centred one. #12 and #13 lie on low-contrast diffuse brightness rather than a sharply bounded object. In #06 and #08 (w15 CC recent and prior) the painted strokes lie on a straight horizontal bright band that crosses the whole 40 mm context window; reviewer to judge.
