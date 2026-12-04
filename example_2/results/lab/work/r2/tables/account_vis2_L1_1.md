# Error account vs session layouts: `work/r2/runs/vis2_L1_1/dev.npz`

Threshold: 0.0. Evaluation: work/lib/evalmines.py count(). Layout: work/r2/layout/layouts.pkl (built from the boxes; analysis only). Tolerance for "on a site": 0.5 x frame AT size (layout-predicted).

## 1. Error counts

| | AP missed | AT missed | answers on no box | total |
|---|---|---|---|---|
| morning | 23 | 108 | 26 | 157 |
| noon | 100 | 50 | 24 | 174 |
| afternoon | 72 | 80 | 21 | 173 |
| all | 195 | 238 | 71 | 504 |

## 2. Answers on no box, by layout category

| category | morning | noon | afternoon | all |
|---|---|---|---|---|
| (a) on a site unboxed in this frame, site boxed in >= 5 frames | 7 | 1 | 0 | 8 |
| (a) on a site unboxed in this frame, site boxed in < 5 frames | 10 | 0 | 0 | 10 |
| (a0) near a site that is boxed in this frame (off-box / duplicate) | 0 | 0 | 0 | 0 |
| (b) on no site of the layout | 8 | 20 | 16 | 44 |
| (c) frame not registered | 1 | 3 | 5 | 9 |

In registered frames: 62 answers on no box; 18 of them on a site unboxed in that frame; 18 within 0.5 AT of some site.

### (a) answers on unboxed sites, by site

| site | class | boxed in frames | answers | frames |
|---|---|---|---|---|
| morning:16 (116) | ap_metal | 4 | 8 | f0006 f0021 f0026 f0032 f0058 f0065 f0071 f0072 |
| morning:5 (105) | at_plastic | 44 | 4 | f0066 f0067 f0068 f0070 |
| morning:18 (118) | ap_metal | 9 | 2 | f0020 f0021 |
| morning:22 (122) | ap_metal | 3 | 2 | f0072 f0074 |
| morning:9 (109) | at_plastic | 51 | 1 | f0066 |
| noon:15 (215) | ap_metal | 27 | 1 | f0076 |

### (b) answers on no site (listed individually)

| frame | y | x | score | nearest site | dist to nearest site (AT) | frame AT px |
|---|---|---|---|---|---|---|
| f0013 | 381 | 26 | 0.38 | morning:6 | 12.69 | 24.9 |
| f0014 | 405 | 190 | 1.54 | morning:12 | 5.43 | 25.1 |
| f0033 | 445 | 198 | 0.61 | morning:12 | 5.76 | 19.0 |
| f0043 | 24 | 478 | 2.91 | morning:7 | 27.35 | 15.6 |
| f0043 | 500 | 264 | 0.53 | morning:5 | 0.69 | 15.6 |
| f0059 | 417 | 400 | 0.77 | morning:6 | 1.89 | 28.5 |
| f0061 | 281 | 122 | 0.04 | morning:12 | 8.52 | 19.0 |
| f0071 | 258 | 559 | 0.44 | morning:18 | 4.51 | 54.1 |
| f0077 | 369 | 37 | 2.95 | noon:9 | 4.50 | 42.0 |
| f0081 | 153 | 199 | 0.78 | noon:0 | 1.88 | 48.3 |
| f0081 | 275 | 185 | 0.54 | noon:0 | 1.15 | 48.3 |
| f0086 | 232 | 56 | 0.94 | noon:6 | 7.03 | 42.5 |
| f0087 | 221 | 4 | 0.07 | noon:6 | 6.87 | 47.5 |
| f0095 | 120 | 615 | 2.15 | noon:6 | 0.80 | 47.4 |
| f0097 | 117 | 248 | 2.07 | noon:0 | 5.65 | 51.7 |
| f0101 | 426 | 253 | 1.50 | noon:6 | 7.07 | 24.8 |
| f0108 | 231 | 520 | 0.43 | noon:17 | 8.81 | 26.5 |
| f0117 | 180 | 604 | 0.47 | noon:0 | 14.81 | 20.0 |
| f0120 | 117 | 416 | 0.79 | noon:12 | 1.78 | 17.3 |
| f0122 | 373 | 389 | 1.80 | noon:12 | 0.88 | 17.5 |
| f0124 | 400 | 317 | 0.29 | noon:12 | 1.75 | 18.2 |
| f0125 | 362 | 545 | 0.08 | noon:5 | 17.74 | 18.5 |
| f0126 | 320 | 39 | 2.28 | noon:0 | 15.20 | 18.3 |
| f0133 | 75 | 586 | 0.42 | noon:5 | 26.12 | 14.7 |
| f0137 | 320 | 518 | 0.34 | noon:13 | 14.49 | 14.2 |
| f0143 | 217 | 92 | 0.14 | noon:6 | 1.53 | 29.7 |
| f0149 | 399 | 420 | 0.31 | noon:12 | 1.50 | 14.7 |
| f0158 | 403 | 153 | 0.39 | noon:0 | 5.25 | 48.8 |
| f0161 | 208 | 525 | 0.66 | afternoon:17 | 4.07 | 48.9 |
| f0162 | 208 | 512 | 2.85 | afternoon:17 | 4.06 | 47.5 |
| f0172 | 383 | 481 | 0.11 | afternoon:17 | 11.16 | 27.2 |
| f0173 | 216 | 600 | 2.32 | afternoon:13 | 13.65 | 26.4 |
| f0173 | 177 | 547 | 0.41 | afternoon:17 | 11.60 | 26.4 |
| f0173 | 201 | 40 | 0.31 | afternoon:15 | 1.80 | 26.4 |
| f0185 | 135 | 118 | 0.07 | afternoon:9 | 17.33 | 11.1 |
| f0187 | 167 | 311 | 3.59 | afternoon:18 | 1.07 | 11.2 |
| f0189 | 455 | 56 | 0.68 | afternoon:13 | 29.38 | 11.2 |
| f0197 | 122 | 571 | 4.63 | afternoon:17 | 53.20 | 5.8 |
| f0197 | 46 | 545 | 1.44 | afternoon:11 | 47.42 | 5.8 |
| f0201 | 334 | 360 | 2.63 | afternoon:18 | 1.19 | 25.5 |
| f0206 | 58 | 24 | 1.88 | afternoon:5 | 16.47 | 17.6 |
| f0213 | 324 | 372 | 2.25 | afternoon:10 | 2.67 | 48.4 |
| f0213 | 215 | 557 | 0.72 | afternoon:10 | 2.29 | 48.4 |
| f0213 | 15 | 585 | 0.70 | afternoon:1 | 2.59 | 48.4 |

### (a0) and (c) answers

| frame | category | y | x | score | nearest site | dist (AT) |
|---|---|---|---|---|---|---|
| f0009 | c_unregistered | 149 | 11 | 0.29 |  |  |
| f0085 | c_unregistered | 296 | 187 | 1.06 |  |  |
| f0098 | c_unregistered | 207 | 232 | 0.64 |  |  |
| f0131 | c_unregistered | 282 | 542 | 0.49 |  |  |
| f0178 | c_unregistered | 305 | 33 | 0.03 |  |  |
| f0191 | c_unregistered | 384 | 541 | 0.33 |  |  |
| f0216 | c_unregistered | 280 | 425 | 1.55 |  |  |
| f0217 | c_unregistered | 510 | 283 | 0.42 |  |  |
| f0217 | c_unregistered | 399 | 566 | 0.14 |  |  |

## 3. Misses per physical object

433 missed boxes in total; 406 on a layout site, 27 on boxes without a site (unregistered frame or unmatched box). Cumulative share is of all missed boxes. Full table: `account_vis2_L1_1_objects.tsv`.

| session | site | class | boxes | missed | cum. share | med half-size missed px | med half-size found px |
|---|---|---|---|---|---|---|---|
| morning | morning:10 (110) | at_metal | 50 | 34 | 0.08 | 8.246 | 11.995 |
| noon | noon:15 (215) | ap_metal | 27 | 23 | 0.13 | 5.196 | 7.606 |
| noon | noon:9 (209) | at_plastic | 42 | 22 | 0.18 | 7.961 | 16.096 |
| morning | morning:6 (106) | at_plastic | 45 | 20 | 0.23 | 8.115 | 12.990 |
| morning | morning:11 (111) | at_metal | 48 | 19 | 0.27 | 7.984 | 12.369 |
| noon | noon:3 (203) | ap_plastic | 39 | 16 | 0.31 | 3.871 | 7.246 |
| noon | noon:1 (201) | ap_plastic | 39 | 15 | 0.34 | 2.739 | 6.084 |
| noon | noon:4 (204) | ap_plastic | 39 | 14 | 0.38 | 4.937 | 7.714 |
| afternoon | afternoon:13 (313) | at_plastic | 31 | 14 | 0.41 | 5.953 | 14.195 |
| afternoon | afternoon:15 (315) | at_metal | 32 | 14 | 0.44 | 4.987 | 9.873 |
| afternoon | afternoon:4 (304) | at_plastic | 21 | 13 | 0.47 | 10.223 | 20.869 |
| morning | morning:7 (107) | at_plastic | 45 | 12 | 0.50 | 7.211 | 10.247 |
| noon | noon:2 (202) | ap_plastic | 30 | 12 | 0.53 | 3.569 | 5.990 |
| noon | noon:14 (214) | at_plastic | 36 | 12 | 0.55 | 11.239 | 12.619 |
| afternoon | afternoon:0 (300) | ap_plastic | 13 | 12 | 0.58 | 4.987 | 7.500 |
| afternoon | afternoon:8 (308) | ap_metal | 14 | 12 | 0.61 | 4.743 | 7.996 |
| morning | morning:9 (109) | at_plastic | 51 | 10 | 0.63 | 8.116 | 12.990 |
| morning | morning:12 (112) | ap_plastic | 15 | 10 | 0.66 | 6.362 | 7.348 |
| afternoon | afternoon:2 (302) | ap_plastic | 20 | 10 | 0.68 | 3.000 | 6.363 |
| noon | noon:16 (216) | at_plastic | 30 | 9 | 0.70 | 8.216 | 12.247 |
| afternoon | afternoon:3 (303) | at_plastic | 14 | 9 | 0.72 | 8.746 | 12.227 |
| afternoon | afternoon:12 (312) | at_plastic | 30 | 9 | 0.74 | 6.245 | 13.248 |
| afternoon | afternoon:14 (314) | ap_plastic | 29 | 9 | 0.76 | 6.245 | 12.874 |
| noon | noon:0 (200) | ap_metal | 27 | 8 | 0.78 | 3.621 | 6.245 |
| afternoon | afternoon:20 (320) | ap_metal | 7 | 7 | 0.80 | 5.408 |  |
| morning | morning:18 (118) | ap_metal | 9 | 5 | 0.81 | 6.745 | 10.723 |
| afternoon | afternoon:1 (301) | ap_plastic | 11 | 5 | 0.82 | 4.387 | 4.872 |
| afternoon | afternoon:16 (316) | ap_metal | 13 | 5 | 0.83 | 5.477 | 9.247 |
| afternoon | afternoon:9 (309) | at_plastic | 28 | 4 | 0.84 | 3.921 | 7.623 |
| afternoon | afternoon:10 (310) | at_plastic | 22 | 4 | 0.85 | 4.328 | 7.194 |
| afternoon | afternoon:11 (311) | at_plastic | 31 | 4 | 0.86 | 4.345 | 9.747 |
| morning | morning:5 (105) | at_plastic | 44 | 3 | 0.87 | 6.245 | 10.954 |
| morning | morning:15 (115) | at_plastic | 3 | 3 | 0.87 | 8.944 |  |
| afternoon | afternoon:17 (317) | ap_plastic | 13 | 3 | 0.88 | 4.583 | 6.826 |
| morning | morning:8 (108) | at_plastic | 51 | 2 | 0.88 | 7.972 | 10.223 |
| morning | morning:21 (121) | ap_metal | 6 | 2 | 0.89 | 8.291 | 8.500 |
| noon | noon:17 (217) | at_metal | 30 | 2 | 0.89 | 6.953 | 8.732 |
| noon | noon:18 (218) | ap_plastic | 2 | 2 | 0.90 | 3.514 |  |
| noon | noon:20 (220) | ap_metal | 2 | 2 | 0.90 | 1.984 |  |
| afternoon | afternoon:5 (305) | at_plastic | 20 | 2 | 0.91 | 6.122 | 11.737 |
| morning | morning:4 (104) | at_plastic | 46 | 1 | 0.91 | 6.633 | 8.367 |
| morning | morning:14 (114) | at_plastic | 1 | 1 | 0.91 | 7.483 |  |
| morning | morning:16 (116) | ap_metal | 4 | 1 | 0.91 | 5.500 | 8.646 |
| morning | morning:17 (117) | ap_plastic | 1 | 1 | 0.92 | 8.485 |  |
| morning | morning:19 (119) | at_plastic | 1 | 1 | 0.92 | 8.155 |  |
| morning | morning:20 (120) | at_plastic | 1 | 1 | 0.92 | 6.344 |  |
| morning | morning:23 (123) | at_metal | 1 | 1 | 0.92 | 11.906 |  |
| noon | noon:7 (207) | at_metal | 50 | 1 | 0.93 | 14.832 | 12.460 |
| noon | noon:8 (208) | at_plastic | 47 | 1 | 0.93 | 13.200 | 12.476 |
| noon | noon:10 (210) | at_plastic | 41 | 1 | 0.93 | 5.050 | 8.941 |
| noon | noon:13 (213) | at_plastic | 41 | 1 | 0.93 | 5.745 | 10.210 |
| afternoon | afternoon:18 (318) | ap_plastic | 1 | 1 | 0.94 | 4.743 |  |
| afternoon | afternoon:19 (319) | ap_plastic | 1 | 1 | 0.94 | 6.124 |  |
| morning | NO_SITE | - | 23 | 4 | | | |
| noon | NO_SITE | - | 30 | 9 | | | |
| afternoon | NO_SITE | - | 38 | 14 | | | |

Sites with at least one miss: 53 of 66. Sites never missed: 13.

## 4. Distinct physical objects behind each miss cell

| session | class | missed boxes | of which on a site | distinct sites | top site (misses) | top-3 share | boxes without site |
|---|---|---|---|---|---|---|---|
| morning | AP | 23 | 20 | 6 | morning:12 (10) | 0.74 | 3 |
| noon | AP | 100 | 92 | 8 | noon:15 (23) | 0.54 | 8 |
| afternoon | AP | 72 | 65 | 12 | afternoon:0 (12) | 0.44 | 7 |
| all | AP | 195 | 177 | 26 | noon:15 (23) | 0.28 | 18 |
| morning | AT | 108 | 107 | 13 | morning:10 (34) | 0.68 | 1 |
| noon | AT | 50 | 49 | 8 | noon:9 (22) | 0.86 | 1 |
| afternoon | AT | 80 | 73 | 10 | afternoon:15 (14) | 0.51 | 7 |
| all | AT | 238 | 229 | 31 | morning:10 (34) | 0.32 | 9 |

By box class (fine):

| session | box class | missed | distinct sites |
|---|---|---|---|
| morning | ap_metal | 12 | 4 |
| morning | ap_plastic | 11 | 2 |
| morning | at_metal | 54 | 4 |
| morning | at_plastic | 54 | 11 |
| noon | ap_metal | 33 | 3 |
| noon | ap_plastic | 67 | 7 |
| noon | at_metal | 2 | 1 |
| noon | at_plastic | 48 | 7 |
| afternoon | ap_metal | 28 | 5 |
| afternoon | ap_plastic | 44 | 11 |
| afternoon | at_metal | 6 | 3 |
| afternoon | at_plastic | 74 | 10 |
