# Error account vs session layouts: `work/r2/runs/vis2_P2b/dev.npz`

Threshold: 0.0. Evaluation: work/lib/evalmines.py count(). Layout: work/r2/layout/layouts.pkl (built from the boxes; analysis only). Tolerance for "on a site": 0.5 x frame AT size (layout-predicted).

## 1. Error counts

| | AP missed | AT missed | answers on no box | total |
|---|---|---|---|---|
| morning | 16 | 79 | 51 | 146 |
| noon | 123 | 115 | 40 | 278 |
| afternoon | 81 | 104 | 36 | 221 |
| all | 220 | 298 | 127 | 645 |

## 2. Answers on no box, by layout category

| category | morning | noon | afternoon | all |
|---|---|---|---|---|
| (a) on a site unboxed in this frame, site boxed in >= 5 frames | 11 | 1 | 2 | 14 |
| (a) on a site unboxed in this frame, site boxed in < 5 frames | 12 | 0 | 0 | 12 |
| (a0) near a site that is boxed in this frame (off-box / duplicate) | 0 | 0 | 0 | 0 |
| (b) on no site of the layout | 25 | 35 | 26 | 86 |
| (c) frame not registered | 3 | 4 | 8 | 15 |

In registered frames: 112 answers on no box; 26 of them on a site unboxed in that frame; 26 within 0.5 AT of some site.

### (a) answers on unboxed sites, by site

| site | class | boxed in frames | answers | frames |
|---|---|---|---|---|
| morning:16 (116) | ap_metal | 4 | 10 | f0006 f0019 f0020 f0021 f0032 f0038 f0058 f0065 f0071 f0072 |
| morning:5 (105) | at_plastic | 44 | 5 | f0043 f0066 f0067 f0068 f0070 |
| morning:18 (118) | ap_metal | 9 | 3 | f0020 f0030 f0057 |
| morning:12 (112) | ap_plastic | 15 | 2 | f0037 f0065 |
| morning:22 (122) | ap_metal | 3 | 2 | f0072 f0074 |
| afternoon:17 (317) | ap_plastic | 13 | 2 | f0206 f0207 |
| morning:9 (109) | at_plastic | 51 | 1 | f0066 |
| noon:11 (211) | at_plastic | 39 | 1 | f0139 |

### (b) answers on no site (listed individually)

| frame | y | x | score | nearest site | dist to nearest site (AT) | frame AT px |
|---|---|---|---|---|---|---|
| f0006 | 394 | 326 | 0.48 | morning:2 | 0.99 | 54.4 |
| f0007 | 287 | 299 | 0.98 | morning:2 | 0.98 | 55.0 |
| f0008 | 82 | 285 | 0.88 | morning:11 | 0.88 | 51.5 |
| f0008 | 91 | 296 | 0.78 | morning:11 | 0.90 | 51.5 |
| f0018 | 438 | 209 | 0.65 | morning:12 | 2.03 | 26.4 |
| f0018 | 295 | 299 | 0.64 | morning:6 | 1.86 | 26.4 |
| f0020 | 199 | 268 | 1.19 | morning:6 | 1.78 | 26.9 |
| f0020 | 359 | 188 | 0.77 | morning:12 | 2.18 | 26.9 |
| f0020 | 485 | 185 | 0.76 | morning:1 | 2.93 | 26.9 |
| f0021 | 377 | 179 | 0.93 | morning:1 | 3.00 | 27.3 |
| f0022 | 170 | 123 | 0.35 | morning:1 | 3.06 | 27.6 |
| f0030 | 397 | 371 | 2.56 | morning:6 | 1.61 | 28.1 |
| f0043 | 27 | 485 | 14.54 | morning:7 | 27.36 | 15.6 |
| f0043 | 5 | 436 | 2.69 | morning:7 | 27.54 | 15.6 |
| f0044 | 2 | 464 | 1.09 | morning:7 | 26.10 | 15.3 |
| f0057 | 317 | 366 | 1.69 | morning:6 | 1.73 | 28.0 |
| f0058 | 232 | 393 | 2.64 | morning:1 | 3.30 | 28.8 |
| f0058 | 263 | 403 | 0.16 | morning:1 | 3.55 | 28.8 |
| f0061 | 282 | 120 | 0.11 | morning:12 | 8.60 | 19.0 |
| f0067 | 260 | 2 | 0.90 | morning:12 | 11.15 | 15.7 |
| f0069 | 388 | 203 | 0.02 | morning:12 | 5.81 | 15.9 |
| f0072 | 428 | 324 | 0.07 | morning:2 | 1.14 | 53.6 |
| f0073 | 347 | 320 | 1.69 | morning:2 | 1.01 | 53.6 |
| f0073 | 499 | 1 | 0.29 | morning:1 | 2.78 | 53.6 |
| f0074 | 220 | 297 | 0.48 | morning:2 | 0.89 | 53.8 |
| f0076 | 170 | 416 | 2.45 | noon:15 | 1.69 | 36.7 |
| f0076 | 89 | 5 | 1.10 | noon:17 | 7.70 | 36.7 |
| f0076 | 117 | 248 | 0.05 | noon:17 | 1.62 | 36.7 |
| f0077 | 396 | 25 | 1.66 | noon:9 | 4.61 | 42.0 |
| f0081 | 153 | 200 | 0.56 | noon:0 | 1.87 | 48.3 |
| f0089 | 366 | 131 | 0.79 | noon:12 | 1.74 | 44.0 |
| f0089 | 508 | 419 | 0.30 | noon:14 | 1.81 | 44.0 |
| f0095 | 169 | 279 | 0.47 | noon:0 | 1.86 | 47.4 |
| f0102 | 510 | 348 | 0.31 | noon:7 | 2.97 | 24.7 |
| f0106 | 364 | 500 | 0.55 | noon:12 | 1.78 | 28.0 |
| f0107 | 274 | 423 | 1.07 | noon:12 | 1.80 | 26.3 |
| f0109 | 202 | 13 | 3.65 | noon:17 | 13.13 | 25.9 |
| f0109 | 162 | 581 | 2.40 | noon:16 | 8.42 | 25.9 |
| f0109 | 332 | 307 | 1.39 | noon:17 | 1.67 | 25.9 |
| f0111 | 348 | 265 | 2.37 | noon:17 | 1.68 | 23.9 |
| f0111 | 108 | 46 | 1.52 | noon:17 | 13.70 | 23.9 |
| f0114 | 314 | 284 | 0.19 | noon:5 | 1.36 | 28.8 |
| f0122 | 222 | 242 | 0.34 | noon:17 | 10.90 | 17.5 |
| f0122 | 162 | 602 | 0.09 | noon:16 | 11.95 | 17.5 |
| f0124 | 190 | 590 | 1.43 | noon:16 | 14.60 | 18.2 |
| f0124 | 400 | 315 | 0.93 | noon:12 | 1.80 | 18.2 |
| f0126 | 319 | 38 | 1.16 | noon:0 | 15.21 | 18.3 |
| f0132 | 34 | 525 | 1.28 | noon:5 | 24.61 | 13.8 |
| f0132 | 366 | 12 | 0.15 | noon:4 | 21.40 | 13.8 |
| f0135 | 370 | 43 | 1.62 | noon:5 | 21.33 | 14.6 |
| f0138 | 222 | 462 | 1.62 | noon:13 | 14.67 | 13.8 |
| f0138 | 142 | 538 | 1.23 | noon:14 | 21.01 | 13.8 |
| f0138 | 50 | 394 | 1.08 | noon:16 | 14.59 | 13.8 |
| f0140 | 358 | 390 | 1.85 | noon:12 | 1.94 | 26.1 |
| f0140 | 20 | 9 | 1.67 | noon:10 | 9.10 | 26.1 |
| f0140 | 398 | 565 | 1.15 | noon:17 | 8.05 | 26.1 |
| f0150 | 108 | 522 | 0.07 | noon:16 | 13.49 | 14.1 |
| f0152 | 407 | 454 | 0.16 | noon:5 | 13.14 | 14.6 |
| f0153 | 22 | 48 | 0.53 | noon:17 | 14.26 | 14.3 |
| f0154 | 5 | 169 | 0.62 | noon:17 | 1.66 | 37.3 |
| f0160 | 232 | 553 | 1.70 | afternoon:17 | 4.00 | 50.0 |
| f0161 | 208 | 525 | 0.90 | afternoon:17 | 4.07 | 48.9 |
| f0162 | 208 | 512 | 2.46 | afternoon:17 | 4.06 | 47.5 |
| f0163 | 122 | 486 | 0.77 | afternoon:17 | 4.01 | 45.1 |
| f0171 | 349 | 493 | 0.40 | afternoon:13 | 5.18 | 29.0 |
| f0172 | 383 | 483 | 0.60 | afternoon:17 | 11.20 | 27.2 |
| f0172 | 302 | 285 | 0.28 | afternoon:13 | 5.33 | 27.2 |
| f0173 | 330 | 377 | 0.21 | afternoon:13 | 4.76 | 26.4 |
| f0174 | 272 | 366 | 2.93 | afternoon:13 | 4.69 | 26.7 |
| f0174 | 88 | 398 | 0.45 | afternoon:17 | 6.20 | 26.7 |
| f0176 | 394 | 596 | 1.12 | afternoon:3 | 17.96 | 26.5 |
| f0180 | 189 | 324 | 0.86 | afternoon:13 | 4.75 | 24.6 |
| f0180 | 198 | 488 | 0.12 | afternoon:17 | 6.03 | 24.6 |
| f0193 | 48 | 638 | 3.95 | afternoon:11 | 45.89 | 6.7 |
| f0193 | 424 | 201 | 1.07 | afternoon:13 | 52.16 | 6.7 |
| f0194 | 35 | 636 | 1.98 | afternoon:11 | 44.83 | 6.5 |
| f0197 | 122 | 571 | 3.04 | afternoon:17 | 53.20 | 5.8 |
| f0197 | 31 | 547 | 2.19 | afternoon:11 | 47.71 | 5.8 |
| f0197 | 123 | 631 | 0.29 | afternoon:17 | 63.47 | 5.8 |
| f0201 | 341 | 360 | 0.72 | afternoon:18 | 1.21 | 25.5 |
| f0202 | 290 | 476 | 0.52 | afternoon:18 | 1.14 | 26.6 |
| f0206 | 59 | 25 | 0.15 | afternoon:5 | 16.41 | 17.6 |
| f0210 | 164 | 536 | 2.37 | afternoon:9 | 11.26 | 14.5 |
| f0210 | 53 | 363 | 2.33 | afternoon:19 | 2.22 | 14.5 |
| f0213 | 327 | 367 | 2.10 | afternoon:10 | 2.78 | 48.4 |
| f0214 | 410 | 207 | 0.80 | afternoon:4 | 2.30 | 55.8 |

### (a0) and (c) answers

| frame | category | y | x | score | nearest site | dist (AT) |
|---|---|---|---|---|---|---|
| f0009 | c_unregistered | 147 | 14 | 0.30 |  |  |
| f0010 | c_unregistered | 186 | 220 | 0.88 |  |  |
| f0075 | c_unregistered | 102 | 317 | 1.08 |  |  |
| f0110 | c_unregistered | 471 | 306 | 0.61 |  |  |
| f0110 | c_unregistered | 508 | 639 | 0.60 |  |  |
| f0130 | c_unregistered | 97 | 591 | 3.22 |  |  |
| f0131 | c_unregistered | 282 | 542 | 0.00 |  |  |
| f0164 | c_unregistered | 376 | 418 | 0.49 |  |  |
| f0191 | c_unregistered | 415 | 215 | 3.78 |  |  |
| f0192 | c_unregistered | 247 | 470 | 2.87 |  |  |
| f0192 | c_unregistered | 402 | 209 | 2.70 |  |  |
| f0192 | c_unregistered | 33 | 119 | 2.52 |  |  |
| f0216 | c_unregistered | 280 | 425 | 6.89 |  |  |
| f0217 | c_unregistered | 510 | 283 | 11.07 |  |  |
| f0217 | c_unregistered | 400 | 568 | 2.87 |  |  |

## 3. Misses per physical object

518 missed boxes in total; 492 on a layout site, 26 on boxes without a site (unregistered frame or unmatched box). Cumulative share is of all missed boxes. Full table: `account_vis2_P2b_objects.tsv`.

| session | site | class | boxes | missed | cum. share | med half-size missed px | med half-size found px |
|---|---|---|---|---|---|---|---|
| morning | morning:10 (110) | at_metal | 50 | 32 | 0.06 | 7.873 | 12.000 |
| noon | noon:9 (209) | at_plastic | 42 | 29 | 0.12 | 8.155 | 15.700 |
| noon | noon:0 (200) | ap_metal | 27 | 27 | 0.17 | 5.000 |  |
| noon | noon:15 (215) | ap_metal | 27 | 26 | 0.22 | 5.244 | 10.677 |
| noon | noon:16 (216) | at_plastic | 30 | 22 | 0.26 | 10.000 | 14.620 |
| noon | noon:3 (203) | ap_plastic | 39 | 21 | 0.30 | 4.183 | 7.865 |
| afternoon | afternoon:15 (315) | at_metal | 32 | 17 | 0.34 | 5.244 | 10.500 |
| afternoon | afternoon:14 (314) | ap_plastic | 29 | 16 | 0.37 | 7.492 | 13.991 |
| noon | noon:1 (201) | ap_plastic | 39 | 15 | 0.40 | 2.739 | 6.084 |
| afternoon | afternoon:4 (304) | at_plastic | 21 | 15 | 0.42 | 11.225 | 26.617 |
| afternoon | afternoon:12 (312) | at_plastic | 30 | 15 | 0.45 | 6.745 | 14.248 |
| noon | noon:17 (217) | at_metal | 30 | 14 | 0.48 | 7.458 | 11.118 |
| afternoon | afternoon:2 (302) | ap_plastic | 20 | 14 | 0.51 | 3.853 | 6.594 |
| morning | morning:6 (106) | at_plastic | 45 | 13 | 0.53 | 7.714 | 12.237 |
| noon | noon:4 (204) | ap_plastic | 39 | 13 | 0.56 | 4.899 | 8.040 |
| noon | noon:14 (214) | at_plastic | 36 | 13 | 0.58 | 12.247 | 10.747 |
| afternoon | afternoon:8 (308) | ap_metal | 14 | 13 | 0.61 | 4.743 | 8.746 |
| afternoon | afternoon:11 (311) | at_plastic | 31 | 13 | 0.63 | 7.483 | 9.817 |
| afternoon | afternoon:0 (300) | ap_plastic | 13 | 11 | 0.65 | 5.000 | 5.750 |
| afternoon | afternoon:5 (305) | at_plastic | 20 | 11 | 0.68 | 9.220 | 14.000 |
| noon | noon:2 (202) | ap_plastic | 30 | 9 | 0.69 | 3.742 | 5.916 |
| noon | noon:6 (206) | at_plastic | 41 | 9 | 0.71 | 6.982 | 11.745 |
| morning | morning:9 (109) | at_plastic | 51 | 8 | 0.73 | 7.373 | 12.990 |
| morning | morning:11 (111) | at_metal | 48 | 8 | 0.74 | 6.604 | 10.851 |
| afternoon | afternoon:1 (301) | ap_plastic | 11 | 8 | 0.76 | 4.315 | 5.000 |
| afternoon | afternoon:13 (313) | at_plastic | 31 | 8 | 0.77 | 6.473 | 13.248 |
| afternoon | afternoon:16 (316) | ap_metal | 13 | 8 | 0.79 | 5.862 | 9.721 |
| afternoon | afternoon:3 (303) | at_plastic | 14 | 7 | 0.80 | 8.986 | 11.247 |
| afternoon | afternoon:20 (320) | ap_metal | 7 | 7 | 0.81 | 5.408 |  |
| morning | morning:21 (121) | ap_metal | 6 | 6 | 0.83 | 8.291 |  |
| noon | noon:8 (208) | at_plastic | 47 | 6 | 0.84 | 9.617 | 14.248 |
| morning | morning:3 (103) | at_plastic | 51 | 5 | 0.85 | 6.245 | 8.732 |
| morning | morning:7 (107) | at_plastic | 45 | 5 | 0.86 | 8.000 | 9.867 |
| noon | noon:7 (207) | at_metal | 50 | 5 | 0.87 | 8.155 | 13.964 |
| noon | noon:12 (212) | at_plastic | 37 | 5 | 0.88 | 9.721 | 10.987 |
| noon | noon:13 (213) | at_plastic | 41 | 5 | 0.89 | 8.485 | 11.112 |
| afternoon | afternoon:9 (309) | at_plastic | 28 | 5 | 0.90 | 3.969 | 7.246 |
| morning | morning:8 (108) | at_plastic | 51 | 3 | 0.90 | 8.216 | 10.223 |
| morning | morning:18 (118) | ap_metal | 9 | 3 | 0.91 | 6.745 | 9.709 |
| afternoon | afternoon:10 (310) | at_plastic | 22 | 3 | 0.91 | 4.183 | 7.141 |
| morning | morning:2 (102) | at_plastic | 44 | 2 | 0.92 | 6.864 | 11.363 |
| morning | morning:12 (112) | ap_plastic | 15 | 2 | 0.92 | 4.358 | 7.246 |
| noon | noon:5 (205) | at_plastic | 36 | 2 | 0.92 | 7.500 | 13.062 |
| noon | noon:18 (218) | ap_plastic | 2 | 2 | 0.93 | 3.514 |  |
| noon | noon:20 (220) | ap_metal | 2 | 2 | 0.93 | 1.984 |  |
| morning | morning:14 (114) | at_plastic | 1 | 1 | 0.93 | 7.483 |  |
| morning | morning:15 (115) | at_plastic | 3 | 1 | 0.94 | 4.873 | 9.846 |
| morning | morning:17 (117) | ap_plastic | 1 | 1 | 0.94 | 8.485 |  |
| morning | morning:19 (119) | at_plastic | 1 | 1 | 0.94 | 8.155 |  |
| morning | morning:20 (120) | at_plastic | 1 | 1 | 0.94 | 6.344 |  |
| morning | morning:23 (123) | at_metal | 1 | 1 | 0.94 | 11.906 |  |
| afternoon | afternoon:17 (317) | ap_plastic | 13 | 1 | 0.95 | 4.583 | 6.826 |
| afternoon | afternoon:18 (318) | ap_plastic | 1 | 1 | 0.95 | 4.743 |  |
| afternoon | afternoon:19 (319) | ap_plastic | 1 | 1 | 0.95 | 6.124 |  |
| morning | NO_SITE | - | 23 | 2 | | | |
| noon | NO_SITE | - | 30 | 13 | | | |
| afternoon | NO_SITE | - | 38 | 11 | | | |

Sites with at least one miss: 54 of 66. Sites never missed: 12.

## 4. Distinct physical objects behind each miss cell

| session | class | missed boxes | of which on a site | distinct sites | top site (misses) | top-3 share | boxes without site |
|---|---|---|---|---|---|---|---|
| morning | AP | 16 | 14 | 6 | morning:21 (6) | 0.69 | 2 |
| noon | AP | 123 | 114 | 8 | noon:15 (26) | 0.59 | 9 |
| afternoon | AP | 81 | 73 | 13 | afternoon:2 (14) | 0.44 | 8 |
| all | AP | 220 | 201 | 27 | noon:15 (26) | 0.33 | 19 |
| morning | AT | 79 | 79 | 13 | morning:10 (32) | 0.67 | 0 |
| noon | AT | 115 | 111 | 11 | noon:9 (29) | 0.57 | 4 |
| afternoon | AT | 104 | 101 | 11 | afternoon:15 (16) | 0.44 | 3 |
| all | AT | 298 | 291 | 35 | morning:10 (32) | 0.28 | 7 |

By box class (fine):

| session | box class | missed | distinct sites |
|---|---|---|---|
| morning | ap_metal | 12 | 3 |
| morning | ap_plastic | 4 | 3 |
| morning | at_metal | 42 | 4 |
| morning | at_plastic | 37 | 9 |
| noon | ap_metal | 54 | 3 |
| noon | ap_plastic | 69 | 7 |
| noon | at_metal | 17 | 3 |
| noon | at_plastic | 98 | 9 |
| afternoon | ap_metal | 35 | 8 |
| afternoon | ap_plastic | 46 | 11 |
| afternoon | at_metal | 10 | 3 |
| afternoon | at_plastic | 94 | 11 |
