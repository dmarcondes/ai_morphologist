# Paint statistics (reviewer S)

Scripts: `reviews/S_scripts/paint_pass1.py` (per image) and `paint_pass2.py` (tables). Strokes = 8-connected components of `mc_mask`; target regions = 8-connected components of `region_mask` (4- and 8-connectivity give the same count). A stroke is "inside" a target region when any of its pixels lies in it (assigned to the region holding most of its pixels). d = 2*sqrt(area*px^2/pi). Breast = lab `detect.breast_mask` on the lab `detect.field` crop; distance to breast edge = Euclidean distance transform of that mask with edge padding (the lab convention: borders of the image field, e.g. the chest wall, are not breast edge). Nipple = lab `temporal.nipple` on the lab geo grid (rebuilt exactly as in `detect.grains`, octave 0), converted to pixels as in `temporal.points`.

## Verification

Strokes: 1330 on 122 of 152 images; recent inside regions 387, recent outside 420, prior 523. Target regions: 39 in 19 women. Expected 1330 / 122 / 387 / 420 / 523: all match.
Rows of the target `mc` arrays: 1004 (vs 1330 8-connected strokes).

(Alternative inside rules on recent images: centroid in region 387, >= 50 % of pixels in region 387.)

## T1. Acquisition

Per woman, pixel size (mm) and rows x cols of each image, read from the `.json` and checked against the `.npy` shape; flag = prior and recent of the same view differ in pixel size or shape.

| woman | regions | CC_recent | MLO_recent | CC_prior | MLO_prior | flag |
|---|---|---|---|---|---|---|
| w01 | yes | 0.07 4096x3328 | 0.07 4096x3328 | 0.07 4096x3328 | 0.07 4096x3328 |  |
| w02 | yes | 0.07 4096x3328 | 0.07 4096x3328 | 0.07 3328x2560 | 0.07 3328x2560 | CC shape, MLO shape |
| w03 | yes | 0.07 4096x3328 | 0.07 4096x3328 | 0.07 4096x3328 | 0.07 4096x3328 |  |
| w04 | no | 0.07 4096x3328 | 0.07 4096x3328 | 0.07 4096x3328 | 0.07 4096x3328 |  |
| w05 | no | 0.07 4096x3328 | 0.07 4096x3328 | 0.07 4096x3328 | 0.07 4096x3328 |  |
| w06 | no | 0.07 4096x3328 | 0.07 4096x3328 | 0.07 4096x3328 | 0.07 4096x3328 |  |
| w07 | yes | 0.07 4096x3328 | 0.07 4096x3328 | 0.065238 4096x3328 | 0.065238 4096x3328 | CC px, MLO px |
| w08 | yes | 0.07 4096x3328 | 0.07 4096x3328 | 0.07 4096x3328 | 0.07 4096x3328 |  |
| w09 | yes | 0.07 4096x3328 | 0.07 4096x3328 | 0.07 4096x3328 | 0.07 4096x3328 |  |
| w10 | no | 0.065238 4096x3328 | 0.065238 4096x3328 | 0.065238 4096x3328 | 0.065238 4096x3328 |  |
| w11 | yes | 0.065238 4096x3328 | 0.065238 4096x3328 | 0.065238 4096x3328 | 0.065238 4096x3328 |  |
| w12 | no | 0.065238 4096x3328 | 0.065238 4096x3328 | 0.065238 4096x3328 | 0.065238 4096x3328 |  |
| w13 | no | 0.07 4096x3328 | 0.07 4096x3328 | 0.07 4096x3328 | 0.07 4096x3328 |  |
| w14 | yes | 0.065238 4096x3328 | 0.065238 4096x3328 | 0.065238 4096x3328 | 0.065238 4096x3328 |  |
| w15 | yes | 0.07 4096x3328 | 0.07 4096x3328 | 0.07 4096x3328 | 0.07 4096x3328 |  |
| w16 | no | 0.07 4096x3328 | 0.07 4096x3328 | 0.07 4096x3328 | 0.07 4096x3328 |  |
| w17 | yes | 0.065238 4096x3328 | 0.065238 4096x3328 | 0.065238 4096x3328 | 0.065238 4096x3328 |  |
| w18 | yes | 0.07 3328x2560 | 0.07 3328x2560 | 0.07 4096x3328 | 0.07 4096x3328 | CC shape, MLO shape |
| w19 | yes | 0.07 4096x3328 | 0.07 4096x3328 | 0.07 4096x3328 | 0.07 4096x3328 |  |
| w20 | no | 0.07 4096x3328 | 0.07 4096x3328 | 0.07 4096x3328 | 0.07 4096x3328 |  |
| w21 | yes | 0.07 4096x3328 | 0.07 4096x3328 | 0.07 4084x3328 | 0.07 4084x3328 | CC shape, MLO shape |
| w22 | no | 0.07 4096x3328 | 0.07 4096x3328 | 0.07 4096x3328 | 0.07 4096x3328 |  |
| w23 | yes | 0.07 4096x3328 | 0.07 4096x3328 | 0.07 4096x3328 | 0.07 4096x3328 |  |
| w24 | no | 0.065238 4096x3328 | 0.065238 4096x3328 | 0.065238 4096x3328 | 0.065238 4096x3328 |  |
| w25 | yes | 0.07 4096x3328 | 0.07 4096x3328 | 0.07 4096x3328 | 0.07 4096x3328 |  |
| w26 | no | 0.07 4096x3328 | 0.07 4096x3328 | 0.07 4096x3328 | 0.07 4096x3328 |  |
| w27 | yes | 0.07 3328x2560 | 0.07 3328x2560 | 0.07 4096x3328 | 0.07 4096x3328 | CC shape, MLO shape |
| w28 | yes | 0.07 4096x3328 | 0.07 4096x3328 | 0.07 4096x3328 | 0.07 4096x3328 |  |
| w29 | no | 0.07 4096x3328 | 0.07 4096x3328 | 0.07 4096x3328 | 0.07 4096x3328 |  |
| w30 | no | 0.065238 4096x3328 | 0.065238 4096x3328 | 0.065238 4096x3328 | 0.065238 4096x3328 |  |
| w31 | yes | 0.07 4096x3328 | 0.07 4096x3328 | 0.07 4096x3328 | 0.07 4096x3328 |  |
| w32 | no | 0.07 4096x3328 | 0.07 4096x3328 | 0.07 4096x3328 | 0.07 4096x3328 |  |
| w33 | no | 0.07 4096x3328 | 0.07 4096x3328 | 0.07 4096x3328 | 0.07 4096x3328 |  |
| w34 | yes | 0.07 4096x3328 | 0.07 4096x3328 | 0.07 4096x3328 | 0.07 4096x3328 |  |
| w35 | no | 0.07 4096x3328 | 0.07 4096x3328 | 0.07 4096x3328 | 0.07 4096x3328 |  |
| w36 | no | 0.07 4096x3328 | 0.07 4096x3328 | 0.07 4096x3328 | 0.07 4096x3328 |  |
| w37 | no | 0.07 4096x3328 | 0.07 4096x3328 | 0.07 4096x3328 | 0.07 4096x3328 |  |
| w38 | no | 0.07 4096x3328 | 0.07 4096x3328 | 0.07 4096x3328 | 0.07 4096x3328 |  |

Counts of (prior px, recent px) per woman (both views of an exam share one pixel size in every woman: True):

| (prior px, recent px) | women with regions | women without |
|---|---|---|
| (0.065238, 0.065238) | 3 | 4 |
| (0.065238, 0.07) | 1 | 0 |
| (0.07, 0.07) | 15 | 15 |

Shape combinations (CC prior, CC recent) by group: without 4096x3328 -> 4096x3328: 19; with 3328x2560 -> 4096x3328: 1; with 4084x3328 -> 4096x3328: 1; with 4096x3328 -> 3328x2560: 2; with 4096x3328 -> 4096x3328: 15

## T2. Stroke sizes

Equivalent diameter d (mm) of each stroke; percentiles (np.percentile, linear) and fractions by class.

| class | n | p10 | p25 | p50 | p75 | p90 | <0.2 | 0.2-0.5 | 0.5-1 | >=1 |
|---|---|---|---|---|---|---|---|---|---|---|
| (i) recent, inside regions | 387 | 0.08 | 0.16 | 0.44 | 0.73 | 1.10 | 0.31 | 0.25 | 0.31 | 0.13 |
| (ii) recent, outside regions, women with regions | 295 | 0.08 | 0.13 | 0.45 | 1.00 | 1.77 | 0.38 | 0.17 | 0.20 | 0.25 |
| (iii) recent, women without regions | 125 | 0.10 | 0.15 | 0.69 | 1.38 | 2.13 | 0.30 | 0.07 | 0.31 | 0.32 |
| (iv) prior, women with regions | 370 | 0.08 | 0.13 | 0.40 | 0.78 | 1.47 | 0.39 | 0.18 | 0.24 | 0.18 |
| (v) prior, women without regions | 153 | 0.08 | 0.11 | 0.58 | 1.06 | 2.16 | 0.35 | 0.12 | 0.24 | 0.29 |

Same, split by pixel size (all strokes): px 0.065238: n=338, median d=0.42, frac<0.2=0.41; px 0.07: n=992, median d=0.48, frac<0.2=0.33

Strokes per woman per image (all sizes; in brackets those with d >= 0.2 mm). Women without regions first.

| woman | regions | CC_recent | MLO_recent | CC_prior | MLO_prior | recent / prior total |
|---|---|---|---|---|---|---|
| w04 | no | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 0 / 0 |
| w05 | no | 0 (0) | 0 (0) | 0 (0) | 1 (1) | 0 / 1 |
| w06 | no | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 0 / 0 |
| w10 | no | 6 (5) | 3 (3) | 9 (5) | 6 (3) | 9 / 15 |
| w12 | no | 13 (7) | 22 (16) | 21 (15) | 7 (6) | 35 / 28 |
| w13 | no | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 0 / 0 |
| w16 | no | 1 (1) | 1 (1) | 1 (1) | 1 (1) | 2 / 2 |
| w20 | no | 1 (1) | 0 (0) | 1 (1) | 2 (1) | 1 / 3 |
| w22 | no | 1 (1) | 1 (1) | 1 (1) | 1 (1) | 2 / 2 |
| w24 | no | 1 (1) | 1 (1) | 6 (3) | 5 (4) | 2 / 11 |
| w26 | no | 2 (2) | 2 (2) | 3 (3) | 2 (2) | 4 / 5 |
| w29 | no | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 0 / 0 |
| w30 | no | 6 (1) | 0 (0) | 12 (3) | 14 (5) | 6 / 26 |
| w32 | no | 2 (2) | 0 (0) | 1 (1) | 0 (0) | 2 / 1 |
| w33 | no | 5 (5) | 5 (5) | 12 (5) | 5 (5) | 10 / 17 |
| w35 | no | 10 (4) | 15 (6) | 7 (3) | 9 (5) | 25 / 16 |
| w36 | no | 2 (2) | 2 (2) | 2 (2) | 4 (3) | 4 / 6 |
| w37 | no | 4 (4) | 1 (1) | 3 (3) | 2 (2) | 5 / 5 |
| w38 | no | 9 (7) | 9 (7) | 7 (7) | 8 (7) | 18 / 15 |
| w01 | yes | 3 (3) | 3 (1) | 0 (0) | 0 (0) | 6 / 0 |
| w02 | yes | 5 (4) | 5 (4) | 0 (0) | 0 (0) | 10 / 0 |
| w03 | yes | 3 (3) | 4 (3) | 0 (0) | 1 (1) | 7 / 1 |
| w07 | yes | 6 (5) | 9 (9) | 3 (2) | 4 (3) | 15 / 7 |
| w08 | yes | 8 (6) | 5 (5) | 6 (6) | 3 (3) | 13 / 9 |
| w09 | yes | 4 (4) | 2 (2) | 3 (3) | 3 (3) | 6 / 6 |
| w11 | yes | 17 (9) | 15 (7) | 19 (6) | 24 (8) | 32 / 43 |
| w14 | yes | 21 (13) | 26 (19) | 21 (10) | 28 (15) | 47 / 49 |
| w15 | yes | 66 (38) | 34 (24) | 49 (26) | 30 (20) | 100 / 79 |
| w17 | yes | 9 (9) | 9 (9) | 6 (6) | 4 (4) | 18 / 10 |
| w18 | yes | 10 (9) | 21 (11) | 9 (7) | 15 (7) | 31 / 24 |
| w19 | yes | 20 (8) | 9 (8) | 2 (2) | 4 (3) | 29 / 6 |
| w21 | yes | 40 (23) | 71 (38) | 24 (14) | 19 (15) | 111 / 43 |
| w23 | yes | 17 (14) | 17 (15) | 3 (2) | 1 (1) | 34 / 4 |
| w25 | yes | 84 (54) | 90 (51) | 42 (23) | 23 (11) | 174 / 65 |
| w27 | yes | 8 (6) | 7 (6) | 3 (3) | 4 (4) | 15 / 7 |
| w28 | yes | 7 (7) | 7 (7) | 5 (5) | 4 (4) | 14 / 9 |
| w31 | yes | 4 (3) | 3 (3) | 0 (0) | 0 (0) | 7 / 0 |
| w34 | yes | 6 (4) | 7 (6) | 5 (4) | 3 (3) | 13 / 8 |

- Women without regions (n=19): strokes recent 125 vs prior 153 (d >= 0.2: 88 vs 99); women with more recent than prior strokes 4, fewer 8, equal 7; women with no paint on prior but paint on recent 0, the reverse 1.
- Women with regions (n=19): strokes recent 682 vs prior 370 (d >= 0.2: 450 vs 224); women with more recent than prior strokes 16, fewer 2, equal 1; women with no paint on prior but paint on recent 3, the reverse 0.

## T3. Tiny strokes (d < 0.2 mm)

(a) Edge-to-edge distance = minimum Euclidean distance between pixel centres of the stroke and of the nearest other stroke with d >= 0.2 mm on the same image (two distinct 8-connected strokes are always >= 2 px apart by this measure).

| strokes | n | <= 3 px | <= 10 px | <= 30 px |
|---|---|---|---|---|
| d < 0.2 mm | 469 | 0.11 | 0.76 | 0.80 |
| 0.3 <= d < 0.5 mm | 192 | 0.19 | 0.59 | 0.75 |

(b) 469 tiny strokes in 25 of 38 women (16 with regions, 9 without); the top 3 women carry 235 (50%), the top 5 319 (68%).

| woman | regions | CC_recent | MLO_recent | CC_prior | MLO_prior | total tiny | tiny / all strokes |
|---|---|---|---|---|---|---|---|
| w25 | yes | 30 | 39 | 19 | 12 | 100 | 100/239 |
| w15 | yes | 28 | 10 | 23 | 10 | 71 | 71/179 |
| w21 | yes | 17 | 33 | 10 | 4 | 64 | 64/154 |
| w11 | yes | 8 | 8 | 13 | 16 | 45 | 45/75 |
| w14 | yes | 8 | 7 | 11 | 13 | 39 | 39/96 |
| w30 | no | 5 | 0 | 9 | 9 | 23 | 23/32 |
| w35 | no | 6 | 9 | 4 | 4 | 23 | 23/41 |
| w18 | yes | 1 | 10 | 2 | 8 | 21 | 21/55 |
| w12 | no | 6 | 6 | 6 | 1 | 19 | 19/63 |
| w19 | yes | 12 | 1 | 0 | 1 | 14 | 14/35 |
| w10 | no | 1 | 0 | 4 | 3 | 8 | 8/24 |
| w33 | no | 0 | 0 | 7 | 0 | 7 | 7/27 |
| w23 | yes | 3 | 2 | 1 | 0 | 6 | 6/38 |
| w38 | no | 2 | 2 | 0 | 1 | 5 | 5/33 |
| w24 | no | 0 | 0 | 3 | 1 | 4 | 4/13 |
| w34 | yes | 2 | 1 | 1 | 0 | 4 | 4/21 |
| w07 | yes | 1 | 0 | 1 | 1 | 3 | 3/22 |
| w27 | yes | 2 | 1 | 0 | 0 | 3 | 3/22 |
| w01 | yes | 0 | 2 | 0 | 0 | 2 | 2/6 |
| w02 | yes | 1 | 1 | 0 | 0 | 2 | 2/10 |
| w08 | yes | 2 | 0 | 0 | 0 | 2 | 2/22 |
| w03 | yes | 0 | 1 | 0 | 0 | 1 | 1/8 |
| w20 | no | 0 | 0 | 0 | 1 | 1 | 1/4 |
| w31 | yes | 1 | 0 | 0 | 0 | 1 | 1/7 |
| w36 | no | 0 | 0 | 0 | 1 | 1 | 1/10 |

(c) Area (px) of tiny strokes: 1 px: 175, 2 px: 134, 3 px: 56, 4 px: 56, 5 px: 26, 6 px: 20, 7 px: 2 (px 0.07: max area for d<0.2 is 6 px; px 0.065: 7 px).

(d) Recent images of women with regions: tiny strokes inside target regions 119/232 (0.51); strokes d >= 0.2 mm inside 268/450 (0.60).

## T4. Target regions

Per 8-connected target region (39). Stroke descriptors use the strokes inside with d >= 0.2 mm (median/max d, CV of area (sample SD/mean, >= 2 strokes), extent = max pairwise centroid distance, PCA elongation sqrt(l1/l2) and angle (only >= 4 strokes); angle = unsigned angle between the PCA long axis and the line group centroid -> nipple; edge = distance of the region centroid to the breast edge. Found = organiser round_1 answer region (score >= threshold), centroid inside or within 2 mm of the target, matched to its nearest target, one-to-one by highest score.

Found 35, not found 4: w03 MLO, w09 CC, w11 MLO, w18 CC (expected 35 / 4: w03 MLO, w09 CC, w11 MLO, w18 CC).

| woman | view | eq. diam mm | n d>=0.2 | n d<0.2 | med d | max d | CV area | extent mm | elong | angle deg | nipple mm | edge mm | found |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| w01 | CC | 15.39 | 3 | 0 | 0.88 | 1.81 | 1.04 | 2.29 | - | - | 73.26 | 65.96 | yes |
| w01 | MLO | 17.04 | 1 | 2 | 2.08 | 2.08 | - | 0.00 | - | - | 57.34 | 52.85 | yes |
| w02 | CC | 13.58 | 4 | 1 | 0.87 | 1.38 | 0.72 | 4.85 | 2.98 | 33.85 | 46.88 | 22.28 | yes |
| w02 | MLO | 14.54 | 4 | 1 | 0.68 | 0.97 | 0.43 | 4.85 | 2.71 | 13.92 | 41.74 | 39.64 | yes |
| w03 | CC | 12.64 | 3 | 0 | 0.91 | 1.86 | 1.05 | 1.62 | - | - | 99.63 | 48.60 | yes |
| w03 | MLO | 13.69 | 2 | 1 | 1.02 | 1.40 | 0.94 | 3.00 | - | - | 55.05 | 38.29 | NO |
| w07 | CC | 14.45 | 3 | 1 | 0.82 | 2.00 | 1.17 | 2.99 | - | - | 74.80 | 54.45 | yes |
| w07 | MLO | 13.75 | 6 | 0 | 0.66 | 0.81 | 0.20 | 4.18 | 2.77 | 2.87 | 95.95 | 65.27 | yes |
| w08 | CC | 17.57 | 3 | 2 | 0.83 | 1.57 | 0.96 | 1.24 | - | - | 100.12 | 70.94 | yes |
| w08 | MLO | 17.52 | 2 | 0 | 1.48 | 1.71 | 0.43 | 4.84 | - | - | 101.67 | 81.63 | yes |
| w09 | CC | 21.87 | 4 | 0 | 1.07 | 1.84 | 0.88 | 4.60 | 1.76 | 49.81 | 126.92 | 36.54 | NO |
| w09 | MLO | 19.38 | 2 | 0 | 1.60 | 1.78 | 0.31 | 2.51 | - | - | 110.57 | 89.86 | yes |
| w11 | CC | 14.52 | 2 | 0 | 1.47 | 2.15 | 1.08 | 2.10 | - | - | 44.16 | 36.56 | yes |
| w11 | MLO | 16.17 | 3 | 0 | 0.94 | 1.29 | 0.49 | 3.64 | - | - | 36.01 | 36.16 | NO |
| w14 | CC | 16.74 | 3 | 0 | 0.81 | 0.95 | 0.23 | 3.49 | - | - | 87.60 | 64.44 | yes |
| w14 | MLO | 16.46 | 6 | 1 | 0.80 | 1.01 | 0.29 | 8.47 | 2.57 | 65.49 | 81.86 | 51.18 | yes |
| w15 | CC | 17.73 | 15 | 10 | 0.39 | 2.08 | 2.21 | 9.95 | 1.67 | 10.58 | 79.45 | 34.03 | yes |
| w15 | MLO | 23.82 | 14 | 7 | 0.49 | 1.17 | 0.91 | 11.00 | 1.51 | 39.56 | 52.74 | 45.13 | yes |
| w17 | CC | 21.64 | 6 | 0 | 0.78 | 1.60 | 0.78 | 11.81 | 2.75 | 48.12 | 18.34 | 14.05 | yes |
| w17 | MLO | 19.54 | 6 | 0 | 0.89 | 1.38 | 0.55 | 18.02 | 12.14 | 20.30 | 16.91 | 11.43 | yes |
| w18 | CC | 14.18 | 1 | 0 | 3.54 | 3.54 | - | 0.00 | - | - | 74.64 | 40.42 | NO |
| w18 | MLO | 11.92 | 2 | 1 | 1.82 | 3.32 | 1.39 | 2.62 | - | - | 72.70 | 63.33 | yes |
| w19 | CC | 8.00 | 6 | 5 | 0.65 | 0.92 | 0.52 | 5.40 | 2.12 | 49.94 | 86.63 | 19.87 | yes |
| w19 | MLO | 23.58 | 6 | 1 | 0.85 | 1.09 | 0.41 | 14.64 | 2.92 | 80.96 | 98.20 | 42.28 | yes |
| w21 | CC | 15.23 | 17 | 10 | 0.49 | 0.79 | 0.49 | 11.35 | 1.96 | 8.83 | 113.82 | 30.58 | yes |
| w21 | MLO | 16.03 | 18 | 14 | 0.41 | 1.03 | 0.87 | 9.44 | 2.26 | 31.31 | 102.90 | 79.10 | yes |
| w23 | CC | 22.87 | 8 | 2 | 1.03 | 2.49 | 1.01 | 9.33 | 1.63 | 9.97 | 112.91 | 79.02 | yes |
| w23 | MLO | 21.57 | 9 | 2 | 1.41 | 2.13 | 0.61 | 10.76 | 2.77 | 26.24 | 112.51 | 63.07 | yes |
| w25 | CC | 19.59 | 31 | 9 | 0.43 | 0.78 | 0.61 | 20.27 | 2.95 | 21.02 | 77.86 | 78.24 | yes |
| w25 | CC | 18.00 | 14 | 16 | 0.52 | 1.97 | 1.62 | 17.12 | 4.79 | 77.16 | 74.11 | 46.83 | yes |
| w25 | MLO | 15.46 | 21 | 13 | 0.41 | 0.80 | 0.64 | 12.69 | 2.88 | 61.52 | 78.10 | 74.55 | yes |
| w25 | MLO | 19.97 | 23 | 17 | 0.52 | 1.30 | 1.01 | 27.10 | 3.80 | 47.05 | 77.03 | 50.61 | yes |
| w27 | CC | 13.09 | 3 | 1 | 0.61 | 0.68 | 0.13 | 2.82 | - | - | 31.12 | 24.51 | yes |
| w27 | MLO | 10.76 | 3 | 0 | 0.68 | 1.01 | 0.60 | 1.34 | - | - | 25.04 | 22.13 | yes |
| w28 | CC | 17.70 | 3 | 0 | 0.74 | 1.54 | 0.97 | 4.26 | - | - | 99.00 | 91.29 | yes |
| w28 | MLO | 21.70 | 3 | 0 | 1.34 | 1.58 | 0.62 | 3.38 | - | - | 84.18 | 73.09 | yes |
| w31 | CC | 20.52 | 3 | 1 | 0.88 | 1.18 | 0.38 | 4.80 | - | - | 61.13 | 48.14 | yes |
| w31 | MLO | 18.40 | 3 | 0 | 1.13 | 1.20 | 0.49 | 4.33 | - | - | 63.78 | 36.91 | yes |
| w34 | MLO | 14.68 | 2 | 1 | 0.81 | 0.92 | 0.37 | 2.10 | - | - | 44.00 | 21.73 | yes |

## T5. Paint clusters outside target regions (recent images)

Strokes with d >= 0.2 mm not inside any target region, single linkage at 5 mm between centroids (connected components of the <= 5 mm graph), clusters with >= 3 strokes; descriptors as T4 (edge = distance of the cluster centroid to the breast edge; n answered = strokes with an operator answer within 4 px).

15 clusters in 7 women (13 clusters in women with regions, 2 in women without).

| woman | view | regions | cy | cx | n | med d | max d | CV area | extent mm | elong | angle deg | nipple mm | edge mm | n answered |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| w12 | MLO | no | 1625 | 2383 | 5 | 0.47 | 0.53 | 0.18 | 2.34 | 2.34 | 52.70 | 68.07 | 41.67 | 0 |
| w12 | MLO | no | 2555 | 3061 | 4 | 0.70 | 0.74 | 0.34 | 4.94 | 6.92 | 22.23 | 96.73 | 72.69 | 2 |
| w14 | CC | yes | 2296 | 1387 | 3 | 0.75 | 0.77 | 0.08 | 2.06 | - | - | 22.28 | 14.47 | 2 |
| w14 | MLO | yes | 2761 | 1065 | 4 | 0.78 | 1.15 | 0.46 | 4.11 | 2.32 | 21.15 | 38.91 | 26.07 | 3 |
| w15 | CC | yes | 2145 | 2860 | 3 | 1.29 | 1.56 | 0.61 | 4.92 | - | - | 90.66 | 85.66 | 0 |
| w15 | CC | yes | 2157 | 2687 | 6 | 0.41 | 0.70 | 0.67 | 9.29 | 38.83 | 4.45 | 78.55 | 73.53 | 0 |
| w15 | CC | yes | 2952 | 2787 | 4 | 0.67 | 1.55 | 1.07 | 3.80 | 7.98 | 13.14 | 104.09 | 36.78 | 0 |
| w15 | MLO | yes | 2117 | 3266 | 8 | 0.44 | 0.98 | 0.99 | 6.04 | 9.20 | 3.70 | 117.46 | 61.32 | 1 |
| w21 | MLO | yes | 1741 | 537 | 3 | 0.41 | 0.46 | 0.15 | 4.82 | - | - | 104.47 | 65.99 | 2 |
| w21 | MLO | yes | 2447 | 243 | 3 | 0.49 | 0.57 | 0.22 | 5.07 | - | - | 108.42 | 83.58 | 1 |
| w21 | MLO | yes | 3061 | 1313 | 3 | 0.56 | 0.68 | 0.57 | 0.89 | - | - | 48.60 | 20.70 | 3 |
| w23 | MLO | yes | 2614 | 951 | 5 | 1.23 | 2.65 | 0.97 | 13.56 | 10.75 | 65.61 | 15.21 | 19.79 | 4 |
| w25 | CC | yes | 2122 | 1235 | 4 | 0.42 | 0.59 | 0.65 | 2.45 | 3.82 | 73.09 | 57.95 | 45.41 | 3 |
| w25 | MLO | yes | 2530 | 1156 | 4 | 0.53 | 0.56 | 0.28 | 4.67 | 4.60 | 47.94 | 62.92 | 48.63 | 3 |
| w34 | MLO | yes | 2919 | 1594 | 3 | 0.65 | 0.81 | 0.29 | 1.50 | - | - | 36.75 | 34.18 | 2 |

Summary (Q1 / median / Q3): T4 all target regions; T4 regions with >= 3 strokes d >= 0.2 (comparable to the T5 cluster rule); T5 clusters.

| descriptor | T4 regions | T4 regions (>= 3 strokes) | T5 clusters |
|---|---|---|---|
| strokes d>=0.2 (T4: n d>=0.2) | 3.00 / 3.00 / 7.00 (n=39) | 3.00 / 6.00 / 11.50 (n=31) | 3.00 / 4.00 / 4.50 (n=15) |
| median d | 0.66 / 0.83 / 1.05 (n=39) | 0.56 / 0.80 / 0.89 (n=31) | 0.46 / 0.56 / 0.72 (n=15) |
| max d | 1.01 / 1.38 / 1.85 (n=39) | 0.99 / 1.29 / 1.71 (n=31) | 0.58 / 0.74 / 1.07 (n=15) |
| CV area | 0.43 / 0.62 / 0.97 (n=37) | 0.49 / 0.62 / 0.97 (n=31) | 0.25 / 0.46 / 0.66 (n=15) |
| extent mm | 2.72 / 4.60 / 10.35 (n=39) | 3.57 / 4.85 / 11.17 (n=31) | 2.40 / 4.67 / 5.00 (n=15) |
| elongation | 2.04 / 2.75 / 2.93 (n=19) | 2.04 / 2.75 / 2.93 (n=19) | 3.82 / 6.92 / 9.20 (n=9) |
| angle to nipple deg | 17.11 / 33.85 / 49.88 (n=19) | 17.11 / 33.85 / 49.88 (n=19) | 13.14 / 22.23 / 52.70 (n=9) |
| nipple distance mm | 53.89 / 77.03 / 98.60 (n=39) | 56.93 / 78.10 / 98.60 (n=31) | 43.75 / 68.07 / 100.41 (n=15) |
| edge mm | 36.35 / 48.14 / 65.61 (n=39) | 35.10 / 48.14 / 65.61 (n=31) | 30.13 / 45.41 / 69.34 (n=15) |

## T6. Periphery

Strokes with d >= 0.3 mm (all 152 images), band by distance of the stroke centroid to the breast edge; answered = an operator mc with score >= mc_threshold within 4 px (Euclidean, rounded mc coordinates) of a stroke pixel. Answers: all operator mc >= threshold on the 122 images with paint, banded by their own distance to the edge; near paint = within 4 px of any paint pixel.

| band (mm) | strokes | answered | frac | operator answers | within 4 px of paint | frac |
|---|---|---|---|---|---|---|
| [0,2) | 0 | 0 | - | 0 | 0 | - |
| [2,6) | 2 | 2 | 1.00 | 126 | 2 | 0.02 |
| [6,15) | 32 | 24 | 0.75 | 176 | 29 | 0.16 |
| >= 15 | 778 | 515 | 0.66 | 1117 | 641 | 0.57 |

(Strokes d >= 0.3 mm whose centroid falls outside the breast mask: 0; they are in band [0,2).)

## T7. Contrast of painted calcifications, prior vs recent

Strokes with d >= 0.3 mm; c = (max of I in the stroke - median of I in the ring 5 < dist <= 10 px from the stroke, paint pixels excluded) / (1.4826 MAD of I - gaussian_filter(I, 2) in the same ring); strokes whose ring has < 20 pixels are dropped. Raw 12-bit values, no normalisation between exams.

Women without regions:

| woman | px prior/recent | n prior | median c prior | n recent | median c recent | recent - prior |
|---|---|---|---|---|---|---|
| w04 | 0.07/0.07 | 0 | - | 0 | - | - |
| w05 | 0.07/0.07 | 1 | 24.25 | 0 | - | - |
| w06 | 0.07/0.07 | 0 | - | 0 | - | - |
| w10 | 0.065238/0.065238 | 8 | 21.58 | 8 | 19.38 | -2.20 |
| w12 | 0.065238/0.065238 | 21 | 10.62 | 23 | 10.11 | -0.51 |
| w13 | 0.07/0.07 | 0 | - | 0 | - | - |
| w16 | 0.07/0.07 | 2 | 11.90 | 2 | 13.31 | 1.41 |
| w20 | 0.07/0.07 | 2 | 132.08 | 1 | 118.85 | -13.24 |
| w22 | 0.07/0.07 | 2 | 14.46 | 2 | 19.76 | 5.29 |
| w24 | 0.065238/0.065238 | 7 | 8.71 | 2 | 9.99 | 1.28 |
| w26 | 0.07/0.07 | 5 | 13.03 | 4 | 8.00 | -5.03 |
| w29 | 0.07/0.07 | 0 | - | 0 | - | - |
| w30 | 0.065238/0.065238 | 8 | 9.37 | 1 | 1.92 | -7.45 |
| w32 | 0.07/0.07 | 1 | 17.22 | 2 | 13.66 | -3.56 |
| w33 | 0.07/0.07 | 10 | 18.31 | 10 | 22.30 | 3.99 |
| w35 | 0.07/0.07 | 8 | 18.08 | 10 | 22.87 | 4.79 |
| w36 | 0.07/0.07 | 5 | 16.42 | 4 | 18.24 | 1.82 |
| w37 | 0.07/0.07 | 5 | 11.68 | 5 | 22.92 | 11.24 |
| w38 | 0.07/0.07 | 14 | 33.34 | 14 | 30.18 | -3.16 |

Women without regions with strokes on both exams: 14; recent median c higher in 7, lower in 7; median of per-woman differences 0.39.

Pooled:

| group | n | c Q1 | c median | c Q3 | median raw contrast (gray) | median noise (gray) | median d mm |
|---|---|---|---|---|---|---|---|
| without regions, prior | 99 | 10.81 | 15.46 | 24.43 | 1993.00 | 127.85 | 0.86 |
| without regions, recent | 88 | 10.59 | 17.72 | 25.50 | 2237.25 | 124.15 | 0.86 |
| with regions, prior | 203 | 9.32 | 12.83 | 19.55 | 1469.00 | 114.73 | 0.76 |
| with regions, recent, outside targets | 169 | 10.51 | 18.05 | 29.76 | 1931.00 | 105.89 | 0.81 |
| with regions, recent, inside targets | 253 | 7.89 | 10.61 | 16.05 | 1245.00 | 120.80 | 0.65 |

By pixel size and exam (all women):

| group | n | median c | median noise |
|---|---|---|---|
| px 0.065238, prior | 89 | 10.62 | 131.17 |
| px 0.065238, recent | 91 | 10.53 | 128.20 |
| px 0.07, prior | 213 | 14.79 | 112.59 |
| px 0.07, recent | 419 | 13.58 | 114.41 |

