# Error account vs session layouts: `work/r2/runs/ls_LS2_P/dev.npz`

Threshold: 0.0. Evaluation: work/lib/evalmines.py count(). Layout: work/r2/layout/layouts.pkl (built from the boxes; analysis only). Tolerance for "on a site": 0.5 x frame AT size (layout-predicted).

## 1. Error counts

| | AP missed | AT missed | answers on no box | total |
|---|---|---|---|---|
| morning | 21 | 90 | 48 | 159 |
| noon | 79 | 4 | 13 | 96 |
| afternoon | 34 | 24 | 30 | 88 |
| all | 134 | 118 | 91 | 343 |

## 2. Answers on no box, by layout category

| category | morning | noon | afternoon | all |
|---|---|---|---|---|
| (a) on a site unboxed in this frame, site boxed in >= 5 frames | 10 | 1 | 4 | 15 |
| (a) on a site unboxed in this frame, site boxed in < 5 frames | 9 | 3 | 0 | 12 |
| (a0) near a site that is boxed in this frame (off-box / duplicate) | 0 | 0 | 1 | 1 |
| (b) on no site of the layout | 11 | 9 | 22 | 42 |
| (c) frame not registered | 18 | 0 | 3 | 21 |

In registered frames: 70 answers on no box; 27 of them on a site unboxed in that frame; 28 within 0.5 AT of some site.

### (a) answers on unboxed sites, by site

| site | class | boxed in frames | answers | frames |
|---|---|---|---|---|
| morning:16 (116) | ap_metal | 4 | 7 | f0006 f0021 f0026 f0032 f0058 f0071 f0072 |
| morning:5 (105) | at_plastic | 44 | 5 | f0043 f0066 f0067 f0068 f0070 |
| morning:18 (118) | ap_metal | 9 | 4 | f0020 f0030 f0057 f0059 |
| noon:20 (220) | ap_metal | 2 | 3 | f0095 f0113 f0143 |
| morning:22 (122) | ap_metal | 3 | 2 | f0072 f0074 |
| afternoon:20 (320) | ap_metal | 7 | 2 | f0171 f0172 |
| morning:9 (109) | at_plastic | 51 | 1 | f0066 |
| noon:15 (215) | ap_metal | 27 | 1 | f0147 |
| afternoon:5 (305) | at_plastic | 20 | 1 | f0187 |
| afternoon:17 (317) | ap_plastic | 13 | 1 | f0207 |

### (b) answers on no site (listed individually)

| frame | y | x | score | nearest site | dist to nearest site (AT) | frame AT px |
|---|---|---|---|---|---|---|
| f0001 | 68 | 357 | 2.38 | morning:17 | 4.39 | 48.6 |
| f0014 | 406 | 188 | 0.28 | morning:12 | 5.44 | 25.1 |
| f0022 | 169 | 129 | 0.94 | morning:1 | 2.85 | 27.6 |
| f0027 | 469 | 85 | 0.54 | morning:1 | 3.43 | 26.6 |
| f0033 | 443 | 196 | 0.38 | morning:12 | 5.90 | 19.0 |
| f0043 | 30 | 482 | 12.99 | morning:7 | 27.10 | 15.6 |
| f0043 | 37 | 437 | 0.94 | morning:7 | 25.61 | 15.6 |
| f0058 | 262 | 402 | 0.89 | morning:1 | 3.52 | 28.8 |
| f0069 | 388 | 203 | 0.59 | morning:12 | 5.81 | 15.9 |
| f0072 | 214 | 524 | 1.18 | morning:14 | 2.23 | 53.6 |
| f0074 | 451 | 265 | 0.37 | morning:0 | 1.68 | 53.8 |
| f0081 | 275 | 185 | 0.50 | noon:0 | 1.15 | 48.3 |
| f0096 | 244 | 197 | 0.77 | noon:5 | 5.49 | 48.3 |
| f0097 | 117 | 248 | 2.45 | noon:0 | 5.65 | 51.7 |
| f0107 | 323 | 595 | 2.14 | noon:17 | 7.68 | 26.3 |
| f0117 | 209 | 392 | 0.28 | noon:0 | 5.63 | 20.0 |
| f0132 | 495 | 1 | 1.34 | noon:6 | 23.24 | 13.8 |
| f0140 | 403 | 573 | 0.00 | noon:17 | 8.36 | 26.1 |
| f0143 | 302 | 422 | 0.94 | noon:0 | 5.68 | 29.7 |
| f0157 | 343 | 191 | 0.28 | noon:0 | 1.39 | 46.4 |
| f0160 | 231 | 552 | 0.19 | afternoon:17 | 4.00 | 50.0 |
| f0161 | 210 | 525 | 1.12 | afternoon:17 | 4.05 | 48.9 |
| f0162 | 209 | 512 | 2.88 | afternoon:17 | 4.05 | 47.5 |
| f0176 | 501 | 447 | 0.10 | afternoon:3 | 15.78 | 26.5 |
| f0193 | 48 | 638 | 0.17 | afternoon:11 | 45.89 | 6.7 |
| f0196 | 354 | 501 | 1.07 | afternoon:17 | 57.83 | 5.9 |
| f0196 | 299 | 620 | 0.48 | afternoon:17 | 63.95 | 5.9 |
| f0197 | 122 | 571 | 5.49 | afternoon:17 | 53.20 | 5.8 |
| f0197 | 482 | 588 | 4.29 | afternoon:17 | 89.42 | 5.8 |
| f0197 | 445 | 613 | 4.29 | afternoon:17 | 87.41 | 5.8 |
| f0197 | 447 | 632 | 4.29 | afternoon:17 | 89.93 | 5.8 |
| f0197 | 64 | 106 | 4.29 | afternoon:9 | 18.65 | 5.8 |
| f0197 | 455 | 598 | 2.35 | afternoon:17 | 86.95 | 5.8 |
| f0197 | 488 | 58 | 2.31 | afternoon:13 | 75.43 | 5.8 |
| f0197 | 480 | 551 | 2.31 | afternoon:17 | 85.33 | 5.8 |
| f0197 | 98 | 40 | 2.31 | afternoon:9 | 31.38 | 5.8 |
| f0197 | 410 | 592 | 2.31 | afternoon:17 | 80.55 | 5.8 |
| f0197 | 43 | 544 | 2.25 | afternoon:11 | 47.22 | 5.8 |
| f0204 | 268 | 228 | 0.70 | afternoon:8 | 2.66 | 18.6 |
| f0207 | 259 | 568 | 0.17 | afternoon:17 | 6.71 | 17.7 |
| f0213 | 327 | 367 | 1.43 | afternoon:10 | 2.78 | 48.4 |
| f0213 | 15 | 585 | 0.90 | afternoon:1 | 2.59 | 48.4 |

### (a0) and (c) answers

| frame | category | y | x | score | nearest site | dist (AT) |
|---|---|---|---|---|---|---|
| f0003 | c_unregistered | 511 | 146 | 5.60 |  |  |
| f0003 | c_unregistered | 95 | 392 | 3.15 |  |  |
| f0003 | c_unregistered | 85 | 256 | 1.73 |  |  |
| f0003 | c_unregistered | 84 | 463 | 0.69 |  |  |
| f0009 | c_unregistered | 94 | 5 | 4.13 |  |  |
| f0010 | c_unregistered | 101 | 474 | 4.07 |  |  |
| f0010 | c_unregistered | 128 | 94 | 0.17 |  |  |
| f0010 | c_unregistered | 127 | 86 | 0.17 |  |  |
| f0075 | c_unregistered | 501 | 441 | 6.74 |  |  |
| f0075 | c_unregistered | 143 | 556 | 6.74 |  |  |
| f0075 | c_unregistered | 20 | 305 | 3.80 |  |  |
| f0075 | c_unregistered | 489 | 300 | 3.80 |  |  |
| f0075 | c_unregistered | 132 | 79 | 3.68 |  |  |
| f0075 | c_unregistered | 311 | 51 | 3.23 |  |  |
| f0075 | c_unregistered | 5 | 548 | 2.92 |  |  |
| f0075 | c_unregistered | 316 | 73 | 1.15 |  |  |
| f0075 | c_unregistered | 102 | 317 | 0.89 |  |  |
| f0075 | c_unregistered | 224 | 446 | 0.60 |  |  |
| f0195 | c_unregistered | 372 | 610 | 0.17 |  |  |
| f0210 | a0_boxed_site | 287 | 265 | 1.40 | afternoon:3 | 0.328 |
| f0216 | c_unregistered | 283 | 424 | 4.48 |  |  |
| f0217 | c_unregistered | 510 | 283 | 7.24 |  |  |

## 3. Misses per physical object

252 missed boxes in total; 231 on a layout site, 21 on boxes without a site (unregistered frame or unmatched box). Cumulative share is of all missed boxes. Full table: `account_ls_LS2_P_objects.tsv`.

| session | site | class | boxes | missed | cum. share | med half-size missed px | med half-size found px |
|---|---|---|---|---|---|---|---|
| morning | morning:10 (110) | at_metal | 50 | 39 | 0.15 | 8.246 | 11.990 |
| noon | noon:15 (215) | ap_metal | 27 | 25 | 0.25 | 5.244 | 5.500 |
| morning | morning:6 (106) | at_plastic | 45 | 21 | 0.34 | 8.246 | 12.995 |
| noon | noon:1 (201) | ap_plastic | 39 | 15 | 0.40 | 2.739 | 6.084 |
| morning | morning:12 (112) | ap_plastic | 15 | 12 | 0.44 | 6.678 | 7.246 |
| morning | morning:11 (111) | at_metal | 48 | 11 | 0.49 | 6.982 | 10.954 |
| noon | noon:4 (204) | ap_plastic | 39 | 11 | 0.53 | 4.899 | 7.681 |
| noon | noon:3 (203) | ap_plastic | 39 | 9 | 0.57 | 3.742 | 6.122 |
| morning | morning:9 (109) | at_plastic | 51 | 8 | 0.60 | 7.373 | 12.990 |
| afternoon | afternoon:14 (314) | ap_plastic | 29 | 8 | 0.63 | 5.872 | 12.757 |
| noon | noon:2 (202) | ap_plastic | 30 | 6 | 0.65 | 3.121 | 5.589 |
| afternoon | afternoon:2 (302) | ap_plastic | 20 | 6 | 0.68 | 2.500 | 5.372 |
| morning | morning:18 (118) | ap_metal | 9 | 4 | 0.69 | 7.114 | 10.198 |
| noon | noon:0 (200) | ap_metal | 27 | 4 | 0.71 | 2.475 | 5.500 |
| afternoon | afternoon:0 (300) | ap_plastic | 13 | 4 | 0.73 | 4.987 | 5.477 |
| afternoon | afternoon:8 (308) | ap_metal | 14 | 4 | 0.74 | 4.622 | 5.098 |
| afternoon | afternoon:9 (309) | at_plastic | 28 | 4 | 0.76 | 3.921 | 7.623 |
| noon | noon:9 (209) | at_plastic | 42 | 3 | 0.77 | 7.937 | 9.487 |
| afternoon | afternoon:20 (320) | ap_metal | 7 | 3 | 0.78 | 3.464 | 5.555 |
| morning | morning:5 (105) | at_plastic | 44 | 2 | 0.79 | 6.995 | 10.601 |
| morning | morning:8 (108) | at_plastic | 51 | 2 | 0.80 | 8.580 | 10.223 |
| noon | noon:18 (218) | ap_plastic | 2 | 2 | 0.81 | 3.514 |  |
| noon | noon:20 (220) | ap_metal | 2 | 2 | 0.81 | 1.984 |  |
| afternoon | afternoon:1 (301) | ap_plastic | 11 | 2 | 0.82 | 4.106 | 5.000 |
| afternoon | afternoon:3 (303) | at_plastic | 14 | 2 | 0.83 | 6.229 | 10.986 |
| afternoon | afternoon:4 (304) | at_plastic | 21 | 2 | 0.84 | 17.620 | 14.697 |
| afternoon | afternoon:10 (310) | at_plastic | 22 | 2 | 0.85 | 4.123 | 6.925 |
| afternoon | afternoon:11 (311) | at_plastic | 31 | 2 | 0.85 | 4.077 | 8.660 |
| afternoon | afternoon:12 (312) | at_plastic | 30 | 2 | 0.86 | 5.372 | 8.573 |
| afternoon | afternoon:13 (313) | at_plastic | 31 | 2 | 0.87 | 4.282 | 8.944 |
| morning | morning:7 (107) | at_plastic | 45 | 1 | 0.87 | 6.708 | 9.082 |
| morning | morning:14 (114) | at_plastic | 1 | 1 | 0.88 | 7.483 |  |
| morning | morning:15 (115) | at_plastic | 3 | 1 | 0.88 | 4.873 | 9.846 |
| morning | morning:16 (116) | ap_metal | 4 | 1 | 0.88 | 5.500 | 8.646 |
| morning | morning:17 (117) | ap_plastic | 1 | 1 | 0.89 | 8.485 |  |
| morning | morning:19 (119) | at_plastic | 1 | 1 | 0.89 | 8.155 |  |
| morning | morning:20 (120) | at_plastic | 1 | 1 | 0.90 | 6.344 |  |
| morning | morning:23 (123) | at_metal | 1 | 1 | 0.90 | 11.906 |  |
| noon | noon:13 (213) | at_plastic | 41 | 1 | 0.90 | 5.745 | 10.210 |
| afternoon | afternoon:15 (315) | at_metal | 32 | 1 | 0.91 | 7.348 | 7.211 |
| afternoon | afternoon:16 (316) | ap_metal | 13 | 1 | 0.91 | 6.481 | 7.114 |
| afternoon | afternoon:19 (319) | ap_plastic | 1 | 1 | 0.92 | 6.124 |  |
| morning | NO_SITE | - | 23 | 4 | | | |
| noon | NO_SITE | - | 30 | 5 | | | |
| afternoon | NO_SITE | - | 38 | 12 | | | |

Sites with at least one miss: 42 of 66. Sites never missed: 24.

## 4. Distinct physical objects behind each miss cell

| session | class | missed boxes | of which on a site | distinct sites | top site (misses) | top-3 share | boxes without site |
|---|---|---|---|---|---|---|---|
| morning | AP | 21 | 18 | 4 | morning:12 (12) | 0.81 | 3 |
| noon | AP | 79 | 74 | 8 | noon:15 (25) | 0.65 | 5 |
| afternoon | AP | 34 | 27 | 9 | afternoon:14 (6) | 0.47 | 7 |
| all | AP | 134 | 119 | 21 | noon:15 (25) | 0.39 | 15 |
| morning | AT | 90 | 89 | 12 | morning:10 (39) | 0.79 | 1 |
| noon | AT | 4 | 4 | 2 | noon:9 (3) | 1.00 | 0 |
| afternoon | AT | 24 | 19 | 10 | afternoon:9 (4) | 0.33 | 5 |
| all | AT | 118 | 112 | 24 | morning:10 (39) | 0.60 | 6 |

By box class (fine):

| session | box class | missed | distinct sites |
|---|---|---|---|
| morning | ap_metal | 8 | 2 |
| morning | ap_plastic | 13 | 2 |
| morning | at_metal | 51 | 4 |
| morning | at_plastic | 39 | 9 |
| noon | ap_metal | 31 | 3 |
| noon | ap_plastic | 48 | 7 |
| noon | at_metal | 0 | 0 |
| noon | at_plastic | 4 | 2 |
| afternoon | ap_metal | 12 | 2 |
| afternoon | ap_plastic | 22 | 8 |
| afternoon | at_metal | 1 | 1 |
| afternoon | at_plastic | 23 | 10 |
