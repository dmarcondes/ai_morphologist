# Error account vs session layouts: `work/r2/runs/vis2_P2D/dev.npz`

Threshold: 0.0. Evaluation: work/lib/evalmines.py count(). Layout: work/r2/layout/layouts.pkl (built from the boxes; analysis only). Tolerance for "on a site": 0.5 x frame AT size (layout-predicted).

## 1. Error counts

| | AP missed | AT missed | answers on no box | total |
|---|---|---|---|---|
| morning | 21 | 71 | 51 | 143 |
| noon | 80 | 9 | 14 | 103 |
| afternoon | 34 | 27 | 19 | 80 |
| all | 135 | 107 | 84 | 326 |

## 2. Answers on no box, by layout category

| category | morning | noon | afternoon | all |
|---|---|---|---|---|
| (a) on a site unboxed in this frame, site boxed in >= 5 frames | 9 | 1 | 4 | 14 |
| (a) on a site unboxed in this frame, site boxed in < 5 frames | 13 | 2 | 0 | 15 |
| (a0) near a site that is boxed in this frame (off-box / duplicate) | 0 | 0 | 0 | 0 |
| (b) on no site of the layout | 24 | 10 | 12 | 46 |
| (c) frame not registered | 5 | 1 | 3 | 9 |

In registered frames: 75 answers on no box; 29 of them on a site unboxed in that frame; 29 within 0.5 AT of some site.

### (a) answers on unboxed sites, by site

| site | class | boxed in frames | answers | frames |
|---|---|---|---|---|
| morning:16 (116) | ap_metal | 4 | 11 | f0006 f0020 f0021 f0023 f0026 f0037 f0038 f0058 f0065 f0071 f0072 |
| morning:5 (105) | at_plastic | 44 | 5 | f0043 f0066 f0067 f0068 f0070 |
| morning:18 (118) | ap_metal | 9 | 2 | f0030 f0057 |
| morning:22 (122) | ap_metal | 3 | 2 | f0072 f0074 |
| noon:20 (220) | ap_metal | 2 | 2 | f0095 f0143 |
| afternoon:20 (320) | ap_metal | 7 | 2 | f0171 f0172 |
| morning:9 (109) | at_plastic | 51 | 1 | f0066 |
| morning:12 (112) | ap_plastic | 15 | 1 | f0065 |
| noon:15 (215) | ap_metal | 27 | 1 | f0147 |
| afternoon:5 (305) | at_plastic | 20 | 1 | f0187 |
| afternoon:17 (317) | ap_plastic | 13 | 1 | f0207 |

### (b) answers on no site (listed individually)

| frame | y | x | score | nearest site | dist to nearest site (AT) | frame AT px |
|---|---|---|---|---|---|---|
| f0006 | 394 | 326 | 0.52 | morning:2 | 0.99 | 54.4 |
| f0007 | 286 | 300 | 2.52 | morning:2 | 0.95 | 55.0 |
| f0008 | 79 | 282 | 1.14 | morning:11 | 0.88 | 51.5 |
| f0008 | 93 | 297 | 0.52 | morning:11 | 0.93 | 51.5 |
| f0011 | 67 | 413 | 2.49 | morning:7 | 16.07 | 23.5 |
| f0011 | 511 | 211 | 0.36 | morning:6 | 8.31 | 23.5 |
| f0013 | 0 | 444 | 1.07 | morning:7 | 15.87 | 24.9 |
| f0014 | 398 | 183 | 0.97 | morning:12 | 5.82 | 25.1 |
| f0015 | 322 | 0 | 1.11 | morning:6 | 12.61 | 26.2 |
| f0015 | 424 | 160 | 0.13 | morning:12 | 5.92 | 26.2 |
| f0032 | 117 | 556 | 0.24 | morning:12 | 5.69 | 27.2 |
| f0032 | 0 | 366 | 0.01 | morning:4 | 0.81 | 27.2 |
| f0040 | 0 | 215 | 0.62 | morning:1 | 0.78 | 19.2 |
| f0043 | 29 | 483 | 15.84 | morning:7 | 27.19 | 15.6 |
| f0043 | 193 | 394 | 0.48 | morning:7 | 15.30 | 15.6 |
| f0043 | 0 | 429 | 0.07 | morning:7 | 27.71 | 15.6 |
| f0044 | 145 | 380 | 0.53 | morning:7 | 15.32 | 15.3 |
| f0058 | 232 | 393 | 1.99 | morning:1 | 3.30 | 28.8 |
| f0058 | 143 | 255 | 0.30 | morning:0 | 2.11 | 28.8 |
| f0060 | 90 | 551 | 0.59 | morning:12 | 5.60 | 28.4 |
| f0069 | 71 | 311 | 0.83 | morning:7 | 14.85 | 15.9 |
| f0072 | 428 | 324 | 0.78 | morning:2 | 1.14 | 53.6 |
| f0073 | 347 | 320 | 2.77 | morning:2 | 1.01 | 53.6 |
| f0074 | 220 | 297 | 0.10 | morning:2 | 0.89 | 53.8 |
| f0076 | 219 | 218 | 0.40 | noon:12 | 1.56 | 36.7 |
| f0081 | 275 | 185 | 0.37 | noon:0 | 1.15 | 48.3 |
| f0081 | 511 | 0 | 0.20 | noon:5 | 7.00 | 48.3 |
| f0092 | 0 | 0 | 3.47 | noon:12 | 4.78 | 53.7 |
| f0096 | 244 | 197 | 0.68 | noon:5 | 5.49 | 48.3 |
| f0097 | 117 | 248 | 2.44 | noon:0 | 5.65 | 51.7 |
| f0107 | 323 | 595 | 2.02 | noon:17 | 7.68 | 26.3 |
| f0117 | 208 | 392 | 0.15 | noon:0 | 5.67 | 20.0 |
| f0143 | 302 | 422 | 1.11 | noon:0 | 5.68 | 29.7 |
| f0158 | 407 | 151 | 1.09 | noon:0 | 5.34 | 48.8 |
| f0160 | 231 | 552 | 3.78 | afternoon:17 | 4.00 | 50.0 |
| f0161 | 208 | 525 | 4.68 | afternoon:17 | 4.07 | 48.9 |
| f0161 | 330 | 215 | 1.11 | afternoon:16 | 2.38 | 48.9 |
| f0162 | 206 | 509 | 5.52 | afternoon:17 | 4.03 | 47.5 |
| f0162 | 324 | 211 | 0.84 | afternoon:16 | 2.36 | 47.5 |
| f0163 | 119 | 484 | 1.29 | afternoon:17 | 4.03 | 45.1 |
| f0176 | 501 | 448 | 0.17 | afternoon:3 | 15.81 | 26.5 |
| f0196 | 354 | 501 | 0.81 | afternoon:17 | 57.83 | 5.9 |
| f0196 | 299 | 620 | 0.24 | afternoon:17 | 63.95 | 5.9 |
| f0197 | 122 | 571 | 5.48 | afternoon:17 | 53.20 | 5.8 |
| f0197 | 48 | 547 | 2.25 | afternoon:11 | 47.78 | 5.8 |
| f0213 | 327 | 367 | 0.91 | afternoon:10 | 2.78 | 48.4 |

### (a0) and (c) answers

| frame | category | y | x | score | nearest site | dist (AT) |
|---|---|---|---|---|---|---|
| f0009 | c_unregistered | 148 | 15 | 1.44 |  |  |
| f0009 | c_unregistered | 379 | 524 | 0.15 |  |  |
| f0012 | c_unregistered | 103 | 415 | 3.41 |  |  |
| f0012 | c_unregistered | 509 | 142 | 0.25 |  |  |
| f0075 | c_unregistered | 102 | 317 | 1.41 |  |  |
| f0098 | c_unregistered | 511 | 437 | 0.75 |  |  |
| f0216 | c_unregistered | 280 | 425 | 4.43 |  |  |
| f0217 | c_unregistered | 509 | 286 | 7.51 |  |  |
| f0217 | c_unregistered | 400 | 565 | 3.75 |  |  |

## 3. Misses per physical object

242 missed boxes in total; 223 on a layout site, 19 on boxes without a site (unregistered frame or unmatched box). Cumulative share is of all missed boxes. Full table: `account_vis2_P2D_objects.tsv`.

| session | site | class | boxes | missed | cum. share | med half-size missed px | med half-size found px |
|---|---|---|---|---|---|---|---|
| morning | morning:10 (110) | at_metal | 50 | 31 | 0.13 | 7.746 | 12.000 |
| noon | noon:15 (215) | ap_metal | 27 | 26 | 0.24 | 5.244 | 7.000 |
| noon | noon:1 (201) | ap_plastic | 39 | 15 | 0.30 | 2.739 | 6.084 |
| morning | morning:6 (106) | at_plastic | 45 | 11 | 0.34 | 7.714 | 11.864 |
| noon | noon:4 (204) | ap_plastic | 39 | 11 | 0.39 | 4.899 | 7.681 |
| morning | morning:11 (111) | at_metal | 48 | 10 | 0.43 | 6.845 | 11.090 |
| noon | noon:3 (203) | ap_plastic | 39 | 9 | 0.47 | 3.742 | 6.122 |
| afternoon | afternoon:14 (314) | ap_plastic | 29 | 8 | 0.50 | 5.872 | 12.757 |
| morning | morning:9 (109) | at_plastic | 51 | 7 | 0.53 | 7.000 | 12.869 |
| morning | morning:7 (107) | at_plastic | 45 | 6 | 0.55 | 7.873 | 9.987 |
| morning | morning:21 (121) | ap_metal | 6 | 6 | 0.58 | 8.291 |  |
| noon | noon:2 (202) | ap_plastic | 30 | 6 | 0.60 | 3.121 | 5.589 |
| afternoon | afternoon:2 (302) | ap_plastic | 20 | 6 | 0.63 | 2.500 | 5.372 |
| afternoon | afternoon:0 (300) | ap_plastic | 13 | 5 | 0.65 | 5.000 | 4.739 |
| morning | morning:12 (112) | ap_plastic | 15 | 4 | 0.67 | 5.906 | 7.246 |
| morning | morning:18 (118) | ap_metal | 9 | 4 | 0.68 | 7.114 | 10.198 |
| noon | noon:0 (200) | ap_metal | 27 | 4 | 0.70 | 2.475 | 5.500 |
| noon | noon:17 (217) | at_metal | 30 | 4 | 0.71 | 6.334 | 8.983 |
| afternoon | afternoon:8 (308) | ap_metal | 14 | 4 | 0.73 | 4.622 | 5.098 |
| afternoon | afternoon:9 (309) | at_plastic | 28 | 4 | 0.75 | 3.921 | 7.623 |
| noon | noon:9 (209) | at_plastic | 42 | 3 | 0.76 | 7.937 | 9.487 |
| afternoon | afternoon:12 (312) | at_plastic | 30 | 3 | 0.77 | 5.745 | 8.660 |
| afternoon | afternoon:15 (315) | at_metal | 32 | 3 | 0.79 | 3.000 | 7.246 |
| afternoon | afternoon:20 (320) | ap_metal | 7 | 3 | 0.80 | 3.464 | 5.555 |
| morning | morning:8 (108) | at_plastic | 51 | 2 | 0.81 | 8.580 | 10.223 |
| noon | noon:18 (218) | ap_plastic | 2 | 2 | 0.81 | 3.514 |  |
| noon | noon:20 (220) | ap_metal | 2 | 2 | 0.82 | 1.984 |  |
| afternoon | afternoon:1 (301) | ap_plastic | 11 | 2 | 0.83 | 4.106 | 5.000 |
| afternoon | afternoon:4 (304) | at_plastic | 21 | 2 | 0.84 | 6.978 | 15.232 |
| afternoon | afternoon:10 (310) | at_plastic | 22 | 2 | 0.85 | 4.123 | 6.925 |
| afternoon | afternoon:11 (311) | at_plastic | 31 | 2 | 0.86 | 4.077 | 8.660 |
| afternoon | afternoon:13 (313) | at_plastic | 31 | 2 | 0.86 | 4.282 | 8.944 |
| morning | morning:3 (103) | at_plastic | 51 | 1 | 0.87 | 7.984 | 8.609 |
| morning | morning:14 (114) | at_plastic | 1 | 1 | 0.87 | 7.483 |  |
| morning | morning:15 (115) | at_plastic | 3 | 1 | 0.88 | 4.873 | 9.846 |
| morning | morning:16 (116) | ap_metal | 4 | 1 | 0.88 | 5.500 | 8.646 |
| morning | morning:17 (117) | ap_plastic | 1 | 1 | 0.88 | 8.485 |  |
| morning | morning:19 (119) | at_plastic | 1 | 1 | 0.89 | 8.155 |  |
| morning | morning:20 (120) | at_plastic | 1 | 1 | 0.89 | 6.344 |  |
| morning | morning:23 (123) | at_metal | 1 | 1 | 0.90 | 11.906 |  |
| noon | noon:7 (207) | at_metal | 50 | 1 | 0.90 | 14.832 | 12.460 |
| noon | noon:13 (213) | at_plastic | 41 | 1 | 0.90 | 5.745 | 10.210 |
| afternoon | afternoon:3 (303) | at_plastic | 14 | 1 | 0.91 | 8.216 | 10.724 |
| afternoon | afternoon:5 (305) | at_plastic | 20 | 1 | 0.91 | 9.708 | 11.247 |
| afternoon | afternoon:16 (316) | ap_metal | 13 | 1 | 0.92 | 6.481 | 7.114 |
| afternoon | afternoon:19 (319) | ap_plastic | 1 | 1 | 0.92 | 6.124 |  |
| morning | NO_SITE | - | 23 | 3 | | | |
| noon | NO_SITE | - | 30 | 5 | | | |
| afternoon | NO_SITE | - | 38 | 11 | | | |

Sites with at least one miss: 46 of 66. Sites never missed: 20.

## 4. Distinct physical objects behind each miss cell

| session | class | missed boxes | of which on a site | distinct sites | top site (misses) | top-3 share | boxes without site |
|---|---|---|---|---|---|---|---|
| morning | AP | 21 | 18 | 7 | morning:21 (6) | 0.67 | 3 |
| noon | AP | 80 | 75 | 8 | noon:15 (26) | 0.65 | 5 |
| afternoon | AP | 34 | 27 | 8 | afternoon:14 (6) | 0.50 | 7 |
| all | AP | 135 | 120 | 23 | noon:15 (26) | 0.39 | 15 |
| morning | AT | 71 | 71 | 11 | morning:10 (31) | 0.73 | 0 |
| noon | AT | 9 | 9 | 4 | noon:17 (4) | 0.89 | 0 |
| afternoon | AT | 27 | 23 | 11 | afternoon:9 (4) | 0.37 | 4 |
| all | AT | 107 | 103 | 26 | morning:10 (31) | 0.49 | 4 |

By box class (fine):

| session | box class | missed | distinct sites |
|---|---|---|---|
| morning | ap_metal | 15 | 4 |
| morning | ap_plastic | 6 | 3 |
| morning | at_metal | 43 | 4 |
| morning | at_plastic | 28 | 7 |
| noon | ap_metal | 32 | 3 |
| noon | ap_plastic | 48 | 7 |
| noon | at_metal | 4 | 1 |
| noon | at_plastic | 5 | 3 |
| afternoon | ap_metal | 12 | 2 |
| afternoon | ap_plastic | 22 | 7 |
| afternoon | at_metal | 1 | 1 |
| afternoon | at_plastic | 26 | 11 |
