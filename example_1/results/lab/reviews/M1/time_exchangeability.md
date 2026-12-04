# Reviewer M, round 1: exchangeability of the two exams and the two rules of time

Scripts: reviews/M1/time_prep.py (per image from /tmp/reviewM/cache with the delivered operator copy /tmp/reviewM/op), reviews/M1/time_analyse.py (all tables below; raw output /tmp/reviewM/time/analysis.md, B3 pairs /tmp/reviewM/time/b3_pairs.json). d = S_recent - S_prior throughout.

## B1 acquisition

Pixel size (data/<w>/<image>.json, pixel_size_mm) and image shape (rows x cols) of the four images of each woman; quantities collected by reviews/M1/time_prep.py, table printed by reviews/M1/time_analyse.py (section B1).

| woman | targets | px recent (CC/MLO) | px prior (CC/MLO) | shape CC recent | shape CC prior | shape MLO recent | shape MLO prior | differs |
|---|---|---|---|---|---|---|---|---|
| w01 | yes | 0.07/0.07 | 0.07/0.07 | 4096x3328 | 4096x3328 | 4096x3328 | 4096x3328 | - |
| w02 | yes | 0.07/0.07 | 0.07/0.07 | 4096x3328 | 3328x2560 | 4096x3328 | 3328x2560 | shape |
| w03 | yes | 0.07/0.07 | 0.07/0.07 | 4096x3328 | 4096x3328 | 4096x3328 | 4096x3328 | - |
| w04 | no | 0.07/0.07 | 0.07/0.07 | 4096x3328 | 4096x3328 | 4096x3328 | 4096x3328 | - |
| w05 | no | 0.07/0.07 | 0.07/0.07 | 4096x3328 | 4096x3328 | 4096x3328 | 4096x3328 | - |
| w06 | no | 0.07/0.07 | 0.07/0.07 | 4096x3328 | 4096x3328 | 4096x3328 | 4096x3328 | - |
| w07 | yes | 0.07/0.07 | 0.065238/0.065238 | 4096x3328 | 4096x3328 | 4096x3328 | 4096x3328 | pixel |
| w08 | yes | 0.07/0.07 | 0.07/0.07 | 4096x3328 | 4096x3328 | 4096x3328 | 4096x3328 | - |
| w09 | yes | 0.07/0.07 | 0.07/0.07 | 4096x3328 | 4096x3328 | 4096x3328 | 4096x3328 | - |
| w10 | no | 0.065238/0.065238 | 0.065238/0.065238 | 4096x3328 | 4096x3328 | 4096x3328 | 4096x3328 | - |
| w11 | yes | 0.065238/0.065238 | 0.065238/0.065238 | 4096x3328 | 4096x3328 | 4096x3328 | 4096x3328 | - |
| w12 | no | 0.065238/0.065238 | 0.065238/0.065238 | 4096x3328 | 4096x3328 | 4096x3328 | 4096x3328 | - |
| w13 | no | 0.07/0.07 | 0.07/0.07 | 4096x3328 | 4096x3328 | 4096x3328 | 4096x3328 | - |
| w14 | yes | 0.065238/0.065238 | 0.065238/0.065238 | 4096x3328 | 4096x3328 | 4096x3328 | 4096x3328 | - |
| w15 | yes | 0.07/0.07 | 0.07/0.07 | 4096x3328 | 4096x3328 | 4096x3328 | 4096x3328 | - |
| w16 | no | 0.07/0.07 | 0.07/0.07 | 4096x3328 | 4096x3328 | 4096x3328 | 4096x3328 | - |
| w17 | yes | 0.065238/0.065238 | 0.065238/0.065238 | 4096x3328 | 4096x3328 | 4096x3328 | 4096x3328 | - |
| w18 | yes | 0.07/0.07 | 0.07/0.07 | 3328x2560 | 4096x3328 | 3328x2560 | 4096x3328 | shape |
| w19 | yes | 0.07/0.07 | 0.07/0.07 | 4096x3328 | 4096x3328 | 4096x3328 | 4096x3328 | - |
| w20 | no | 0.07/0.07 | 0.07/0.07 | 4096x3328 | 4096x3328 | 4096x3328 | 4096x3328 | - |
| w21 | yes | 0.07/0.07 | 0.07/0.07 | 4096x3328 | 4084x3328 | 4096x3328 | 4084x3328 | shape |
| w22 | no | 0.07/0.07 | 0.07/0.07 | 4096x3328 | 4096x3328 | 4096x3328 | 4096x3328 | - |
| w23 | yes | 0.07/0.07 | 0.07/0.07 | 4096x3328 | 4096x3328 | 4096x3328 | 4096x3328 | - |
| w24 | no | 0.065238/0.065238 | 0.065238/0.065238 | 4096x3328 | 4096x3328 | 4096x3328 | 4096x3328 | - |
| w25 | yes | 0.07/0.07 | 0.07/0.07 | 4096x3328 | 4096x3328 | 4096x3328 | 4096x3328 | - |
| w26 | no | 0.07/0.07 | 0.07/0.07 | 4096x3328 | 4096x3328 | 4096x3328 | 4096x3328 | - |
| w27 | yes | 0.07/0.07 | 0.07/0.07 | 3328x2560 | 4096x3328 | 3328x2560 | 4096x3328 | shape |
| w28 | yes | 0.07/0.07 | 0.07/0.07 | 4096x3328 | 4096x3328 | 4096x3328 | 4096x3328 | - |
| w29 | no | 0.07/0.07 | 0.07/0.07 | 4096x3328 | 4096x3328 | 4096x3328 | 4096x3328 | - |
| w30 | no | 0.065238/0.065238 | 0.065238/0.065238 | 4096x3328 | 4096x3328 | 4096x3328 | 4096x3328 | - |
| w31 | yes | 0.07/0.07 | 0.07/0.07 | 4096x3328 | 4096x3328 | 4096x3328 | 4096x3328 | - |
| w32 | no | 0.07/0.07 | 0.07/0.07 | 4096x3328 | 4096x3328 | 4096x3328 | 4096x3328 | - |
| w33 | no | 0.07/0.07 | 0.07/0.07 | 4096x3328 | 4096x3328 | 4096x3328 | 4096x3328 | - |
| w34 | yes | 0.07/0.07 | 0.07/0.07 | 4096x3328 | 4096x3328 | 4096x3328 | 4096x3328 | - |
| w35 | no | 0.07/0.07 | 0.07/0.07 | 4096x3328 | 4096x3328 | 4096x3328 | 4096x3328 | - |
| w36 | no | 0.07/0.07 | 0.07/0.07 | 4096x3328 | 4096x3328 | 4096x3328 | 4096x3328 | - |
| w37 | no | 0.07/0.07 | 0.07/0.07 | 4096x3328 | 4096x3328 | 4096x3328 | 4096x3328 | - |
| w38 | no | 0.07/0.07 | 0.07/0.07 | 4096x3328 | 4096x3328 | 4096x3328 | 4096x3328 | - |

pixel size differs recent vs prior: 1 women ['w07'] (2 of 76 (woman, view) pairs); shape differs: 4 women ['w02', 'w18', 'w21', 'w27'] (8 pairs)

## B2 image statistics, recent vs prior (76 (woman, view) pairs)

For each of the 76 (woman, view) pairs, recent vs prior: the tail fit (N = number of grains of the cell with T_L >= 4, b) of particles.score for the 12 cells; the number of alive particles in the zone (dskin >= 6 mm) with S >= -3, >= 0, >= ln 12 (S after particles.evidence); geo['area']; the number of groups and the top group score of base.json 'groups'. Per-image quantities from the cache by reviews/M1/time_prep.py, paired statistics by reviews/M1/time_analyse.py (B2); sign test = scipy binomtest, ties dropped.

Entries: median of log(recent/prior) [log] or of recent - prior [diff] | #recent>prior / #pairs (ties) | two-sided sign test p (ties dropped).

| quantity | type | all | targets (19 w) | no targets (19 w) | equal px | different px | equal px & shape | different shape |
|---|---|---|---|---|---|---|---|---|
| N oct0 T8 | log | 0.01 \| 41/76 (0) \| 0.57 | -0.08 \| 10/38 (0) \| 0.0051 | 0.08 \| 31/38 (0) \| 0.00012 | 0.01 \| 40/74 (0) \| 0.56 | -0.01 \| 1/2 (0) \| 1 | 0.02 \| 40/66 (0) \| 0.11 | -0.17 \| 0/8 (0) \| 0.0078 |
| b oct0 T8 | log | -0.00 \| 37/76 (0) \| 0.91 | 0.02 \| 23/38 (0) \| 0.26 | -0.02 \| 14/38 (0) \| 0.14 | -0.01 \| 35/74 (0) \| 0.73 | 0.10 \| 2/2 (0) \| 0.5 | -0.01 \| 31/66 (0) \| 0.71 | 0.02 \| 4/8 (0) \| 1 |
| N oct0 T15 | log | 0.01 \| 40/76 (0) \| 0.73 | -0.04 \| 12/38 (0) \| 0.034 | 0.06 \| 28/38 (0) \| 0.0051 | 0.01 \| 39/74 (0) \| 0.73 | 0.04 \| 1/2 (0) \| 1 | 0.03 \| 39/66 (0) \| 0.18 | -0.07 \| 0/8 (0) \| 0.0078 |
| b oct0 T15 | log | -0.01 \| 31/76 (0) \| 0.14 | 0.00 \| 20/38 (0) \| 0.87 | -0.02 \| 11/38 (0) \| 0.014 | -0.01 \| 29/74 (0) \| 0.081 | 0.06 \| 2/2 (0) \| 0.5 | -0.01 \| 24/66 (0) \| 0.036 | 0.01 \| 5/8 (0) \| 0.73 |
| N oct0 T30 | log | 0.01 \| 41/76 (0) \| 0.57 | -0.04 \| 13/38 (0) \| 0.073 | 0.05 \| 28/38 (0) \| 0.0051 | 0.01 \| 39/74 (0) \| 0.73 | 0.05 \| 2/2 (0) \| 0.5 | 0.02 \| 38/66 (0) \| 0.27 | -0.06 \| 1/8 (0) \| 0.07 |
| b oct0 T30 | log | -0.00 \| 37/76 (0) \| 0.91 | 0.02 \| 29/38 (0) \| 0.0017 | -0.03 \| 8/38 (0) \| 0.00047 | -0.00 \| 35/74 (0) \| 0.73 | 0.07 \| 2/2 (0) \| 0.5 | -0.02 \| 27/66 (0) \| 0.18 | 0.06 \| 8/8 (0) \| 0.0078 |
| N oct1 T8 | log | -0.01 \| 37/76 (0) \| 0.91 | -0.02 \| 15/38 (0) \| 0.26 | 0.02 \| 22/38 (0) \| 0.42 | -0.01 \| 36/74 (0) \| 0.91 | 0.03 \| 1/2 (0) \| 1 | -0.00 \| 33/66 (0) \| 1 | -0.01 \| 3/8 (0) \| 0.73 |
| b oct1 T8 | log | -0.03 \| 28/76 (0) \| 0.029 | -0.07 \| 13/38 (0) \| 0.073 | -0.01 \| 15/38 (0) \| 0.26 | -0.03 \| 27/74 (0) \| 0.027 | -0.16 \| 1/2 (0) \| 1 | -0.03 \| 25/66 (0) \| 0.064 | -0.10 \| 2/8 (0) \| 0.29 |
| N oct1 T15 | log | 0.01 \| 39/76 (0) \| 0.91 | -0.01 \| 16/38 (0) \| 0.42 | 0.02 \| 23/38 (0) \| 0.26 | 0.01 \| 38/74 (0) \| 0.91 | 0.01 \| 1/2 (0) \| 1 | 0.01 \| 34/66 (0) \| 0.9 | 0.00 \| 4/8 (0) \| 1 |
| b oct1 T15 | log | -0.00 \| 38/76 (0) \| 1 | 0.01 \| 23/38 (0) \| 0.26 | -0.02 \| 15/38 (0) \| 0.26 | -0.00 \| 37/74 (0) \| 1 | 0.01 \| 1/2 (0) \| 1 | -0.01 \| 30/66 (0) \| 0.54 | 0.02 \| 7/8 (0) \| 0.07 |
| N oct1 T30 | log | -0.00 \| 37/76 (1) \| 1 | -0.01 \| 15/38 (0) \| 0.26 | 0.02 \| 22/38 (1) \| 0.32 | -0.00 \| 36/74 (1) \| 1 | 0.04 \| 1/2 (0) \| 1 | 0.01 \| 34/66 (1) \| 0.8 | -0.01 \| 2/8 (0) \| 0.29 |
| b oct1 T30 | log | -0.01 \| 33/76 (0) \| 0.3 | -0.00 \| 19/38 (0) \| 1 | -0.02 \| 14/38 (0) \| 0.14 | -0.01 \| 32/74 (0) \| 0.3 | 0.01 \| 1/2 (0) \| 1 | -0.02 \| 28/66 (0) \| 0.27 | 0.03 \| 4/8 (0) \| 1 |
| N oct2 T8 | log | 0.03 \| 43/76 (0) \| 0.3 | -0.01 \| 19/38 (0) \| 1 | 0.04 \| 24/38 (0) \| 0.14 | 0.03 \| 42/74 (0) \| 0.3 | -0.03 \| 1/2 (0) \| 1 | 0.04 \| 39/66 (0) \| 0.18 | -0.12 \| 3/8 (0) \| 0.73 |
| b oct2 T8 | log | 0.02 \| 40/76 (0) \| 0.73 | 0.02 \| 21/38 (0) \| 0.63 | -0.01 \| 19/38 (0) \| 1 | 0.02 \| 39/74 (0) \| 0.73 | 0.13 \| 1/2 (0) \| 1 | 0.02 \| 37/66 (0) \| 0.39 | -0.25 \| 2/8 (0) \| 0.29 |
| N oct2 T15 | log | -0.01 \| 35/76 (2) \| 0.73 | -0.01 \| 15/38 (2) \| 0.41 | 0.02 \| 20/38 (0) \| 0.87 | -0.01 \| 34/74 (2) \| 0.72 | -0.04 \| 1/2 (0) \| 1 | -0.00 \| 31/66 (2) \| 0.9 | -0.04 \| 3/8 (0) \| 0.73 |
| b oct2 T15 | log | 0.00 \| 38/76 (0) \| 1 | -0.03 \| 16/38 (0) \| 0.42 | 0.02 \| 22/38 (0) \| 0.42 | 0.00 \| 37/74 (0) \| 1 | 0.15 \| 1/2 (0) \| 1 | 0.01 \| 34/66 (0) \| 0.9 | -0.05 \| 3/8 (0) \| 0.73 |
| N oct2 T30 | log | 0.03 \| 40/76 (1) \| 0.64 | -0.01 \| 18/38 (1) \| 1 | 0.03 \| 22/38 (0) \| 0.42 | 0.02 \| 38/74 (1) \| 0.82 | 0.08 \| 2/2 (0) \| 0.5 | 0.02 \| 34/66 (1) \| 0.8 | -0.01 \| 4/8 (0) \| 1 |
| b oct2 T30 | log | -0.00 \| 33/76 (0) \| 0.3 | -0.02 \| 16/38 (0) \| 0.42 | -0.00 \| 17/38 (0) \| 0.63 | -0.00 \| 32/74 (0) \| 0.3 | 0.00 \| 1/2 (0) \| 1 | -0.00 \| 28/66 (0) \| 0.27 | 0.01 \| 4/8 (0) \| 1 |
| N oct3 T8 | log | 0.02 \| 39/76 (2) \| 0.73 | -0.05 \| 16/38 (1) \| 0.51 | 0.05 \| 23/38 (1) \| 0.19 | 0.02 \| 38/74 (2) \| 0.72 | -0.13 \| 1/2 (0) \| 1 | 0.02 \| 34/66 (2) \| 0.71 | -0.01 \| 4/8 (0) \| 1 |
| b oct3 T8 | log | 0.02 \| 42/76 (0) \| 0.42 | -0.02 \| 17/38 (0) \| 0.63 | 0.05 \| 25/38 (0) \| 0.073 | 0.02 \| 40/74 (0) \| 0.56 | 0.25 \| 2/2 (0) \| 0.5 | 0.03 \| 38/66 (0) \| 0.27 | -0.26 \| 2/8 (0) \| 0.29 |
| N oct3 T15 | log | -0.00 \| 38/76 (0) \| 1 | -0.01 \| 17/38 (0) \| 0.63 | 0.03 \| 21/38 (0) \| 0.63 | -0.00 \| 37/74 (0) \| 1 | -0.08 \| 1/2 (0) \| 1 | -0.00 \| 33/66 (0) \| 1 | 0.06 \| 4/8 (0) \| 1 |
| b oct3 T15 | log | 0.02 \| 40/76 (0) \| 0.73 | 0.02 \| 24/38 (0) \| 0.14 | -0.03 \| 16/38 (0) \| 0.42 | 0.01 \| 38/74 (0) \| 0.91 | 0.24 \| 2/2 (0) \| 0.5 | -0.01 \| 32/66 (0) \| 0.9 | 0.04 \| 6/8 (0) \| 0.29 |
| N oct3 T30 | log | 0.01 \| 39/76 (1) \| 0.82 | -0.01 \| 16/38 (1) \| 0.51 | 0.04 \| 23/38 (0) \| 0.26 | 0.01 \| 38/74 (1) \| 0.82 | 0.05 \| 1/2 (0) \| 1 | 0.01 \| 35/66 (1) \| 0.62 | -0.11 \| 3/8 (0) \| 0.73 |
| b oct3 T30 | log | 0.00 \| 39/76 (0) \| 0.91 | -0.01 \| 18/38 (0) \| 0.87 | 0.01 \| 21/38 (0) \| 0.63 | 0.00 \| 38/74 (0) \| 0.91 | 0.08 \| 1/2 (0) \| 1 | -0.01 \| 32/66 (0) \| 0.9 | 0.19 \| 6/8 (0) \| 0.29 |
| n particles S>=-3 (zone) | log | 0.07 \| 45/76 (2) \| 0.081 | 0.12 \| 25/38 (1) \| 0.047 | 0.02 \| 20/38 (1) \| 0.74 | 0.07 \| 44/74 (2) \| 0.076 | -0.08 \| 1/2 (0) \| 1 | 0.06 \| 38/66 (2) \| 0.17 | 0.12 \| 6/8 (0) \| 0.29 |
| n particles S>=0 (zone) | log | 0.15 \| 45/76 (6) \| 0.022 | 0.27 \| 28/38 (1) \| 0.0026 | 0.00 \| 17/38 (5) \| 1 | 0.14 \| 43/74 (6) \| 0.038 | 0.38 \| 2/2 (0) \| 0.5 | 0.11 \| 35/66 (6) \| 0.25 | 0.31 \| 8/8 (0) \| 0.0078 |
| n particles S>=ln12 (zone) | log | 0.14 \| 41/76 (14) \| 0.015 | 0.37 \| 27/38 (4) \| 0.00082 | 0.00 \| 14/38 (10) \| 1 | 0.13 \| 39/74 (14) \| 0.027 | 0.44 \| 2/2 (0) \| 0.5 | 0.00 \| 31/66 (14) \| 0.21 | 0.60 \| 8/8 (0) \| 0.0078 |
| breast area | log | 0.01 \| 41/76 (0) \| 0.57 | 0.01 \| 20/38 (0) \| 0.87 | 0.02 \| 21/38 (0) \| 0.63 | 0.01 \| 39/74 (0) \| 0.73 | 0.19 \| 2/2 (0) \| 0.5 | 0.01 \| 35/66 (0) \| 0.71 | 0.01 \| 4/8 (0) \| 1 |
| n groups (base.json) | diff | 0.00 \| 28/76 (39) \| 0.0026 | 1.00 \| 25/38 (10) \| 2.7e-05 | 0.00 \| 3/38 (29) \| 0.51 | 0.00 \| 26/74 (39) \| 0.006 | 1.00 \| 2/2 (0) \| 0.5 | 0.00 \| 21/66 (36) \| 0.043 | 1.00 \| 5/8 (3) \| 0.062 |
| top group score (0 if none) | diff | 0.00 \| 37/76 (26) \| 0.00094 | 2.54 \| 32/38 (2) \| 1.9e-06 | 0.00 \| 5/38 (24) \| 0.42 | 0.00 \| 35/74 (26) \| 0.0021 | 9.40 \| 2/2 (0) \| 0.5 | 0.00 \| 28/66 (25) \| 0.028 | 1.32 \| 7/8 (1) \| 0.016 |

## B3 score of one calcification in two exams, by direction of selection

The construction of work/scripts/time14.py re-run from the cache (reviews/M1/time_analyse.py, B3; its pairs() is a copy of time14's; source and other-exam particles = alive & S >= -3, no dskin condition, as in time11/time14), with the two directions of selection kept apart; the "pooled" rows count each physical pair (woman, view, recent particle, prior particle) once, as the lab did.

Columns: n | median d | quartiles | fraction d > 0 | 1.4826 median|d| (about 0) | 1.4826 MAD (about the median); d = S_recent - S_prior.
"inside" = the recent particle lies in region_mask of the recent image; a triple is inside when its 3 recent particles are inside, elsewhere when none is (mixed triples counted apart).

| direction | set | unit | n | median | quartiles | frac > 0 | 1.4826 med\|d\| | 1.4826 MAD |
|---|---|---|---|---|---|---|---|---|
| recent | all | pairs | 79 | 4.71 | 1.99 / 6.81 | 0.84 | 7.64 | 3.64 |
| recent | all | triple means | 28 | 4.66 | 2.93 / 5.89 | 0.93 | 6.91 | 2.18 |
| recent | inside target | pairs | 56 | 4.73 | 2.16 / 7.12 | 0.86 | 8.02 | 3.80 |
| recent | inside target | triple means | 20 | 4.66 | 2.93 / 6.13 | 1.00 | 6.91 | 2.59 |
| recent | elsewhere | pairs | 23 | 4.31 | 0.53 / 5.53 | 0.78 | 7.04 | 2.64 |
| recent | elsewhere | triple means | 8 | 4.51 | 1.90 / 5.25 | 0.75 | 6.69 | 1.94 |
| recent | women without targets | pairs | 6 | 0.96 | -1.75 / 4.30 | 0.50 | 4.73 | 5.00 |
| recent | women without targets | triple means | 2 | 1.44 | -0.35 / 3.24 | 0.50 | 5.33 | 5.33 |
| recent | (mixed triples: 0; triples 28; distinct pairs 79; women 9) | | | | | | | |
| prior | all | pairs | 15 | -1.99 | -6.27 / 3.98 | 0.40 | 9.28 | 7.16 |
| prior | all | triple means | 5 | -2.15 | -3.28 / -1.89 | 0.20 | 4.86 | 1.67 |
| prior | inside target | pairs | 3 | 9.17 | 6.94 / 15.38 | 1.00 | 13.60 | 6.64 |
| prior | inside target | triple means | 1 | 11.82 | 11.82 / 11.82 | 1.00 | 17.52 | 0.00 |
| prior | elsewhere | pairs | 12 | -3.14 | -6.41 / -0.38 | 0.25 | 7.19 | 5.05 |
| prior | elsewhere | triple means | 4 | -2.71 | -3.69 / -2.09 | 0.00 | 4.02 | 1.03 |
| prior | women without targets | pairs | 3 | -1.99 | -2.71 / -1.51 | 0.00 | 2.95 | 1.43 |
| prior | women without targets | triple means | 1 | -2.15 | -2.15 / -2.15 | 0.00 | 3.19 | 0.00 |
| prior | (mixed triples: 0; triples 5; distinct pairs 15; women 5) | | | | | | | |
| pooled | all | pairs | 87 | 4.49 | 1.16 / 6.81 | 0.80 | 7.69 | 3.91 |
| pooled | all | triple means | 33 | 4.58 | 0.97 / 5.86 | 0.82 | 6.87 | 3.04 |
| pooled | inside target | pairs | 58 | 4.73 | 2.19 / 7.24 | 0.86 | 8.02 | 3.80 |
| pooled | inside target | triple means | 21 | 4.69 | 3.13 / 6.63 | 1.00 | 6.95 | 2.88 |
| pooled | elsewhere | pairs | 29 | 4.00 | -1.99 / 5.53 | 0.69 | 7.24 | 4.68 |
| pooled | elsewhere | triple means | 12 | 0.68 | -2.43 / 5.00 | 0.50 | 5.42 | 5.87 |
| pooled | women without targets | pairs | 6 | 0.96 | -1.75 / 4.30 | 0.50 | 4.73 | 5.00 |
| pooled | women without targets | triple means | 3 | -2.15 | -2.15 / 1.44 | 0.33 | 3.19 | 0.00 |
| pooled | (mixed triples: 0; triples 33; distinct pairs 87; women 10) | | | | | | | |

distinct pairs: source=recent 79, source=prior 15, in both 7, pooled 87
triples: source=recent 28, source=prior 5; pooled triple means (time13 (1) construction, triples not deduplicated): n 33, median 4.58, 1.4826 median|.| 6.87
check against work/time14.txt (87 pairs, median 4.49, 1.4826 MAD 3.91): pairs 87, median 4.49, 1.4826 MAD 3.91, 1.4826 median|d| 7.69
median d over pairs: source=recent 4.71, source=prior -1.99 (pure selection bias under exchangeability predicts opposite signs, equal size)
pairs per (woman, view), source=recent: w03 CC 3, w09 MLO 3, w15 CC 10, w15 MLO 6, w17 CC 15, w17 MLO 3, w18 MLO 3, w19 MLO 3, w25 CC 22, w25 MLO 5, w30 CC 3 (no target), w35 MLO 3 (no target)
pairs per (woman, view), source=prior: w03 MLO 3, w14 CC 3, w18 MLO 3, w19 MLO 3, w30 CC 3 (no target)
median d over triple means: source=recent 4.66, source=prior -2.15

### candidate null spreads

| direction | pair set | single pairs: 1.4826 med\|d\| | single: 1.4826 MAD | triple means: 1.4826 med\|m\| | triple: 1.4826 MAD | ratio MAD(triple)/(MAD(single)/sqrt3) | implied rho | ratio med\|.\| version | implied rho |
|---|---|---|---|---|---|---|---|---|---|
| recent | all (pairs 79, triples 28) | 7.64 | 3.64 | 6.91 | 2.18 | 1.03 | 0.04 | 1.57 | 0.73 |
| recent | non-target (elsewhere) (pairs 23, triples 8) | 7.04 | 2.64 | 6.69 | 1.94 | 1.27 | 0.31 | 1.65 | 0.85 |
| prior | all (pairs 15, triples 5) | 9.28 | 7.16 | 4.86 | 1.67 | 0.40 | -0.42 | 0.91 | -0.09 |
| prior | non-target (elsewhere) (pairs 12, triples 4) | 7.19 | 5.05 | 4.02 | 1.03 | 0.35 | -0.44 | 0.97 | -0.03 |
| pooled | all (pairs 87, triples 33) | 7.69 | 3.91 | 6.87 | 3.04 | 1.35 | 0.41 | 1.55 | 0.70 |
| pooled | non-target (elsewhere) (pairs 29, triples 12) | 7.24 | 4.68 | 5.42 | 5.87 | 2.17 | 1.86 | 1.30 | 0.34 |

m0 = median d of the pooled non-target pairs = 4.00

## B4 rule (2) per recent group

Every recent group of base.json (63; all have single score >= 0): members recovered by re-running operator.analyse on the cache (groups identical to base.json), then temporal.constellation against the prior particles alive & S >= -3 of the same view, as operator.answer does; target = centroid within 2 mm of a region of region_mask (evalreg convention). Script reviews/M1/time_analyse.py (B4).

groups recomputed from the cache equal base.json groups: yes (63 recent groups in base.json, 63 with score >= 0)

Decision "old & not increased" = j == k, NFA_match <= 1 and z < 1.645. z = dS sqrt(k)/SD_S; z' = (dS - m0) sqrt(k)/SD_S, m0 = 4.00.
stable1 = removed by rule (1) already; ans = answer region in base.json; lab = agreement with work/time13.txt table (2) (- = not listed there).

| woman | view | target | score | k | s | matched j | NFA_match | dS | z 3.9 | z 7.2 | z 11.9 | z' 3.9 | z' 7.2 | z' 11.9 | stable1 | ans | lab |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| w01 | CC | T | 2.74 | 4 | 3.0 | 1 | 20 | 10.15 | 5.20 | 2.82 | 1.71 | 3.15 | 1.71 | 1.03 | - | yes | same |
| w01 | MLO | T | 2.47 | 3 | 0.0 | 1 | 6 | 5.37 | 2.39 | 1.29 | 0.78 | 0.61 | 0.33 | 0.20 | - | yes | same |
| w02 | CC | T | 0.39 | 5 | 0.0 | 2 | 18 | 7.48 | 4.29 | 2.32 | 1.40 | 1.99 | 1.08 | 0.65 | - | yes | same |
| w02 | MLO | T | 3.69 | 6 | -1.5 | 2 | 2.9 | 3.91 | 2.46 | 1.33 | 0.81 | -0.05 | -0.03 | -0.02 | - | yes | same |
| w02 | MLO | - | 3.72 | 16 | -3.0 | 2 | 23 | -0.14 | -0.14 | -0.08 | -0.05 | -4.24 | -2.30 | -1.39 | - | yes | same |
| w03 | CC | T | 1.59 | 6 | -3.0 | 2 | 4.3 | -6.52 | -4.10 | -2.22 | -1.34 | -6.61 | -3.58 | -2.16 | - | yes | same |
| w07 | CC | T | 6.56 | 6 | -1.5 | 3 | 0.46 | 3.60 | 2.26 | 1.23 | 0.74 | -0.25 | -0.13 | -0.08 | - | yes | same |
| w07 | MLO | T | 12.23 | 11 | -1.5 | 2 | 18 | 7.65 | 6.50 | 3.52 | 2.13 | 3.11 | 1.68 | 1.02 | - | yes | same |
| w08 | CC | T | 2.59 | 4 | -3.0 | 1 | 12 | 6.62 | 3.39 | 1.84 | 1.11 | 1.34 | 0.73 | 0.44 | - | yes | same |
| w08 | MLO | T | 1.03 | 3 | -3.0 | 1 | 9 | -20.95 | -9.30 | -5.04 | -3.05 | -11.08 | -6.00 | -3.63 | - | yes | same |
| w09 | CC | - | 2.41 | 7 | -3.0 | 3 | 3.6 | -0.70 | -0.48 | -0.26 | -0.16 | -3.19 | -1.73 | -1.04 | - | yes | same |
| w09 | MLO | T | 0.68 | 3 | 1.5 | 3 | 0.002 | 12.40 | 5.51 | 2.98 | 1.80 | 3.73 | 2.02 | 1.22 | - | yes | same |
| w10 | CC | - | 0.02 | 3 | -3.0 | 1 | 9 | -0.19 | -0.08 | -0.05 | -0.03 | -1.86 | -1.01 | -0.61 | - | - | - |
| w10 | MLO | - | 0.68 | 11 | -3.0 | 4 | 0.12 | -4.55 | -3.87 | -2.10 | -1.27 | -7.27 | -3.94 | -2.38 | - | yes | same |
| w11 | CC | T | 3.47 | 5 | -3.0 | 3 | 0.24 | -6.26 | -3.59 | -1.94 | -1.18 | -5.88 | -3.18 | -1.93 | - | yes | same |
| w12 | CC | - | 1.34 | 3 | 0.0 | 2 | 5.4 | 2.29 | 1.02 | 0.55 | 0.33 | -0.76 | -0.41 | -0.25 | - | yes | same |
| w14 | CC | T | 12.33 | 15 | -3.0 | 2 | 37 | 2.51 | 2.49 | 1.35 | 0.82 | -1.48 | -0.80 | -0.48 | - | yes | same |
| w14 | MLO | T | 2.62 | 7 | -1.5 | 4 | 0.0037 | 4.21 | 2.85 | 1.55 | 0.94 | 0.14 | 0.08 | 0.05 | - | yes | same |
| w14 | MLO | - | 1.10 | 6 | -1.5 | 1 | 1.2e+02 | 13.90 | 8.73 | 4.73 | 2.86 | 6.22 | 3.37 | 2.04 | - | yes | same |
| w14 | MLO | - | 1.19 | 4 | 3.0 | 2 | 3.3 | -1.53 | -0.78 | -0.42 | -0.26 | -2.83 | -1.53 | -0.93 | yes | - | same |
| w15 | CC | T | 11.72 | 15 | -3.0 | 9 | 1.7e-07 | 1.15 | 1.14 | 0.62 | 0.37 | -2.83 | -1.53 | -0.93 | - | yes | same |
| w15 | CC | - | 0.26 | 3 | -3.0 | 1 | 3 | 1.43 | 0.64 | 0.34 | 0.21 | -1.14 | -0.62 | -0.37 | - | - | - |
| w15 | MLO | T | 7.46 | 12 | -3.0 | 7 | 7.9e-06 | 1.28 | 1.14 | 0.62 | 0.37 | -2.41 | -1.31 | -0.79 | - | yes | same |
| w15 | MLO | - | 0.13 | 5 | -3.0 | 2 | 6.4 | 8.32 | 4.77 | 2.58 | 1.56 | 2.48 | 1.34 | 0.81 | - | - | - |
| w17 | CC | T | 1.77 | 9 | -3.0 | 4 | 4.7 | -3.81 | -2.93 | -1.59 | -0.96 | -6.00 | -3.25 | -1.97 | - | yes | same |
| w17 | MLO | T | 2.12 | 6 | -3.0 | 4 | 2.1 | -0.67 | -0.42 | -0.23 | -0.14 | -2.93 | -1.59 | -0.96 | - | yes | same |
| w17 | MLO | - | 0.76 | 13 | -1.5 | 4 | 14 | -0.61 | -0.56 | -0.30 | -0.18 | -4.26 | -2.31 | -1.40 | - | yes | same |
| w17 | MLO | T | 0.45 | 4 | -3.0 | 4 | 0.8 | 5.07 | 2.60 | 1.41 | 0.85 | 0.55 | 0.30 | 0.18 | yes | - | same |
| w18 | MLO | - | 1.08 | 3 | 4.5 | 2 | 0.7 | -3.52 | -1.56 | -0.85 | -0.51 | -3.34 | -1.81 | -1.09 | - | yes | same |
| w18 | MLO | T | 1.14 | 4 | -1.5 | 1 | 16 | 1.07 | 0.55 | 0.30 | 0.18 | -1.50 | -0.81 | -0.49 | - | yes | same |
| w19 | CC | T | 2.39 | 5 | 4.5 | 2 | 15 | 15.49 | 8.88 | 4.81 | 2.91 | 6.59 | 3.57 | 2.16 | - | yes | same |
| w19 | MLO | T | 7.65 | 11 | -1.5 | 4 | 3.3 | 11.32 | 9.62 | 5.21 | 3.15 | 6.22 | 3.37 | 2.04 | - | yes | same |
| w21 | CC | T | 1.93 | 11 | -3.0 | 2 | 32 | -0.69 | -0.59 | -0.32 | -0.19 | -3.98 | -2.16 | -1.31 | - | yes | same |
| w21 | MLO | T | 7.74 | 14 | -3.0 | 0 | inf | 0.00 | 0.00 | 0.00 | 0.00 | -3.83 | -2.08 | -1.26 | - | yes | same |
| w21 | MLO | - | 1.43 | 3 | 1.5 | 0 | inf | 0.00 | 0.00 | 0.00 | 0.00 | -1.78 | -0.96 | -0.58 | - | yes | same |
| w23 | CC | T | 5.39 | 9 | -1.5 | 2 | 0.46 | 4.23 | 3.25 | 1.76 | 1.07 | 0.18 | 0.10 | 0.06 | - | yes | same |
| w23 | MLO | T | 11.51 | 16 | -3.0 | 3 | 0.044 | 2.43 | 2.50 | 1.35 | 0.82 | -1.60 | -0.87 | -0.53 | - | yes | same |
| w23 | MLO | - | 2.23 | 8 | 3.0 | 2 | 9.1 | 6.51 | 4.72 | 2.56 | 1.55 | 1.82 | 0.99 | 0.60 | - | yes | same |
| w25 | CC | T | 13.36 | 17 | -1.5 | 5 | 0.59 | 2.77 | 2.93 | 1.59 | 0.96 | -1.30 | -0.70 | -0.43 | - | yes | same |
| w25 | CC | T | 4.46 | 14 | -1.5 | 7 | 0.0091 | 2.38 | 2.28 | 1.24 | 0.75 | -1.55 | -0.84 | -0.51 | - | yes | same |
| w25 | CC | - | 3.71 | 5 | 0.0 | 5 | 0.027 | 4.03 | 2.31 | 1.25 | 0.76 | 0.02 | 0.01 | 0.01 | yes | - | same |
| w25 | MLO | T | 6.89 | 10 | -1.5 | 3 | 2.5 | 2.59 | 2.10 | 1.14 | 0.69 | -1.14 | -0.62 | -0.37 | - | yes | same |
| w25 | MLO | T | 3.39 | 19 | -3.0 | 4 | 1.8 | -3.24 | -3.62 | -1.96 | -1.19 | -8.09 | -4.38 | -2.65 | - | yes | same |
| w27 | CC | T | 2.51 | 6 | -1.5 | 2 | 19 | 10.75 | 6.75 | 3.66 | 2.21 | 4.24 | 2.30 | 1.39 | - | yes | same |
| w27 | MLO | T | 0.87 | 3 | 4.5 | 2 | 0.35 | 7.63 | 3.39 | 1.83 | 1.11 | 1.61 | 0.87 | 0.53 | - | yes | same |
| w28 | CC | T | 4.42 | 8 | -3.0 | 1 | 40 | 1.30 | 0.94 | 0.51 | 0.31 | -1.96 | -1.06 | -0.64 | - | yes | same |
| w28 | CC | - | 1.04 | 9 | -3.0 | 2 | 2.1 | 4.79 | 3.69 | 2.00 | 1.21 | 0.61 | 0.33 | 0.20 | - | yes | same |
| w28 | MLO | T | 3.24 | 7 | -3.0 | 1 | 21 | 4.36 | 2.96 | 1.60 | 0.97 | 0.25 | 0.13 | 0.08 | - | yes | same |
| w30 | CC | - | 2.26 | 3 | 3.0 | 3 | 0.036 | -2.15 | -0.96 | -0.52 | -0.31 | -2.73 | -1.48 | -0.89 | - | - | same |
| w30 | MLO | - | 0.24 | 5 | -3.0 | 1 | 25 | -7.55 | -4.33 | -2.34 | -1.42 | -6.62 | -3.59 | -2.17 | - | - | - |
| w31 | CC | T | 0.43 | 3 | 3.0 | 1 | 15 | 12.09 | 5.37 | 2.91 | 1.76 | 3.59 | 1.95 | 1.18 | - | yes | same |
| w31 | MLO | - | 3.61 | 4 | -1.5 | 1 | 24 | 5.92 | 3.04 | 1.65 | 1.00 | 0.99 | 0.54 | 0.32 | - | yes | same |
| w31 | MLO | T | 0.43 | 3 | 6.0 | 1 | 12 | 22.72 | 10.09 | 5.46 | 3.31 | 8.31 | 4.50 | 2.72 | - | yes | same |
| w34 | CC | - | 1.95 | 16 | -3.0 | 4 | 5 | 0.97 | 1.00 | 0.54 | 0.33 | -3.10 | -1.68 | -1.02 | - | yes | same |
| w34 | CC | - | 1.33 | 3 | 3.0 | 2 | 0.49 | 0.11 | 0.05 | 0.03 | 0.02 | -1.73 | -0.94 | -0.57 | - | yes | same |
| w34 | CC | - | 0.41 | 4 | -3.0 | 1 | 32 | 1.23 | 0.63 | 0.34 | 0.21 | -1.42 | -0.77 | -0.46 | - | yes | same |
| w34 | MLO | T | 2.85 | 4 | 1.5 | 2 | 0.34 | 12.75 | 6.54 | 3.54 | 2.14 | 4.49 | 2.43 | 1.47 | - | yes | same |
| w35 | CC | - | 0.28 | 5 | -3.0 | 2 | 8.8 | 4.44 | 2.55 | 1.38 | 0.84 | 0.26 | 0.14 | 0.08 | - | - | - |
| w35 | MLO | - | 4.81 | 5 | -3.0 | 5 | 3.8e-07 | 2.65 | 1.52 | 0.82 | 0.50 | -0.77 | -0.42 | -0.25 | yes | - | same |
| w36 | MLO | - | 0.51 | 4 | -3.0 | 2 | 1.4 | -1.13 | -0.58 | -0.31 | -0.19 | -2.63 | -1.43 | -0.86 | - | - | same |
| w38 | CC | - | 1.26 | 3 | 3.0 | 1 | 12 | 16.33 | 7.25 | 3.93 | 2.38 | 5.48 | 2.97 | 1.79 | - | yes | same |
| w38 | CC | - | 0.67 | 3 | 1.5 | 3 | 0.069 | 0.05 | 0.02 | 0.01 | 0.01 | -1.75 | -0.95 | -0.57 | - | - | same |
| w38 | CC | - | 0.25 | 3 | 0.0 | 2 | 7.6 | 12.55 | 5.57 | 3.02 | 1.83 | 3.80 | 2.06 | 1.25 | - | - | - |

work/time13.txt table (2): 57 rows; matched to my groups by (woman, view, score): 57; identical k, j, NFA, dS: 57; different: []

### decision changes relative to the operator (SD_S 3.9, m0 = 0)

| case | groups whose decision changes | target? | stable by rule (1)? |
|---|---|---|---|
| SD_S 7.2, m0 = 0 | w17 MLO score 0.45 k 4 dS 5.07: removed (operator: kept) | T | yes |
| SD_S 7.2, m0 = 0 | w25 CC score 3.71 k 5 dS 4.03: removed (operator: kept) | no | yes |
| SD_S 11.9, m0 = 0 | w17 MLO score 0.45 k 4 dS 5.07: removed (operator: kept) | T | yes |
| SD_S 11.9, m0 = 0 | w25 CC score 3.71 k 5 dS 4.03: removed (operator: kept) | no | yes |
| SD_S 3.9, m0 = 4.00 | w17 MLO score 0.45 k 4 dS 5.07: removed (operator: kept) | T | yes |
| SD_S 3.9, m0 = 4.00 | w25 CC score 3.71 k 5 dS 4.03: removed (operator: kept) | no | yes |
| SD_S 7.2, m0 = 4.00 | w17 MLO score 0.45 k 4 dS 5.07: removed (operator: kept) | T | yes |
| SD_S 7.2, m0 = 4.00 | w25 CC score 3.71 k 5 dS 4.03: removed (operator: kept) | no | yes |
| SD_S 11.9, m0 = 4.00 | w09 MLO score 0.68 k 3 dS 12.40: removed (operator: kept) | T | no |
| SD_S 11.9, m0 = 4.00 | w17 MLO score 0.45 k 4 dS 5.07: removed (operator: kept) | T | yes |
| SD_S 11.9, m0 = 4.00 | w25 CC score 3.71 k 5 dS 4.03: removed (operator: kept) | no | yes |

### the eligible groups (j == k, NFA_match <= 1) under other null means m0

Entry: R = removed (old & not increased), K = kept by rule (2).

| group | target | dS | k | stable1 | SD 3.9, m0 0.00 (none) | SD 7.2, m0 0.00 (none) | SD 11.9, m0 0.00 (none) | SD 3.9, m0 4.00 (pooled non-target pairs) | SD 7.2, m0 4.00 (pooled non-target pairs) | SD 11.9, m0 4.00 (pooled non-target pairs) | SD 3.9, m0 4.31 (source=recent non-target pairs) | SD 7.2, m0 4.31 (source=recent non-target pairs) | SD 11.9, m0 4.31 (source=recent non-target pairs) | SD 3.9, m0 0.96 (pooled pairs of women without targets) | SD 7.2, m0 0.96 (pooled pairs of women without targets) | SD 11.9, m0 0.96 (pooled pairs of women without targets) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| w09 MLO 0.68 | T | 12.40 | 3 | - | K | K | K | K | K | R | K | K | R | K | K | K |
| w17 MLO 0.45 | T | 5.07 | 4 | yes | K | R | R | R | R | R | R | R | R | K | R | R |
| w25 CC 3.71 | no | 4.03 | 5 | yes | K | R | R | R | R | R | R | R | R | K | R | R |
| w30 CC 2.26 | no | -2.15 | 3 | - | R | R | R | R | R | R | R | R | R | R | R | R |
| w35 MLO 4.81 | no | 2.65 | 5 | yes | R | R | R | R | R | R | R | R | R | R | R | R |
| w38 CC 0.67 | no | 0.05 | 3 | - | R | R | R | R | R | R | R | R | R | R | R | R |

removed by rule (2) in the operator: [('w30', 'CC', 2.26, 'no'), ('w35', 'MLO', 4.81, 'no'), ('w38', 'CC', 0.67, 'no')]
all-matched with NFA_match <= 1 (eligible): [('w09', 'MLO', 0.68, 12.4, 'T'), ('w17', 'MLO', 0.45, 5.07, 'T'), ('w25', 'CC', 3.71, 4.03, 'no'), ('w30', 'CC', 2.26, -2.15, 'no'), ('w35', 'MLO', 4.81, 2.65, 'no'), ('w38', 'CC', 0.67, 0.05, 'no')]

## B5 rule (1): prior groups of the same view near each recent group

Nipple-frame distance (temporal.frame of each image) from each recent group centroid to every prior group of the same view in base.json, with the prior group scores. Script reviews/M1/time_analyse.py (B5).

Distances in the nipple frame (temporal.frame) between the recent group centroid and every prior group (base.json); listed as distance:score.

| woman | view | target | score | prior groups <= 15 mm | 15-20 mm | 20-30 mm | stable (prior >= within 15) | prior < within 15 |
|---|---|---|---|---|---|---|---|---|
| w01 | CC | T | 2.74 | - | - | - | - | - |
| w01 | MLO | T | 2.47 | - | - | - | - | - |
| w02 | CC | T | 0.39 | - | - | - | - | - |
| w02 | MLO | T | 3.69 | - | - | - | - | - |
| w02 | MLO | - | 3.72 | - | - | - | - | - |
| w03 | CC | T | 1.59 | - | - | - | - | - |
| w07 | CC | T | 6.56 | - | - | - | - | - |
| w07 | MLO | T | 12.23 | - | - | - | - | - |
| w08 | CC | T | 2.59 | - | - | - | - | - |
| w08 | MLO | T | 1.03 | - | - | - | - | - |
| w09 | CC | - | 2.41 | - | - | - | - | - |
| w09 | MLO | T | 0.68 | 3.5:0.17 | - | - | - | yes |
| w10 | CC | - | 0.02 | - | - | - | - | - |
| w10 | MLO | - | 0.68 | - | - | - | - | - |
| w11 | CC | T | 3.47 | 7.0:0.30 | - | - | - | yes |
| w12 | CC | - | 1.34 | - | - | - | - | - |
| w14 | CC | T | 12.33 | - | - | 26.4:0.19 | - | - |
| w14 | MLO | T | 2.62 | - | - | - | - | - |
| w14 | MLO | - | 1.10 | - | - | - | - | - |
| w14 | MLO | - | 1.19 | 14.8:2.36 | - | - | yes | - |
| w15 | CC | T | 11.72 | 14.9:7.25 | - | - | - | yes |
| w15 | CC | - | 0.26 | - | - | - | - | - |
| w15 | MLO | T | 7.46 | 11.2:4.90 | - | - | - | yes |
| w15 | MLO | - | 0.13 | - | - | - | - | - |
| w17 | CC | T | 1.77 | 7.1:0.73 | - | - | - | yes |
| w17 | MLO | T | 2.12 | - | 16.7:2.46 | - | - | - |
| w17 | MLO | - | 0.76 | - | - | - | - | - |
| w17 | MLO | T | 0.45 | 2.7:2.46 | - | - | yes | - |
| w18 | MLO | - | 1.08 | - | - | - | - | - |
| w18 | MLO | T | 1.14 | - | - | 23.7:0.84, 26.2:0.88 | - | - |
| w19 | CC | T | 2.39 | - | - | - | - | - |
| w19 | MLO | T | 7.65 | 8.4:0.76 | - | - | - | yes |
| w21 | CC | T | 1.93 | - | - | - | - | - |
| w21 | MLO | T | 7.74 | - | - | - | - | - |
| w21 | MLO | - | 1.43 | - | - | - | - | - |
| w23 | CC | T | 5.39 | - | - | - | - | - |
| w23 | MLO | T | 11.51 | - | - | - | - | - |
| w23 | MLO | - | 2.23 | - | - | - | - | - |
| w25 | CC | T | 13.36 | 7.1:0.74 | - | 27.5:0.40 | - | yes |
| w25 | CC | T | 4.46 | 5.8:0.40 | - | 26.0:3.73 | - | yes |
| w25 | CC | - | 3.71 | 7.7:3.73, 12.9:0.40 | - | - | yes | yes |
| w25 | MLO | T | 6.89 | - | - | 26.4:0.99 | - | - |
| w25 | MLO | T | 3.39 | - | 18.0:0.99 | - | - | - |
| w27 | CC | T | 2.51 | - | - | - | - | - |
| w27 | MLO | T | 0.87 | - | - | - | - | - |
| w28 | CC | T | 4.42 | - | - | - | - | - |
| w28 | CC | - | 1.04 | - | - | - | - | - |
| w28 | MLO | T | 3.24 | - | - | - | - | - |
| w30 | CC | - | 2.26 | 1.0:2.13 | - | - | - | yes |
| w30 | MLO | - | 0.24 | - | - | 28.0:0.51 | - | - |
| w31 | CC | T | 0.43 | - | - | - | - | - |
| w31 | MLO | - | 3.61 | - | - | - | - | - |
| w31 | MLO | T | 0.43 | - | - | - | - | - |
| w34 | CC | - | 1.95 | - | - | - | - | - |
| w34 | CC | - | 1.33 | - | - | - | - | - |
| w34 | CC | - | 0.41 | - | - | - | - | - |
| w34 | MLO | T | 2.85 | - | - | - | - | - |
| w35 | CC | - | 0.28 | - | - | - | - | - |
| w35 | MLO | - | 4.81 | 8.9:5.93 | - | - | yes | - |
| w36 | MLO | - | 0.51 | - | - | - | - | - |
| w38 | CC | - | 1.26 | - | - | - | - | - |
| w38 | CC | - | 0.67 | 5.3:0.52 | - | - | - | yes |
| w38 | CC | - | 0.25 | 4.9:0.21 | - | 26.8:0.52 | - | yes |

target groups: 36; with a prior group within 15 mm scoring >= (stable): 1; with a prior group within 15 mm scoring less: 8 (of which without any >= one: 8); with any prior group within 15 / 20 / 30 mm: 9 / 11 / 14
non-target groups: 27; with a prior group within 15 mm scoring >= (stable): 3; with a prior group within 15 mm scoring less: 4 (of which without any >= one: 3); with any prior group within 15 / 20 / 30 mm: 6 / 6 / 7

## Summary (factual)

1. Pixel size differs between the exams only for w07 (recent 0.07, prior 0.065238 mm; 2 of 76 pairs); image shape differs for w02, w18, w21, w27 (8 pairs; 3328x2560 vs 4096x3328, w21 prior 4084 rows). All five women have targets.
2. Over all 76 pairs, breast area and the 24 fit parameters show no recent/prior imbalance (sign-test p >= 0.14, except b oct1 T8: 28/76, p = 0.03). Split by target status, the finest octave moves in opposite directions: N oct0 T8 is larger in the recent exam in 31/38 pairs of women without targets (p = 1e-4) but only in 10/38 pairs of women with targets (p = 0.005). b oct0 T30 shows the same split (8/38, p = 5e-4 vs 29/38, p = 0.002).
3. Women with targets have more particles in the recent exam: S >= 0 in 28/38 pairs (p = 0.003); S >= ln 12 in 27/38 (p = 8e-4, median ratio 1.45). Women without targets do not (median log-ratio 0.00; p = 1), and their group count and top group score are higher in the recent exam in only 3/38 and 5/38 pairs (p = 0.5, 0.4). The 8 pairs with different shape have recent > prior for S >= ln 12 in 8/8 (p = 0.008).
4. B3 reproduces work/time14.txt exactly (87 pairs, median 4.49, 1.4826 MAD 3.91) and time13 (1) (33 triples, median 4.58, 1.4826 median|.| 6.87).
5. Source = recent: 28 triples, 79 pairs, median d = +4.71 (84 % > 0). Source = prior: 5 triples, 15 pairs, median d = -1.99 (40 % > 0). 7 pairs occur in both directions. The two medians have opposite signs but unequal sizes (4.71 vs 1.99). Of the 87 pooled pairs, 79 come from source = recent.
6. Composition: 58/87 pooled pairs lie inside target regions. 47 of the 79 source = recent pairs come from w25 CC (22), w17 CC (15) and w15 CC (10). Women without targets contribute 6 pairs (w30 CC, w35 MLO; median +0.96). The pooled non-target set (29 pairs, median +4.00) mixes source = recent pairs (23, median +4.31) with source = prior pairs (12, median -3.14).
7. Candidate null spreads for single pairs, written as 1.4826 median|d| / 1.4826 MAD: pooled all 7.69 / 3.91; pooled non-target 7.24 / 4.68; source = recent all 7.64 / 3.64; source = prior all 9.28 / 7.16. For triple means: pooled 6.87 / 3.04; source = recent 6.91 / 2.18.
8. Within-triple ratio (spread of triple means divided by spread of single pairs / sqrt 3): with the MAD it is 1.03 (source = recent) and 1.35 (pooled); with median|.| it is 1.57 and 1.55, i.e. implied correlation 0.73 and 0.70. Source = prior has only 5 triples.
9. B4 reproduces all 57 rows of work/time13.txt table (2) exactly (k, j, NFA_match, dS). 6 more groups (score < 0.3, not all matched) are not listed there.
10. 6 groups are eligible for rule (2) (j = k, NFA_match <= 1). Under every SD_S and m0 tried, rule (2) removes w30 CC, w35 MLO and w38 CC (all non-target).
11. w17 MLO (target) and w25 CC (non-target) switch to removed with SD_S = 7.2 or 11.9, or with m0 = 4.00 / 4.31; rule (1) already removes both. w09 MLO (target, an answer, not stable by rule (1)) switches to removed only with SD_S = 11.9 and m0 = 4.00 or 4.31.
12. B5: 9 of the 36 target groups have a prior group within 15 mm. For 1 (w17 MLO, 0.45 vs 2.46) the prior group scores at least as much; for the other 8 it scores less.
13. 6 of the 27 non-target groups have a prior group within 15 mm: for 3 it scores at least as much (w14 MLO, w25 CC, w35 MLO), for 4 it scores less (w25 CC has both). Within 30 mm the counts are 14 target and 7 non-target groups.
