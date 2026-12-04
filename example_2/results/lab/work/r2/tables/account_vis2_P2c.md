# Error account vs session layouts: `work/r2/runs/vis2_P2c/dev.npz`

Threshold: 0.0. Evaluation: work/lib/evalmines.py count(). Layout: work/r2/layout/layouts.pkl (built from the boxes; analysis only). Tolerance for "on a site": 0.5 x frame AT size (layout-predicted).

## 1. Error counts

| | AP missed | AT missed | answers on no box | total |
|---|---|---|---|---|
| morning | 23 | 78 | 33 | 134 |
| noon | 80 | 6 | 13 | 99 |
| afternoon | 33 | 22 | 19 | 74 |
| all | 136 | 106 | 65 | 307 |

## 2. Answers on no box, by layout category

| category | morning | noon | afternoon | all |
|---|---|---|---|---|
| (a) on a site unboxed in this frame, site boxed in >= 5 frames | 9 | 1 | 4 | 14 |
| (a) on a site unboxed in this frame, site boxed in < 5 frames | 9 | 4 | 0 | 13 |
| (a0) near a site that is boxed in this frame (off-box / duplicate) | 0 | 0 | 1 | 1 |
| (b) on no site of the layout | 13 | 8 | 11 | 32 |
| (c) frame not registered | 2 | 0 | 3 | 5 |

In registered frames: 60 answers on no box; 27 of them on a site unboxed in that frame; 28 within 0.5 AT of some site.

### (a) answers on unboxed sites, by site

| site | class | boxed in frames | answers | frames |
|---|---|---|---|---|
| morning:16 (116) | ap_metal | 4 | 7 | f0006 f0021 f0026 f0032 f0058 f0071 f0072 |
| morning:5 (105) | at_plastic | 44 | 5 | f0043 f0066 f0067 f0068 f0070 |
| noon:20 (220) | ap_metal | 2 | 4 | f0078 f0095 f0113 f0143 |
| morning:21 (121) | ap_metal | 6 | 2 | f0021 f0023 |
| morning:22 (122) | ap_metal | 3 | 2 | f0072 f0074 |
| afternoon:20 (320) | ap_metal | 7 | 2 | f0171 f0172 |
| morning:9 (109) | at_plastic | 51 | 1 | f0066 |
| morning:18 (118) | ap_metal | 9 | 1 | f0057 |
| noon:15 (215) | ap_metal | 27 | 1 | f0147 |
| afternoon:5 (305) | at_plastic | 20 | 1 | f0187 |
| afternoon:17 (317) | ap_plastic | 13 | 1 | f0207 |

### (b) answers on no site (listed individually)

| frame | y | x | score | nearest site | dist to nearest site (AT) | frame AT px |
|---|---|---|---|---|---|---|
| f0026 | 354 | 41 | 0.34 | morning:1 | 3.44 | 26.4 |
| f0027 | 469 | 85 | 2.08 | morning:1 | 3.43 | 26.6 |
| f0028 | 445 | 137 | 0.04 | morning:1 | 3.85 | 26.2 |
| f0031 | 205 | 401 | 0.34 | morning:5 | 1.81 | 28.5 |
| f0040 | 22 | 531 | 0.09 | morning:12 | 12.25 | 19.2 |
| f0043 | 25 | 478 | 14.75 | morning:7 | 27.29 | 15.6 |
| f0043 | 37 | 437 | 4.53 | morning:7 | 25.61 | 15.6 |
| f0043 | 6 | 435 | 2.05 | morning:7 | 27.45 | 15.6 |
| f0043 | 52 | 482 | 0.55 | morning:7 | 25.83 | 15.6 |
| f0057 | 30 | 387 | 0.40 | morning:1 | 3.60 | 28.0 |
| f0058 | 262 | 402 | 2.23 | morning:1 | 3.52 | 28.8 |
| f0061 | 281 | 122 | 1.60 | morning:12 | 8.52 | 19.0 |
| f0069 | 261 | 552 | 0.04 | morning:17 | 9.39 | 15.9 |
| f0081 | 275 | 185 | 0.56 | noon:0 | 1.15 | 48.3 |
| f0096 | 244 | 197 | 1.09 | noon:5 | 5.49 | 48.3 |
| f0097 | 117 | 248 | 2.54 | noon:0 | 5.65 | 51.7 |
| f0107 | 325 | 598 | 2.12 | noon:17 | 7.79 | 26.3 |
| f0117 | 209 | 392 | 0.34 | noon:0 | 5.63 | 20.0 |
| f0126 | 320 | 39 | 0.07 | noon:0 | 15.20 | 18.3 |
| f0143 | 302 | 422 | 1.34 | noon:0 | 5.68 | 29.7 |
| f0157 | 343 | 191 | 0.20 | noon:0 | 1.39 | 46.4 |
| f0160 | 231 | 552 | 0.07 | afternoon:17 | 4.00 | 50.0 |
| f0161 | 208 | 525 | 0.31 | afternoon:17 | 4.07 | 48.9 |
| f0162 | 208 | 512 | 2.16 | afternoon:17 | 4.06 | 47.5 |
| f0176 | 501 | 447 | 0.27 | afternoon:3 | 15.78 | 26.5 |
| f0193 | 48 | 638 | 0.47 | afternoon:11 | 45.89 | 6.7 |
| f0196 | 354 | 501 | 1.24 | afternoon:17 | 57.83 | 5.9 |
| f0196 | 299 | 620 | 0.65 | afternoon:17 | 63.95 | 5.9 |
| f0197 | 122 | 571 | 4.57 | afternoon:17 | 53.20 | 5.8 |
| f0197 | 32 | 546 | 0.80 | afternoon:11 | 47.53 | 5.8 |
| f0207 | 259 | 568 | 0.19 | afternoon:17 | 6.71 | 17.7 |
| f0213 | 327 | 367 | 1.14 | afternoon:10 | 2.78 | 48.4 |

### (a0) and (c) answers

| frame | category | y | x | score | nearest site | dist (AT) |
|---|---|---|---|---|---|---|
| f0009 | c_unregistered | 94 | 5 | 2.28 |  |  |
| f0075 | c_unregistered | 102 | 317 | 0.46 |  |  |
| f0195 | c_unregistered | 372 | 610 | 0.31 |  |  |
| f0210 | a0_boxed_site | 287 | 265 | 1.43 | afternoon:3 | 0.328 |
| f0216 | c_unregistered | 280 | 425 | 4.53 |  |  |
| f0217 | c_unregistered | 510 | 283 | 7.39 |  |  |

## 3. Misses per physical object

242 missed boxes in total; 222 on a layout site, 20 on boxes without a site (unregistered frame or unmatched box). Cumulative share is of all missed boxes. Full table: `account_vis2_P2c_objects.tsv`.

| session | site | class | boxes | missed | cum. share | med half-size missed px | med half-size found px |
|---|---|---|---|---|---|---|---|
| morning | morning:10 (110) | at_metal | 50 | 28 | 0.12 | 7.873 | 11.995 |
| noon | noon:15 (215) | ap_metal | 27 | 26 | 0.22 | 5.244 | 7.000 |
| morning | morning:6 (106) | at_plastic | 45 | 21 | 0.31 | 8.246 | 12.995 |
| noon | noon:1 (201) | ap_plastic | 39 | 15 | 0.37 | 2.739 | 6.084 |
| morning | morning:12 (112) | ap_plastic | 15 | 12 | 0.42 | 6.678 | 7.246 |
| noon | noon:4 (204) | ap_plastic | 39 | 11 | 0.47 | 4.899 | 7.681 |
| morning | morning:9 (109) | at_plastic | 51 | 10 | 0.51 | 7.996 | 12.748 |
| morning | morning:11 (111) | at_metal | 48 | 10 | 0.55 | 6.845 | 10.851 |
| noon | noon:3 (203) | ap_plastic | 39 | 9 | 0.59 | 3.742 | 6.122 |
| afternoon | afternoon:14 (314) | ap_plastic | 29 | 8 | 0.62 | 5.872 | 12.757 |
| noon | noon:2 (202) | ap_plastic | 30 | 6 | 0.64 | 3.121 | 5.589 |
| afternoon | afternoon:2 (302) | ap_plastic | 20 | 6 | 0.67 | 2.500 | 5.372 |
| morning | morning:18 (118) | ap_metal | 9 | 5 | 0.69 | 6.745 | 10.723 |
| noon | noon:0 (200) | ap_metal | 27 | 4 | 0.71 | 2.475 | 5.500 |
| afternoon | afternoon:0 (300) | ap_plastic | 13 | 4 | 0.72 | 4.987 | 5.477 |
| afternoon | afternoon:9 (309) | at_plastic | 28 | 4 | 0.74 | 3.921 | 7.623 |
| noon | noon:17 (217) | at_metal | 30 | 3 | 0.75 | 6.423 | 8.746 |
| afternoon | afternoon:8 (308) | ap_metal | 14 | 3 | 0.76 | 4.500 | 5.000 |
| afternoon | afternoon:20 (320) | ap_metal | 7 | 3 | 0.78 | 3.464 | 5.555 |
| morning | morning:8 (108) | at_plastic | 51 | 2 | 0.79 | 8.580 | 10.223 |
| noon | noon:9 (209) | at_plastic | 42 | 2 | 0.79 | 6.494 | 9.487 |
| noon | noon:18 (218) | ap_plastic | 2 | 2 | 0.80 | 3.514 |  |
| noon | noon:20 (220) | ap_metal | 2 | 2 | 0.81 | 1.984 |  |
| afternoon | afternoon:1 (301) | ap_plastic | 11 | 2 | 0.82 | 4.106 | 5.000 |
| afternoon | afternoon:3 (303) | at_plastic | 14 | 2 | 0.83 | 6.229 | 10.986 |
| afternoon | afternoon:4 (304) | at_plastic | 21 | 2 | 0.83 | 17.853 | 14.697 |
| afternoon | afternoon:10 (310) | at_plastic | 22 | 2 | 0.84 | 4.123 | 6.925 |
| afternoon | afternoon:11 (311) | at_plastic | 31 | 2 | 0.85 | 4.077 | 8.660 |
| afternoon | afternoon:12 (312) | at_plastic | 30 | 2 | 0.86 | 5.372 | 8.573 |
| morning | morning:5 (105) | at_plastic | 44 | 1 | 0.86 | 7.746 | 10.247 |
| morning | morning:7 (107) | at_plastic | 45 | 1 | 0.87 | 6.708 | 9.082 |
| morning | morning:14 (114) | at_plastic | 1 | 1 | 0.87 | 7.483 |  |
| morning | morning:15 (115) | at_plastic | 3 | 1 | 0.88 | 4.873 | 9.846 |
| morning | morning:16 (116) | ap_metal | 4 | 1 | 0.88 | 5.500 | 8.646 |
| morning | morning:17 (117) | ap_plastic | 1 | 1 | 0.88 | 8.485 |  |
| morning | morning:19 (119) | at_plastic | 1 | 1 | 0.89 | 8.155 |  |
| morning | morning:20 (120) | at_plastic | 1 | 1 | 0.89 | 6.344 |  |
| morning | morning:23 (123) | at_metal | 1 | 1 | 0.90 | 11.906 |  |
| noon | noon:13 (213) | at_plastic | 41 | 1 | 0.90 | 5.745 | 10.210 |
| afternoon | afternoon:13 (313) | at_plastic | 31 | 1 | 0.90 | 3.873 | 8.722 |
| afternoon | afternoon:15 (315) | at_metal | 32 | 1 | 0.91 | 7.348 | 7.211 |
| afternoon | afternoon:16 (316) | ap_metal | 13 | 1 | 0.91 | 6.481 | 7.114 |
| afternoon | afternoon:19 (319) | ap_plastic | 1 | 1 | 0.92 | 6.124 |  |
| morning | NO_SITE | - | 23 | 4 | | | |
| noon | NO_SITE | - | 30 | 5 | | | |
| afternoon | NO_SITE | - | 38 | 11 | | | |

Sites with at least one miss: 43 of 66. Sites never missed: 23.

## 4. Distinct physical objects behind each miss cell

| session | class | missed boxes | of which on a site | distinct sites | top site (misses) | top-3 share | boxes without site |
|---|---|---|---|---|---|---|---|
| morning | AP | 23 | 20 | 5 | morning:12 (12) | 0.78 | 3 |
| noon | AP | 80 | 75 | 8 | noon:15 (26) | 0.65 | 5 |
| afternoon | AP | 33 | 26 | 9 | afternoon:14 (6) | 0.48 | 7 |
| all | AP | 136 | 121 | 22 | noon:15 (26) | 0.39 | 15 |
| morning | AT | 78 | 77 | 12 | morning:10 (28) | 0.76 | 1 |
| noon | AT | 6 | 6 | 3 | noon:17 (3) | 1.00 | 0 |
| afternoon | AT | 22 | 18 | 10 | afternoon:9 (4) | 0.36 | 4 |
| all | AT | 106 | 101 | 25 | morning:10 (28) | 0.56 | 5 |

By box class (fine):

| session | box class | missed | distinct sites |
|---|---|---|---|
| morning | ap_metal | 10 | 3 |
| morning | ap_plastic | 13 | 2 |
| morning | at_metal | 39 | 4 |
| morning | at_plastic | 39 | 9 |
| noon | ap_metal | 32 | 3 |
| noon | ap_plastic | 48 | 7 |
| noon | at_metal | 3 | 1 |
| noon | at_plastic | 3 | 2 |
| afternoon | ap_metal | 12 | 2 |
| afternoon | ap_plastic | 21 | 8 |
| afternoon | at_metal | 1 | 1 |
| afternoon | at_plastic | 21 | 10 |
