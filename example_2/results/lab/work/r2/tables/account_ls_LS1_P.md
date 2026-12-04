# Error account vs session layouts: `work/r2/runs/ls_LS1_P/dev.npz`

Threshold: 0.0. Evaluation: work/lib/evalmines.py count(). Layout: work/r2/layout/layouts.pkl (built from the boxes; analysis only). Tolerance for "on a site": 0.5 x frame AT size (layout-predicted).

## 1. Error counts

| | AP missed | AT missed | answers on no box | total |
|---|---|---|---|---|
| morning | 21 | 218 | 49 | 288 |
| noon | 74 | 3 | 13 | 90 |
| afternoon | 37 | 34 | 26 | 97 |
| all | 132 | 255 | 88 | 475 |

## 2. Answers on no box, by layout category

| category | morning | noon | afternoon | all |
|---|---|---|---|---|
| (a) on a site unboxed in this frame, site boxed in >= 5 frames | 9 | 1 | 5 | 15 |
| (a) on a site unboxed in this frame, site boxed in < 5 frames | 6 | 2 | 0 | 8 |
| (a0) near a site that is boxed in this frame (off-box / duplicate) | 0 | 0 | 0 | 0 |
| (b) on no site of the layout | 11 | 8 | 17 | 36 |
| (c) frame not registered | 23 | 2 | 4 | 29 |

In registered frames: 59 answers on no box; 23 of them on a site unboxed in that frame; 23 within 0.5 AT of some site.

### (a) answers on unboxed sites, by site

| site | class | boxed in frames | answers | frames |
|---|---|---|---|---|
| morning:18 (118) | ap_metal | 9 | 6 | f0020 f0030 f0057 f0058 f0059 f0063 |
| morning:16 (116) | ap_metal | 4 | 4 | f0006 f0032 f0071 f0072 |
| morning:5 (105) | at_plastic | 44 | 3 | f0066 f0068 f0070 |
| morning:22 (122) | ap_metal | 3 | 2 | f0072 f0074 |
| noon:20 (220) | ap_metal | 2 | 2 | f0095 f0143 |
| afternoon:20 (320) | ap_metal | 7 | 2 | f0171 f0172 |
| noon:15 (215) | ap_metal | 27 | 1 | f0147 |
| afternoon:2 (302) | ap_plastic | 20 | 1 | f0183 |
| afternoon:5 (305) | at_plastic | 20 | 1 | f0187 |
| afternoon:17 (317) | ap_plastic | 13 | 1 | f0207 |

### (b) answers on no site (listed individually)

| frame | y | x | score | nearest site | dist to nearest site (AT) | frame AT px |
|---|---|---|---|---|---|---|
| f0001 | 68 | 357 | 2.25 | morning:17 | 4.39 | 48.6 |
| f0015 | 229 | 238 | 0.39 | morning:7 | 5.77 | 26.2 |
| f0017 | 463 | 91 | 0.21 | morning:12 | 5.54 | 25.4 |
| f0022 | 170 | 129 | 0.12 | morning:1 | 2.85 | 27.6 |
| f0027 | 469 | 85 | 0.99 | morning:1 | 3.43 | 26.6 |
| f0036 | 388 | 3 | 0.21 | morning:12 | 11.13 | 19.8 |
| f0043 | 30 | 482 | 7.03 | morning:7 | 27.10 | 15.6 |
| f0043 | 37 | 437 | 1.22 | morning:7 | 25.61 | 15.6 |
| f0058 | 263 | 403 | 1.09 | morning:1 | 3.55 | 28.8 |
| f0072 | 215 | 524 | 1.60 | morning:14 | 2.22 | 53.6 |
| f0074 | 451 | 265 | 0.48 | morning:0 | 1.68 | 53.8 |
| f0095 | 242 | 486 | 0.12 | noon:4 | 1.39 | 47.4 |
| f0097 | 117 | 248 | 0.21 | noon:0 | 5.65 | 51.7 |
| f0107 | 325 | 598 | 0.59 | noon:17 | 7.79 | 26.3 |
| f0117 | 209 | 392 | 0.45 | noon:0 | 5.63 | 20.0 |
| f0126 | 320 | 39 | 0.18 | noon:0 | 15.20 | 18.3 |
| f0132 | 495 | 1 | 3.01 | noon:6 | 23.24 | 13.8 |
| f0132 | 155 | 434 | 0.31 | noon:5 | 13.64 | 13.8 |
| f0146 | 421 | 547 | 0.00 | noon:17 | 7.79 | 18.6 |
| f0172 | 429 | 161 | 0.05 | afternoon:13 | 7.94 | 27.2 |
| f0176 | 501 | 447 | 0.25 | afternoon:3 | 15.78 | 26.5 |
| f0182 | 54 | 217 | 0.05 | afternoon:15 | 1.78 | 14.6 |
| f0196 | 354 | 501 | 1.16 | afternoon:17 | 57.83 | 5.9 |
| f0196 | 299 | 620 | 0.57 | afternoon:17 | 63.95 | 5.9 |
| f0197 | 447 | 632 | 4.95 | afternoon:17 | 89.93 | 5.8 |
| f0197 | 64 | 106 | 4.95 | afternoon:9 | 18.65 | 5.8 |
| f0197 | 482 | 588 | 4.95 | afternoon:17 | 89.42 | 5.8 |
| f0197 | 445 | 613 | 4.95 | afternoon:17 | 87.41 | 5.8 |
| f0197 | 455 | 598 | 2.96 | afternoon:17 | 86.95 | 5.8 |
| f0197 | 480 | 551 | 2.93 | afternoon:17 | 85.33 | 5.8 |
| f0197 | 410 | 592 | 2.93 | afternoon:17 | 80.55 | 5.8 |
| f0197 | 457 | 587 | 2.93 | afternoon:17 | 85.98 | 5.8 |
| f0197 | 488 | 58 | 2.93 | afternoon:13 | 75.43 | 5.8 |
| f0197 | 98 | 40 | 2.93 | afternoon:9 | 31.38 | 5.8 |
| f0204 | 268 | 228 | 0.24 | afternoon:8 | 2.66 | 18.6 |
| f0207 | 259 | 568 | 0.80 | afternoon:17 | 6.71 | 17.7 |

### (a0) and (c) answers

| frame | category | y | x | score | nearest site | dist (AT) |
|---|---|---|---|---|---|---|
| f0003 | c_unregistered | 511 | 146 | 6.48 |  |  |
| f0003 | c_unregistered | 95 | 392 | 3.76 |  |  |
| f0003 | c_unregistered | 86 | 256 | 2.58 |  |  |
| f0003 | c_unregistered | 84 | 463 | 1.56 |  |  |
| f0004 | c_unregistered | 76 | 368 | 2.70 |  |  |
| f0004 | c_unregistered | 297 | 11 | 1.98 |  |  |
| f0004 | c_unregistered | 62 | 442 | 1.97 |  |  |
| f0004 | c_unregistered | 162 | 7 | 0.79 |  |  |
| f0004 | c_unregistered | 218 | 636 | 0.72 |  |  |
| f0004 | c_unregistered | 28 | 43 | 0.72 |  |  |
| f0004 | c_unregistered | 201 | 23 | 0.72 |  |  |
| f0009 | c_unregistered | 94 | 5 | 4.49 |  |  |
| f0010 | c_unregistered | 101 | 473 | 3.99 |  |  |
| f0010 | c_unregistered | 128 | 90 | 0.20 |  |  |
| f0075 | c_unregistered | 501 | 441 | 8.14 |  |  |
| f0075 | c_unregistered | 143 | 556 | 8.14 |  |  |
| f0075 | c_unregistered | 20 | 305 | 5.22 |  |  |
| f0075 | c_unregistered | 489 | 300 | 5.22 |  |  |
| f0075 | c_unregistered | 132 | 79 | 4.59 |  |  |
| f0075 | c_unregistered | 311 | 51 | 4.43 |  |  |
| f0075 | c_unregistered | 5 | 548 | 4.34 |  |  |
| f0075 | c_unregistered | 316 | 73 | 2.59 |  |  |
| f0075 | c_unregistered | 224 | 446 | 2.05 |  |  |
| f0085 | c_unregistered | 337 | 85 | 0.21 |  |  |
| f0099 | c_unregistered | 509 | 238 | 0.09 |  |  |
| f0195 | c_unregistered | 372 | 610 | 0.45 |  |  |
| f0216 | c_unregistered | 280 | 425 | 3.22 |  |  |
| f0216 | c_unregistered | 277 | 568 | 0.47 |  |  |
| f0217 | c_unregistered | 509 | 284 | 4.16 |  |  |

## 3. Misses per physical object

387 missed boxes in total; 362 on a layout site, 25 on boxes without a site (unregistered frame or unmatched box). Cumulative share is of all missed boxes. Full table: `account_ls_LS1_P_objects.tsv`.

| session | site | class | boxes | missed | cum. share | med half-size missed px | med half-size found px |
|---|---|---|---|---|---|---|---|
| morning | morning:9 (109) | at_plastic | 51 | 44 | 0.11 | 12.227 | 15.732 |
| morning | morning:10 (110) | at_metal | 50 | 41 | 0.22 | 8.500 | 16.636 |
| morning | morning:6 (106) | at_plastic | 45 | 39 | 0.32 | 9.500 | 13.124 |
| morning | morning:11 (111) | at_metal | 48 | 35 | 0.41 | 8.746 | 13.000 |
| morning | morning:8 (108) | at_plastic | 51 | 34 | 0.50 | 9.734 | 11.747 |
| noon | noon:15 (215) | ap_metal | 27 | 22 | 0.56 | 5.244 | 5.244 |
| noon | noon:1 (201) | ap_plastic | 39 | 15 | 0.59 | 2.739 | 6.084 |
| afternoon | afternoon:14 (314) | ap_plastic | 29 | 13 | 0.63 | 7.000 | 12.752 |
| morning | morning:12 (112) | ap_plastic | 15 | 12 | 0.66 | 6.678 | 7.246 |
| noon | noon:4 (204) | ap_plastic | 39 | 10 | 0.68 | 4.795 | 7.649 |
| noon | noon:3 (203) | ap_plastic | 39 | 9 | 0.71 | 3.742 | 6.122 |
| morning | morning:5 (105) | at_plastic | 44 | 8 | 0.73 | 6.245 | 10.989 |
| noon | noon:2 (202) | ap_plastic | 30 | 6 | 0.74 | 3.121 | 5.589 |
| afternoon | afternoon:2 (302) | ap_plastic | 20 | 6 | 0.76 | 2.500 | 5.372 |
| afternoon | afternoon:3 (303) | at_plastic | 14 | 6 | 0.78 | 7.932 | 11.747 |
| morning | morning:18 (118) | ap_metal | 9 | 4 | 0.79 | 7.114 | 10.198 |
| noon | noon:0 (200) | ap_metal | 27 | 4 | 0.80 | 2.475 | 5.500 |
| afternoon | afternoon:0 (300) | ap_plastic | 13 | 4 | 0.81 | 4.987 | 5.477 |
| afternoon | afternoon:4 (304) | at_plastic | 21 | 4 | 0.82 | 26.617 | 11.726 |
| afternoon | afternoon:8 (308) | ap_metal | 14 | 4 | 0.83 | 4.622 | 5.098 |
| afternoon | afternoon:9 (309) | at_plastic | 28 | 4 | 0.84 | 3.921 | 7.623 |
| afternoon | afternoon:16 (316) | ap_metal | 13 | 4 | 0.85 | 6.613 | 7.483 |
| afternoon | afternoon:12 (312) | at_plastic | 30 | 3 | 0.86 | 5.745 | 8.660 |
| afternoon | afternoon:20 (320) | ap_metal | 7 | 3 | 0.86 | 3.464 | 5.555 |
| morning | morning:3 (103) | at_plastic | 51 | 2 | 0.87 | 19.355 | 8.500 |
| noon | noon:18 (218) | ap_plastic | 2 | 2 | 0.87 | 3.514 |  |
| noon | noon:20 (220) | ap_metal | 2 | 2 | 0.88 | 1.984 |  |
| afternoon | afternoon:1 (301) | ap_plastic | 11 | 2 | 0.88 | 4.106 | 5.000 |
| afternoon | afternoon:10 (310) | at_plastic | 22 | 2 | 0.89 | 4.123 | 6.925 |
| afternoon | afternoon:11 (311) | at_plastic | 31 | 2 | 0.89 | 4.077 | 8.660 |
| afternoon | afternoon:13 (313) | at_plastic | 31 | 2 | 0.90 | 4.282 | 8.944 |
| morning | morning:1 (101) | at_plastic | 45 | 1 | 0.90 | 12.000 | 10.085 |
| morning | morning:7 (107) | at_plastic | 45 | 1 | 0.90 | 6.708 | 9.082 |
| morning | morning:14 (114) | at_plastic | 1 | 1 | 0.91 | 7.483 |  |
| morning | morning:15 (115) | at_plastic | 3 | 1 | 0.91 | 4.873 | 9.846 |
| morning | morning:16 (116) | ap_metal | 4 | 1 | 0.91 | 5.500 | 8.646 |
| morning | morning:17 (117) | ap_plastic | 1 | 1 | 0.91 | 8.485 |  |
| morning | morning:19 (119) | at_plastic | 1 | 1 | 0.92 | 8.155 |  |
| morning | morning:20 (120) | at_plastic | 1 | 1 | 0.92 | 6.344 |  |
| morning | morning:23 (123) | at_metal | 1 | 1 | 0.92 | 11.906 |  |
| noon | noon:7 (207) | at_metal | 50 | 1 | 0.93 | 14.230 | 12.460 |
| noon | noon:9 (209) | at_plastic | 42 | 1 | 0.93 | 5.050 | 9.487 |
| noon | noon:13 (213) | at_plastic | 41 | 1 | 0.93 | 5.745 | 10.210 |
| afternoon | afternoon:15 (315) | at_metal | 32 | 1 | 0.93 | 7.348 | 7.211 |
| afternoon | afternoon:19 (319) | ap_plastic | 1 | 1 | 0.94 | 6.124 |  |
| morning | NO_SITE | - | 23 | 11 | | | |
| noon | NO_SITE | - | 30 | 4 | | | |
| afternoon | NO_SITE | - | 38 | 10 | | | |

Sites with at least one miss: 45 of 66. Sites never missed: 21.

## 4. Distinct physical objects behind each miss cell

| session | class | missed boxes | of which on a site | distinct sites | top site (misses) | top-3 share | boxes without site |
|---|---|---|---|---|---|---|---|
| morning | AP | 21 | 18 | 4 | morning:12 (12) | 0.81 | 3 |
| noon | AP | 74 | 70 | 8 | noon:15 (22) | 0.64 | 4 |
| afternoon | AP | 37 | 32 | 9 | afternoon:14 (6) | 0.43 | 5 |
| all | AP | 132 | 120 | 21 | noon:15 (22) | 0.37 | 12 |
| morning | AT | 218 | 210 | 14 | morning:9 (44) | 0.57 | 8 |
| noon | AT | 3 | 3 | 3 | noon:13 (1) | 1.00 | 0 |
| afternoon | AT | 34 | 29 | 10 | afternoon:14 (7) | 0.44 | 5 |
| all | AT | 255 | 242 | 27 | morning:9 (44) | 0.49 | 13 |

By box class (fine):

| session | box class | missed | distinct sites |
|---|---|---|---|
| morning | ap_metal | 8 | 2 |
| morning | ap_plastic | 13 | 2 |
| morning | at_metal | 78 | 4 |
| morning | at_plastic | 140 | 11 |
| noon | ap_metal | 28 | 3 |
| noon | ap_plastic | 46 | 7 |
| noon | at_metal | 1 | 1 |
| noon | at_plastic | 2 | 2 |
| afternoon | ap_metal | 14 | 3 |
| afternoon | ap_plastic | 23 | 8 |
| afternoon | at_metal | 2 | 1 |
| afternoon | at_plastic | 32 | 10 |
