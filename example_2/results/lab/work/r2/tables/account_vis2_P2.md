# Error account vs session layouts: `work/r2/runs/vis2_P2/dev.npz`

Threshold: 0.0. Evaluation: work/lib/evalmines.py count(). Layout: work/r2/layout/layouts.pkl (built from the boxes; analysis only). Tolerance for "on a site": 0.5 x frame AT size (layout-predicted).

## 1. Error counts

| | AP missed | AT missed | answers on no box | total |
|---|---|---|---|---|
| morning | 17 | 69 | 40 | 126 |
| noon | 79 | 6 | 13 | 98 |
| afternoon | 33 | 21 | 18 | 72 |
| all | 129 | 96 | 71 | 296 |

## 2. Answers on no box, by layout category

| category | morning | noon | afternoon | all |
|---|---|---|---|---|
| (a) on a site unboxed in this frame, site boxed in >= 5 frames | 10 | 1 | 4 | 15 |
| (a) on a site unboxed in this frame, site boxed in < 5 frames | 13 | 4 | 0 | 17 |
| (a0) near a site that is boxed in this frame (off-box / duplicate) | 0 | 0 | 1 | 1 |
| (b) on no site of the layout | 14 | 8 | 10 | 32 |
| (c) frame not registered | 3 | 0 | 3 | 6 |

In registered frames: 65 answers on no box; 32 of them on a site unboxed in that frame; 33 within 0.5 AT of some site.

### (a) answers on unboxed sites, by site

| site | class | boxed in frames | answers | frames |
|---|---|---|---|---|
| morning:16 (116) | ap_metal | 4 | 11 | f0006 f0020 f0021 f0023 f0026 f0037 f0038 f0058 f0065 f0071 f0072 |
| morning:5 (105) | at_plastic | 44 | 5 | f0043 f0066 f0067 f0068 f0070 |
| noon:20 (220) | ap_metal | 2 | 4 | f0078 f0095 f0113 f0143 |
| morning:18 (118) | ap_metal | 9 | 3 | f0021 f0030 f0057 |
| morning:22 (122) | ap_metal | 3 | 2 | f0072 f0074 |
| afternoon:20 (320) | ap_metal | 7 | 2 | f0171 f0172 |
| morning:9 (109) | at_plastic | 51 | 1 | f0066 |
| morning:12 (112) | ap_plastic | 15 | 1 | f0065 |
| noon:15 (215) | ap_metal | 27 | 1 | f0147 |
| afternoon:5 (305) | at_plastic | 20 | 1 | f0187 |
| afternoon:17 (317) | ap_plastic | 13 | 1 | f0207 |

### (b) answers on no site (listed individually)

| frame | y | x | score | nearest site | dist to nearest site (AT) | frame AT px |
|---|---|---|---|---|---|---|
| f0006 | 394 | 326 | 0.83 | morning:2 | 0.99 | 54.4 |
| f0007 | 287 | 299 | 2.82 | morning:2 | 0.98 | 55.0 |
| f0008 | 82 | 285 | 1.49 | morning:11 | 0.88 | 51.5 |
| f0008 | 93 | 297 | 1.10 | morning:11 | 0.93 | 51.5 |
| f0020 | 359 | 187 | 0.02 | morning:12 | 2.18 | 26.9 |
| f0043 | 29 | 483 | 16.29 | morning:7 | 27.19 | 15.6 |
| f0043 | 5 | 436 | 0.57 | morning:7 | 27.54 | 15.6 |
| f0057 | 317 | 366 | 0.14 | morning:6 | 1.73 | 28.0 |
| f0058 | 232 | 393 | 2.47 | morning:1 | 3.30 | 28.8 |
| f0058 | 143 | 255 | 0.86 | morning:0 | 2.11 | 28.8 |
| f0072 | 416 | 307 | 1.24 | morning:2 | 1.03 | 53.6 |
| f0072 | 428 | 324 | 1.17 | morning:2 | 1.14 | 53.6 |
| f0073 | 347 | 320 | 3.01 | morning:2 | 1.01 | 53.6 |
| f0074 | 220 | 297 | 0.43 | morning:2 | 0.89 | 53.8 |
| f0081 | 275 | 185 | 0.57 | noon:0 | 1.15 | 48.3 |
| f0096 | 244 | 197 | 1.10 | noon:5 | 5.49 | 48.3 |
| f0097 | 117 | 248 | 2.54 | noon:0 | 5.65 | 51.7 |
| f0107 | 325 | 598 | 2.12 | noon:17 | 7.79 | 26.3 |
| f0117 | 209 | 392 | 0.33 | noon:0 | 5.63 | 20.0 |
| f0126 | 320 | 39 | 0.06 | noon:0 | 15.20 | 18.3 |
| f0143 | 302 | 422 | 1.35 | noon:0 | 5.68 | 29.7 |
| f0157 | 340 | 183 | 0.21 | noon:0 | 1.49 | 46.4 |
| f0160 | 231 | 552 | 0.08 | afternoon:17 | 4.00 | 50.0 |
| f0162 | 208 | 512 | 1.87 | afternoon:17 | 4.06 | 47.5 |
| f0176 | 501 | 447 | 0.28 | afternoon:3 | 15.78 | 26.5 |
| f0193 | 48 | 638 | 0.55 | afternoon:11 | 45.89 | 6.7 |
| f0196 | 354 | 501 | 1.27 | afternoon:17 | 57.83 | 5.9 |
| f0196 | 299 | 620 | 0.69 | afternoon:17 | 63.95 | 5.9 |
| f0197 | 122 | 571 | 4.48 | afternoon:17 | 53.20 | 5.8 |
| f0197 | 32 | 546 | 1.13 | afternoon:11 | 47.53 | 5.8 |
| f0207 | 259 | 568 | 0.19 | afternoon:17 | 6.71 | 17.7 |
| f0213 | 327 | 367 | 1.07 | afternoon:10 | 2.78 | 48.4 |

### (a0) and (c) answers

| frame | category | y | x | score | nearest site | dist (AT) |
|---|---|---|---|---|---|---|
| f0009 | c_unregistered | 380 | 524 | 0.60 |  |  |
| f0010 | c_unregistered | 186 | 220 | 0.83 |  |  |
| f0075 | c_unregistered | 102 | 317 | 1.84 |  |  |
| f0195 | c_unregistered | 372 | 610 | 0.38 |  |  |
| f0210 | a0_boxed_site | 287 | 265 | 1.43 | afternoon:3 | 0.328 |
| f0216 | c_unregistered | 280 | 425 | 4.53 |  |  |
| f0217 | c_unregistered | 510 | 283 | 7.40 |  |  |

## 3. Misses per physical object

225 missed boxes in total; 207 on a layout site, 18 on boxes without a site (unregistered frame or unmatched box). Cumulative share is of all missed boxes. Full table: `account_vis2_P2_objects.tsv`.

| session | site | class | boxes | missed | cum. share | med half-size missed px | med half-size found px |
|---|---|---|---|---|---|---|---|
| morning | morning:10 (110) | at_metal | 50 | 30 | 0.13 | 7.746 | 12.000 |
| noon | noon:15 (215) | ap_metal | 27 | 26 | 0.25 | 5.244 | 7.000 |
| noon | noon:1 (201) | ap_plastic | 39 | 15 | 0.32 | 2.739 | 6.084 |
| morning | morning:6 (106) | at_plastic | 45 | 12 | 0.37 | 7.598 | 12.227 |
| noon | noon:4 (204) | ap_plastic | 39 | 11 | 0.42 | 4.899 | 7.681 |
| morning | morning:11 (111) | at_metal | 48 | 10 | 0.46 | 6.845 | 11.090 |
| noon | noon:3 (203) | ap_plastic | 39 | 9 | 0.50 | 3.742 | 6.122 |
| afternoon | afternoon:14 (314) | ap_plastic | 29 | 8 | 0.54 | 5.872 | 12.757 |
| morning | morning:9 (109) | at_plastic | 51 | 7 | 0.57 | 7.000 | 12.869 |
| noon | noon:2 (202) | ap_plastic | 30 | 6 | 0.60 | 3.121 | 5.589 |
| afternoon | afternoon:2 (302) | ap_plastic | 20 | 6 | 0.62 | 2.500 | 5.372 |
| morning | morning:21 (121) | ap_metal | 6 | 5 | 0.64 | 8.216 | 9.747 |
| morning | morning:7 (107) | at_plastic | 45 | 4 | 0.66 | 7.614 | 9.747 |
| noon | noon:0 (200) | ap_metal | 27 | 4 | 0.68 | 2.475 | 5.500 |
| afternoon | afternoon:0 (300) | ap_plastic | 13 | 4 | 0.70 | 4.987 | 5.477 |
| morning | morning:12 (112) | ap_plastic | 15 | 3 | 0.71 | 4.975 | 7.297 |
| morning | morning:18 (118) | ap_metal | 9 | 3 | 0.72 | 6.745 | 9.709 |
| noon | noon:17 (217) | at_metal | 30 | 3 | 0.74 | 6.423 | 8.746 |
| afternoon | afternoon:8 (308) | ap_metal | 14 | 3 | 0.75 | 4.500 | 5.000 |
| afternoon | afternoon:9 (309) | at_plastic | 28 | 3 | 0.76 | 3.873 | 7.246 |
| afternoon | afternoon:20 (320) | ap_metal | 7 | 3 | 0.78 | 3.464 | 5.555 |
| morning | morning:8 (108) | at_plastic | 51 | 2 | 0.79 | 8.580 | 10.223 |
| noon | noon:9 (209) | at_plastic | 42 | 2 | 0.80 | 6.494 | 9.487 |
| noon | noon:18 (218) | ap_plastic | 2 | 2 | 0.80 | 3.514 |  |
| noon | noon:20 (220) | ap_metal | 2 | 2 | 0.81 | 1.984 |  |
| afternoon | afternoon:1 (301) | ap_plastic | 11 | 2 | 0.82 | 4.106 | 5.000 |
| afternoon | afternoon:3 (303) | at_plastic | 14 | 2 | 0.83 | 6.229 | 10.986 |
| afternoon | afternoon:4 (304) | at_plastic | 21 | 2 | 0.84 | 17.853 | 14.697 |
| afternoon | afternoon:10 (310) | at_plastic | 22 | 2 | 0.85 | 4.123 | 6.925 |
| afternoon | afternoon:11 (311) | at_plastic | 31 | 2 | 0.86 | 4.077 | 8.660 |
| afternoon | afternoon:12 (312) | at_plastic | 30 | 2 | 0.87 | 5.372 | 8.573 |
| morning | morning:14 (114) | at_plastic | 1 | 1 | 0.87 | 7.483 |  |
| morning | morning:15 (115) | at_plastic | 3 | 1 | 0.88 | 4.873 | 9.846 |
| morning | morning:16 (116) | ap_metal | 4 | 1 | 0.88 | 5.500 | 8.646 |
| morning | morning:17 (117) | ap_plastic | 1 | 1 | 0.88 | 8.485 |  |
| morning | morning:19 (119) | at_plastic | 1 | 1 | 0.89 | 8.155 |  |
| morning | morning:20 (120) | at_plastic | 1 | 1 | 0.89 | 6.344 |  |
| morning | morning:23 (123) | at_metal | 1 | 1 | 0.90 | 11.906 |  |
| noon | noon:13 (213) | at_plastic | 41 | 1 | 0.90 | 5.745 | 10.210 |
| afternoon | afternoon:13 (313) | at_plastic | 31 | 1 | 0.91 | 3.873 | 8.722 |
| afternoon | afternoon:15 (315) | at_metal | 32 | 1 | 0.91 | 7.348 | 7.211 |
| afternoon | afternoon:16 (316) | ap_metal | 13 | 1 | 0.92 | 6.481 | 7.114 |
| afternoon | afternoon:19 (319) | ap_plastic | 1 | 1 | 0.92 | 6.124 |  |
| morning | NO_SITE | - | 23 | 3 | | | |
| noon | NO_SITE | - | 30 | 4 | | | |
| afternoon | NO_SITE | - | 38 | 11 | | | |

Sites with at least one miss: 43 of 66. Sites never missed: 23.

## 4. Distinct physical objects behind each miss cell

| session | class | missed boxes | of which on a site | distinct sites | top site (misses) | top-3 share | boxes without site |
|---|---|---|---|---|---|---|---|
| morning | AP | 17 | 14 | 6 | morning:21 (5) | 0.65 | 3 |
| noon | AP | 79 | 75 | 8 | noon:15 (26) | 0.66 | 4 |
| afternoon | AP | 33 | 26 | 9 | afternoon:14 (6) | 0.48 | 7 |
| all | AP | 129 | 115 | 23 | noon:15 (26) | 0.40 | 14 |
| morning | AT | 69 | 69 | 11 | morning:10 (30) | 0.75 | 0 |
| noon | AT | 6 | 6 | 3 | noon:17 (3) | 1.00 | 0 |
| afternoon | AT | 21 | 17 | 10 | afternoon:9 (3) | 0.33 | 4 |
| all | AT | 96 | 92 | 24 | morning:10 (30) | 0.54 | 4 |

By box class (fine):

| session | box class | missed | distinct sites |
|---|---|---|---|
| morning | ap_metal | 13 | 4 |
| morning | ap_plastic | 4 | 2 |
| morning | at_metal | 42 | 4 |
| morning | at_plastic | 27 | 7 |
| noon | ap_metal | 32 | 3 |
| noon | ap_plastic | 47 | 7 |
| noon | at_metal | 3 | 1 |
| noon | at_plastic | 3 | 2 |
| afternoon | ap_metal | 12 | 2 |
| afternoon | ap_plastic | 21 | 8 |
| afternoon | at_metal | 1 | 1 |
| afternoon | at_plastic | 20 | 10 |
