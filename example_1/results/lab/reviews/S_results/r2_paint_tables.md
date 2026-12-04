# Reviewer S, round 2 -- paint (calcification strokes) vs. the operator's answers
Script: `reviews/S_scripts/r2_paint_tables.py` (stored organiser outputs `organiser_runs/round_{1,2}/outputs`, target files; no image pixels used).
## Definitions and how they differ from the lab's criterion
- Stroke = 8-connected component of `mc_mask`; diameter = 2*sqrt(pixel count/pi)*pixel_size_mm. Answered calcification = `mc` row with score >= `mc_threshold`; answered region = label k with `region_scores[k-1] >= region_threshold`.
- **Found (this review)**: a stroke is found if an answered calcification (coordinates rounded) lies within Euclidean distance 3 px of any pixel of the stroke (disc dilation, r = 3; sensitivity column with r = 1). One calcification can find several strokes if they are within 3 px of it.
- **Lab criterion** (`work/scripts/r2_eval.py`, `mcstats`): distance transform to the paint, threshold **4 px**, and each calcification is credited only to the **nearest** stroke (one stroke per answer). Diameter classes are the same formula. The lab ran it on its own pickled run (`eval_FINAL.txt`), not on the organiser outputs.
- A stroke is "inside a target region" if its centroid pixel lies in `region_mask` (target regions = 4-connected components of `region_mask`, as in the organiser matching). Region matching reproduces the organiser's rule (answer centroid inside or within 2 mm of the nearest target; each target found once, by the highest score).
- "On paint" for an answered calcification = within 3 px of a stroke.
## Check against the lab total (all 152 images)
Lab (`work/r2/eval_FINAL.txt`): `<0.3: 14/518 | 0.3-1: 324/536 | 1-1.5: 88/118 | >=1.5: 148/158 | answers on paint 648, away 658`.
| run | criterion | <0.3 | 0.3-1 | 1-1.5 | >=1.5 | answers on / off paint (3 px) |
|---|---|---|---|---|---|---|
| round_1 | lab criterion (4 px, nearest stroke) | 14/518 | 324/536 | 84/118 | 132/158 |  |
| round_1 | review r=3 px | 14/518 | 323/536 | 84/118 | 132/158 | 665 / 857 |
| round_1 | review r=1 px | 12/518 | 323/536 | 84/118 | 131/158 |  |
| round_2 | lab criterion (4 px, nearest stroke) | 14/518 | 324/536 | 88/118 | 148/158 |  |
| round_2 | review r=3 px | 14/518 | 323/536 | 88/118 | 148/158 | 640 / 666 |
| round_2 | review r=1 px | 12/518 | 322/536 | 88/118 | 148/158 |  |

Total strokes (8-connected components) 1330; rows in the target files' `mc` arrays 1004.
- Region matching round_1: 4 targets missed, 15 false answer regions on recent images; women disagreeing with `errors_by_woman.csv`: 0.
- Region matching round_2: 5 targets missed, 14 false answer regions on recent images; women disagreeing with `errors_by_woman.csv`: 0.

## T1. Strokes found, by diameter class x location x run

r1 = round_1, r2 = round_2. Found with the 3 px criterion; the 1 px columns show the sensitivity to the criterion.

| location | diameter mm | n strokes | r1 found (3px) | r1 frac | r1 found (1px) | r1 frac (1px) | r2 found (3px) | r2 frac | r2 found (1px) | r2 frac (1px) |
|---|---|---|---|---|---|---|---|---|---|---|
| recent, inside target region | <0.2 | 119 | 0 | 0.00 | 0 | 0.00 | 1 | 0.01 | 1 | 0.01 |
| recent, inside target region | 0.2-0.3 | 15 | 4 | 0.27 | 3 | 0.20 | 4 | 0.27 | 3 | 0.20 |
| recent, inside target region | 0.3-0.5 | 82 | 52 | 0.63 | 52 | 0.63 | 56 | 0.68 | 56 | 0.68 |
| recent, inside target region | 0.5-0.7 | 67 | 41 | 0.61 | 41 | 0.61 | 47 | 0.70 | 47 | 0.70 |
| recent, inside target region | 0.7-1.0 | 52 | 40 | 0.77 | 40 | 0.77 | 40 | 0.77 | 40 | 0.77 |
| recent, inside target region | 1.0-1.5 | 30 | 22 | 0.73 | 22 | 0.73 | 22 | 0.73 | 22 | 0.73 |
| recent, inside target region | 1.5-2.5 | 20 | 19 | 0.95 | 19 | 0.95 | 20 | 1.00 | 20 | 1.00 |
| recent, inside target region | >=2.5 | 2 | 1 | 0.50 | 1 | 0.50 | 2 | 1.00 | 2 | 1.00 |
| recent, outside target regions | <0.2 | 150 | 3 | 0.02 | 2 | 0.01 | 3 | 0.02 | 2 | 0.01 |
| recent, outside target regions | 0.2-0.3 | 13 | 1 | 0.08 | 1 | 0.08 | 1 | 0.08 | 1 | 0.08 |
| recent, outside target regions | 0.3-0.5 | 46 | 21 | 0.46 | 21 | 0.46 | 19 | 0.41 | 19 | 0.41 |
| recent, outside target regions | 0.5-0.7 | 42 | 21 | 0.50 | 21 | 0.50 | 20 | 0.48 | 20 | 0.48 |
| recent, outside target regions | 0.7-1.0 | 56 | 39 | 0.70 | 39 | 0.70 | 39 | 0.70 | 39 | 0.70 |
| recent, outside target regions | 1.0-1.5 | 42 | 31 | 0.74 | 31 | 0.74 | 32 | 0.76 | 32 | 0.76 |
| recent, outside target regions | 1.5-2.5 | 58 | 52 | 0.90 | 52 | 0.90 | 54 | 0.93 | 54 | 0.93 |
| recent, outside target regions | >=2.5 | 13 | 11 | 0.85 | 10 | 0.77 | 13 | 1.00 | 13 | 1.00 |
| prior | <0.2 | 200 | 1 | 0.01 | 1 | 0.01 | 1 | 0.01 | 1 | 0.01 |
| prior | 0.2-0.3 | 21 | 5 | 0.24 | 5 | 0.24 | 4 | 0.19 | 4 | 0.19 |
| prior | 0.3-0.5 | 64 | 37 | 0.58 | 37 | 0.58 | 34 | 0.53 | 34 | 0.53 |
| prior | 0.5-0.7 | 61 | 37 | 0.61 | 37 | 0.61 | 35 | 0.57 | 35 | 0.57 |
| prior | 0.7-1.0 | 66 | 35 | 0.53 | 35 | 0.53 | 33 | 0.50 | 32 | 0.48 |
| prior | 1.0-1.5 | 46 | 31 | 0.67 | 31 | 0.67 | 34 | 0.74 | 34 | 0.74 |
| prior | 1.5-2.5 | 50 | 36 | 0.72 | 36 | 0.72 | 44 | 0.88 | 44 | 0.88 |
| prior | >=2.5 | 15 | 13 | 0.87 | 13 | 0.87 | 15 | 1.00 | 15 | 1.00 |

## T2. Target regions (39)

Strokes "inside" = centroid in the region. Answered calcifications inside = rounded position in the region; on paint = within 3 px of a stroke. Score = score of the answer region that finds the target (blank if missed).

| woman | view | target | centroid row | centroid col | eq. diam mm | n strokes | stroke diam Q1 | median | Q3 | n strokes >=0.2mm | r1 strokes found | r2 strokes found | r1 answered mc in region | r1 of which on paint | r2 answered mc in region | r2 of which on paint | r1 region found | r1 score | r2 region found | r2 score |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| w01 | CC | 1 | 2135 | 2956 | 15.4 | 3 | 0.77 | 0.88 | 1.35 | 3 | 2 | 2 | 4 | 3 | 4 | 2 | yes | 4.14 | yes | 2.07 |
| w01 | MLO | 1 | 1447 | 2738 | 17.0 | 3 | 0.12 | 0.16 | 1.12 | 1 | 1 | 1 | 3 | 3 | 2 | 2 | yes | 4.14 | no |  |
| w02 | CC | 1 | 1549 | 583 | 13.6 | 5 | 0.63 | 0.68 | 1.06 | 4 | 3 | 4 | 4 | 3 | 5 | 4 | yes | 3.11 | yes | 5.87 |
| w02 | MLO | 1 | 1953 | 514 | 14.5 | 5 | 0.66 | 0.67 | 0.69 | 4 | 3 | 3 | 6 | 3 | 9 | 3 | yes | 3.11 | yes | 5.87 |
| w03 | CC | 1 | 1223 | 296 | 12.6 | 3 | 0.78 | 0.91 | 1.39 | 3 | 2 | 2 | 6 | 4 | 6 | 3 | yes | 0.99 | yes | 0.32 |
| w03 | MLO | 1 | 1826 | 1086 | 13.7 | 3 | 0.36 | 0.63 | 1.02 | 2 | 1 | 1 | 1 | 1 | 1 | 1 | no |  | no |  |
| w07 | CC | 1 | 1656 | 244 | 14.5 | 4 | 0.52 | 0.74 | 1.11 | 3 | 3 | 3 | 7 | 6 | 7 | 6 | yes | 5.96 | yes | 5.45 |
| w07 | MLO | 1 | 2608 | 107 | 13.8 | 6 | 0.66 | 0.66 | 0.66 | 6 | 6 | 6 | 11 | 6 | 11 | 6 | yes | 11.63 | yes | 10.56 |
| w08 | CC | 1 | 2801 | 1233 | 17.6 | 5 | 0.19 | 0.61 | 0.83 | 3 | 3 | 3 | 4 | 4 | 3 | 3 | yes | 2.97 | no |  |
| w08 | MLO | 1 | 2645 | 1339 | 17.5 | 2 | 1.37 | 1.48 | 1.60 | 2 | 1 | 2 | 3 | 3 | 5 | 5 | yes | 2.97 | yes | 2.79 |
| w09 | CC | 1 | 888 | 233 | 21.9 | 4 | 0.71 | 1.07 | 1.52 | 4 | 2 | 4 | 2 | 2 | 4 | 4 | no |  | no |  |
| w09 | MLO | 1 | 2046 | 450 | 19.4 | 2 | 1.51 | 1.60 | 1.69 | 2 | 2 | 2 | 3 | 3 | 3 | 2 | yes | 0.08 | yes | 0.23 |
| w11 | CC | 1 | 2524 | 827 | 14.5 | 2 | 1.13 | 1.47 | 1.81 | 2 | 1 | 1 | 5 | 4 | 6 | 5 | yes | 2.87 | yes | 4.36 |
| w11 | MLO | 1 | 2024 | 972 | 16.2 | 3 | 0.88 | 0.94 | 1.12 | 3 | 0 | 0 | 0 | 0 | 1 | 0 | no |  | no |  |
| w14 | CC | 1 | 1962 | 424 | 16.7 | 3 | 0.79 | 0.81 | 0.88 | 3 | 2 | 2 | 15 | 2 | 13 | 2 | yes | 13.44 | yes | 17.72 |
| w14 | MLO | 1 | 2674 | 333 | 16.5 | 7 | 0.74 | 0.79 | 0.90 | 6 | 5 | 5 | 7 | 5 | 15 | 7 | yes | 13.44 | yes | 17.72 |
| w15 | CC | 1 | 1411 | 2454 | 17.7 | 25 | 0.11 | 0.33 | 0.41 | 15 | 9 | 11 | 16 | 14 | 16 | 14 | yes | 11.12 | yes | 10.48 |
| w15 | MLO | 1 | 1748 | 2279 | 23.8 | 21 | 0.11 | 0.43 | 0.54 | 14 | 11 | 12 | 14 | 14 | 15 | 14 | yes | 6.86 | yes | 7.19 |
| w17 | CC | 1 | 1651 | 1460 | 21.6 | 6 | 0.78 | 0.78 | 0.95 | 6 | 5 | 4 | 17 | 7 | 13 | 6 | yes | 3.63 | yes | 5.96 |
| w17 | MLO | 1 | 2508 | 1362 | 19.5 | 6 | 0.78 | 0.89 | 1.01 | 6 | 4 | 3 | 12 | 6 | 10 | 5 | yes | 3.63 | yes | 5.96 |
| w18 | CC | 1 | 1439 | 2031 | 14.2 | 1 | 3.54 | 3.54 | 3.54 | 1 | 0 | 1 | 1 | 0 | 1 | 1 | no |  | yes | 0.13 |
| w18 | MLO | 1 | 1983 | 2219 | 11.9 | 3 | 0.23 | 0.32 | 1.82 | 2 | 2 | 1 | 4 | 4 | 1 | 1 | yes | 0.53 | yes | 0.13 |
| w19 | CC | 1 | 995 | 3285 | 8.0 | 11 | 0.08 | 0.49 | 0.65 | 6 | 5 | 5 | 5 | 5 | 5 | 5 | yes | 8.92 | yes | 1.77 |
| w19 | MLO | 1 | 1285 | 3011 | 23.6 | 7 | 0.65 | 0.84 | 0.93 | 6 | 5 | 5 | 12 | 7 | 11 | 6 | yes | 8.92 | yes | 2.81 |
| w21 | CC | 1 | 1267 | 495 | 15.2 | 27 | 0.11 | 0.39 | 0.51 | 17 | 8 | 8 | 9 | 8 | 9 | 8 | yes | 8.37 | yes | 8.03 |
| w21 | MLO | 1 | 1946 | 436 | 16.0 | 32 | 0.11 | 0.29 | 0.45 | 18 | 12 | 12 | 14 | 14 | 14 | 14 | yes | 8.37 | yes | 8.03 |
| w23 | CC | 1 | 1358 | 2463 | 22.9 | 10 | 0.72 | 1.01 | 1.16 | 8 | 8 | 8 | 9 | 9 | 11 | 10 | yes | 15.55 | yes | 15.17 |
| w23 | MLO | 1 | 1805 | 2142 | 21.6 | 11 | 0.78 | 1.35 | 1.62 | 9 | 9 | 9 | 17 | 16 | 15 | 14 | yes | 15.55 | yes | 15.17 |
| w25 | CC | 1 | 1928 | 806 | 19.6 | 40 | 0.22 | 0.39 | 0.46 | 31 | 16 | 15 | 18 | 17 | 17 | 16 | yes | 18.78 | yes | 19.19 |
| w25 | CC | 2 | 2365 | 1101 | 18.0 | 30 | 0.11 | 0.18 | 0.50 | 14 | 9 | 11 | 11 | 11 | 15 | 14 | yes | 10.13 | yes | 5.32 |
| w25 | MLO | 1 | 2257 | 891 | 15.5 | 34 | 0.14 | 0.35 | 0.42 | 21 | 13 | 15 | 13 | 13 | 16 | 15 | yes | 18.78 | yes | 19.19 |
| w25 | MLO | 2 | 2586 | 986 | 20.0 | 40 | 0.16 | 0.38 | 0.54 | 23 | 9 | 13 | 9 | 9 | 13 | 13 | yes | 15.37 | yes | 5.32 |
| w27 | CC | 1 | 1800 | 1799 | 13.1 | 4 | 0.48 | 0.61 | 0.63 | 3 | 2 | 2 | 7 | 2 | 7 | 2 | yes | 2.85 | yes | 3.37 |
| w27 | MLO | 1 | 2176 | 1499 | 10.8 | 3 | 0.63 | 0.68 | 0.85 | 3 | 1 | 2 | 3 | 1 | 5 | 2 | yes | 2.85 | yes | 3.37 |
| w28 | CC | 1 | 2141 | 607 | 17.7 | 3 | 0.70 | 0.74 | 1.14 | 3 | 3 | 3 | 8 | 3 | 7 | 3 | yes | 6.59 | yes | 5.48 |
| w28 | MLO | 1 | 2230 | 877 | 21.7 | 3 | 1.03 | 1.34 | 1.46 | 3 | 3 | 3 | 7 | 6 | 5 | 4 | yes | 6.59 | yes | 5.48 |
| w31 | CC | 1 | 1634 | 2672 | 20.5 | 4 | 0.67 | 0.87 | 0.96 | 3 | 3 | 3 | 3 | 3 | 3 | 3 | yes | 0.47 | yes | 0.42 |
| w31 | MLO | 1 | 2652 | 2577 | 18.4 | 3 | 0.91 | 1.13 | 1.16 | 3 | 3 | 3 | 3 | 3 | 3 | 3 | yes | 0.47 | yes | 0.42 |
| w34 | MLO | 1 | 2183 | 1477 | 14.7 | 3 | 0.41 | 0.70 | 0.81 | 2 | 2 | 2 | 4 | 3 | 4 | 3 | yes | 4.18 | yes | 3.09 |

## T3. Answered regions on recent images in round_2 that found no target (14)

| woman | view | answer label | centroid row | centroid col | score | answered mc in region | of which on paint | strokes in region (centroid) | of which >=0.2mm |
|---|---|---|---|---|---|---|---|---|---|
| w02 | MLO | 2 | 225 | 481 | 0.66 | 6 | 0 | 0 | 0 |
| w09 | CC | 1 | 1812 | 1464 | 0.90 | 5 | 0 | 0 | 0 |
| w12 | CC | 1 | 1332 | 2607 | 0.63 | 4 | 0 | 0 | 0 |
| w12 | CC | 2 | 3320 | 2846 | 0.13 | 3 | 0 | 0 | 0 |
| w12 | MLO | 1 | 2566 | 2646 | 0.63 | 3 | 0 | 0 | 0 |
| w13 | CC | 1 | 3089 | 56 | 2.05 | 9 | 0 | 0 | 0 |
| w14 | MLO | 2 | 2759 | 1058 | 0.63 | 3 | 2 | 4 | 4 |
| w17 | MLO | 2 | 1501 | 1854 | 0.18 | 6 | 1 | 1 | 1 |
| w23 | CC | 2 | 2466 | 1165 | 0.88 | 11 | 7 | 3 | 3 |
| w23 | CC | 3 | 1987 | 1229 | 1.35 | 1 | 0 | 0 | 0 |
| w23 | MLO | 2 | 2616 | 951 | 1.35 | 5 | 4 | 5 | 5 |
| w25 | MLO | 3 | 2599 | 1100 | 1.25 | 8 | 8 | 12 | 7 |
| w28 | CC | 2 | 2184 | 128 | 0.65 | 12 | 0 | 0 | 0 |
| w34 | CC | 1 | 2069 | 1566 | 3.09 | 1 | 0 | 0 | 0 |

## T4. Painted groups outside target regions on recent images

Strokes >= 0.2 mm with centroid outside every target region, single linkage on centroids at 5 mm; groups of >= 3 strokes. "r2 answered mc on these strokes" = number of the group's strokes found (3 px) in round_2. Answer / sub-threshold region "within 5 mm" = centroid of the operator region within 5 mm of a stroke centroid of the group.

**15 painted groups** (in 7 women); round_2 answers **3** of them with a region above threshold (in 3 women); 0 more have only a below-threshold region nearby.

| woman | view | centroid row | centroid col | n strokes | extent mm | median stroke diam mm | max stroke diam mm | r2 answered mc on these strokes | r2 answer region within 5 mm | r2 answer score | r2 sub-threshold region within 5 mm | r2 best sub-threshold score |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| w12 | MLO | 1625 | 2383 | 5 | 2.3 | 0.47 | 0.53 | 0 | no |  | no |  |
| w12 | MLO | 2555 | 3061 | 4 | 4.9 | 0.70 | 0.74 | 2 | no |  | no |  |
| w14 | CC | 2296 | 1387 | 3 | 2.1 | 0.75 | 0.77 | 2 | no |  | no |  |
| w14 | MLO | 2761 | 1065 | 4 | 4.1 | 0.78 | 1.15 | 3 | yes | 0.63 | no |  |
| w15 | CC | 2952 | 2787 | 4 | 3.8 | 0.67 | 1.55 | 0 | no |  | no |  |
| w15 | CC | 2157 | 2687 | 6 | 9.3 | 0.41 | 0.70 | 0 | no |  | no |  |
| w15 | CC | 2145 | 2860 | 3 | 4.9 | 1.29 | 1.56 | 0 | no |  | no |  |
| w15 | MLO | 2117 | 3266 | 8 | 6.0 | 0.44 | 0.98 | 1 | no |  | no |  |
| w21 | MLO | 3061 | 1313 | 3 | 0.9 | 0.56 | 0.68 | 2 | no |  | no |  |
| w21 | MLO | 1741 | 537 | 3 | 4.8 | 0.41 | 0.46 | 2 | no |  | no |  |
| w21 | MLO | 2447 | 243 | 3 | 5.1 | 0.49 | 0.57 | 1 | no |  | no |  |
| w23 | MLO | 2614 | 951 | 5 | 13.6 | 1.23 | 2.65 | 4 | yes | 1.35 | no |  |
| w25 | CC | 2122 | 1235 | 4 | 2.5 | 0.42 | 0.59 | 2 | no |  | no |  |
| w25 | MLO | 2530 | 1156 | 4 | 4.7 | 0.53 | 0.56 | 3 | yes | 1.25 | no |  |
| w34 | MLO | 2919 | 1594 | 3 | 1.5 | 0.65 | 0.81 | 2 | no |  | no |  |

## T5. Per woman: strokes >= 0.2 mm and round_2 answered calcifications (on paint / off paint, 3 px)

| woman | CC_recent strokes>=0.2 | MLO_recent strokes>=0.2 | CC_prior strokes>=0.2 | MLO_prior strokes>=0.2 | CC_recent r2 mc on/off paint | MLO_recent r2 mc on/off paint | CC_prior r2 mc on/off paint | MLO_prior r2 mc on/off paint |
|---|---|---|---|---|---|---|---|---|
| w01 | 3 | 1 | 0 | 0 | 2/5 | 2/1 | 0/1 | 0/1 |
| w02 | 4 | 4 | 0 | 0 | 4/5 | 3/16 | 0/1 | 0/1 |
| w03 | 3 | 3 | 0 | 1 | 3/7 | 2/8 | 0/11 | 0/19 |
| w04 | 0 | 0 | 0 | 0 | 0/0 | 0/0 | 0/1 | 0/1 |
| w05 | 0 | 0 | 0 | 1 | 0/0 | 0/7 | 0/7 | 0/1 |
| w06 | 0 | 0 | 0 | 0 | 0/5 | 0/4 | 0/4 | 0/4 |
| w07 | 5 | 9 | 2 | 3 | 8/2 | 9/9 | 2/2 | 3/4 |
| w08 | 6 | 5 | 6 | 3 | 6/4 | 8/1 | 4/14 | 3/3 |
| w09 | 4 | 2 | 3 | 3 | 4/9 | 2/4 | 4/3 | 3/4 |
| w10 | 5 | 3 | 5 | 3 | 5/2 | 3/4 | 5/1 | 3/6 |
| w11 | 9 | 7 | 6 | 8 | 6/1 | 1/5 | 1/6 | 3/5 |
| w12 | 7 | 16 | 15 | 6 | 0/10 | 3/7 | 3/3 | 2/4 |
| w13 | 0 | 0 | 0 | 0 | 0/9 | 0/1 | 0/0 | 0/0 |
| w14 | 13 | 19 | 10 | 15 | 5/14 | 12/20 | 2/14 | 4/13 |
| w15 | 38 | 24 | 26 | 20 | 17/3 | 15/5 | 11/2 | 13/8 |
| w16 | 1 | 1 | 1 | 1 | 1/3 | 1/4 | 1/3 | 1/3 |
| w17 | 9 | 9 | 6 | 4 | 9/11 | 8/19 | 3/10 | 3/8 |
| w18 | 9 | 11 | 7 | 7 | 9/0 | 10/1 | 7/1 | 7/3 |
| w19 | 8 | 8 | 2 | 3 | 7/3 | 8/11 | 2/0 | 3/5 |
| w20 | 1 | 0 | 1 | 1 | 1/2 | 0/1 | 1/3 | 1/2 |
| w21 | 23 | 38 | 14 | 15 | 16/6 | 30/2 | 10/3 | 10/14 |
| w22 | 1 | 1 | 1 | 1 | 1/2 | 1/2 | 0/5 | 1/5 |
| w23 | 14 | 15 | 2 | 1 | 20/7 | 20/3 | 3/1 | 1/8 |
| w24 | 1 | 1 | 3 | 4 | 1/0 | 1/3 | 2/3 | 3/2 |
| w25 | 54 | 51 | 23 | 11 | 37/6 | 35/5 | 18/7 | 9/3 |
| w26 | 2 | 2 | 3 | 2 | 0/2 | 0/1 | 5/1 | 0/3 |
| w27 | 6 | 6 | 3 | 4 | 5/7 | 5/6 | 3/1 | 3/1 |
| w28 | 7 | 7 | 5 | 4 | 7/21 | 8/6 | 4/6 | 2/6 |
| w29 | 0 | 0 | 0 | 0 | 0/1 | 0/1 | 0/0 | 0/1 |
| w30 | 1 | 0 | 3 | 5 | 0/5 | 0/5 | 2/3 | 2/3 |
| w31 | 3 | 3 | 0 | 0 | 3/0 | 3/4 | 0/5 | 0/7 |
| w32 | 2 | 0 | 1 | 0 | 1/0 | 0/2 | 0/0 | 0/1 |
| w33 | 5 | 5 | 5 | 5 | 5/1 | 5/0 | 5/4 | 5/0 |
| w34 | 4 | 6 | 4 | 3 | 5/3 | 6/2 | 4/5 | 3/5 |
| w35 | 4 | 6 | 3 | 5 | 4/3 | 6/2 | 2/4 | 4/2 |
| w36 | 2 | 2 | 2 | 3 | 1/0 | 2/6 | 1/7 | 2/5 |
| w37 | 4 | 1 | 3 | 2 | 3/5 | 1/7 | 0/4 | 2/4 |
| w38 | 7 | 7 | 7 | 7 | 9/2 | 9/3 | 7/0 | 8/1 |
| total | 265 | 273 | 172 | 151 | 205/166 | 219/188 | 112/146 | 104/166 |
