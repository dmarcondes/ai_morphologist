# Error account vs session layouts: `work/r2/runs/vis2_L2/dev.npz`

Threshold: 0.0. Evaluation: work/lib/evalmines.py count(). Layout: work/r2/layout/layouts.pkl (built from the boxes; analysis only). Tolerance for "on a site": 0.5 x frame AT size (layout-predicted).

## 1. Error counts

| | AP missed | AT missed | answers on no box | total |
|---|---|---|---|---|
| morning | 23 | 102 | 38 | 163 |
| noon | 78 | 13 | 11 | 102 |
| afternoon | 24 | 25 | 25 | 74 |
| all | 125 | 140 | 74 | 339 |

## 2. Answers on no box, by layout category

| category | morning | noon | afternoon | all |
|---|---|---|---|---|
| (a) on a site unboxed in this frame, site boxed in >= 5 frames | 9 | 1 | 8 | 18 |
| (a) on a site unboxed in this frame, site boxed in < 5 frames | 9 | 2 | 0 | 11 |
| (a0) near a site that is boxed in this frame (off-box / duplicate) | 0 | 0 | 0 | 0 |
| (b) on no site of the layout | 17 | 6 | 11 | 34 |
| (c) frame not registered | 3 | 2 | 6 | 11 |

In registered frames: 63 answers on no box; 29 of them on a site unboxed in that frame; 29 within 0.5 AT of some site.

### (a) answers on unboxed sites, by site

| site | class | boxed in frames | answers | frames |
|---|---|---|---|---|
| morning:16 (116) | ap_metal | 4 | 7 | f0006 f0021 f0026 f0032 f0058 f0071 f0072 |
| morning:5 (105) | at_plastic | 44 | 4 | f0066 f0067 f0068 f0070 |
| morning:18 (118) | ap_metal | 9 | 4 | f0020 f0021 f0030 f0057 |
| afternoon:20 (320) | ap_metal | 7 | 3 | f0171 f0172 f0174 |
| morning:22 (122) | ap_metal | 3 | 2 | f0072 f0074 |
| noon:20 (220) | ap_metal | 2 | 2 | f0095 f0143 |
| morning:9 (109) | at_plastic | 51 | 1 | f0066 |
| noon:15 (215) | ap_metal | 27 | 1 | f0147 |
| afternoon:2 (302) | ap_plastic | 20 | 1 | f0183 |
| afternoon:4 (304) | at_plastic | 21 | 1 | f0189 |
| afternoon:5 (305) | at_plastic | 20 | 1 | f0187 |
| afternoon:16 (316) | ap_metal | 13 | 1 | f0207 |
| afternoon:17 (317) | ap_plastic | 13 | 1 | f0207 |

### (b) answers on no site (listed individually)

| frame | y | x | score | nearest site | dist to nearest site (AT) | frame AT px |
|---|---|---|---|---|---|---|
| f0008 | 75 | 283 | 0.81 | morning:11 | 0.82 | 51.5 |
| f0013 | 292 | 99 | 0.34 | morning:7 | 11.28 | 24.9 |
| f0014 | 210 | 109 | 0.15 | morning:7 | 11.02 | 25.1 |
| f0024 | 465 | 380 | 1.52 | morning:22 | 7.97 | 27.9 |
| f0024 | 111 | 117 | 0.61 | morning:1 | 3.32 | 27.9 |
| f0025 | 441 | 387 | 0.79 | morning:22 | 8.14 | 26.8 |
| f0043 | 29 | 483 | 12.74 | morning:7 | 27.19 | 15.6 |
| f0043 | 37 | 437 | 4.40 | morning:7 | 25.61 | 15.6 |
| f0044 | 454 | 36 | 0.12 | morning:12 | 12.22 | 15.3 |
| f0054 | 467 | 627 | 0.90 | morning:22 | 17.42 | 12.4 |
| f0057 | 30 | 387 | 0.24 | morning:1 | 3.60 | 28.0 |
| f0058 | 262 | 402 | 1.57 | morning:1 | 3.52 | 28.8 |
| f0061 | 382 | 43 | 0.52 | morning:12 | 12.17 | 19.0 |
| f0067 | 243 | 12 | 0.63 | morning:12 | 10.31 | 15.7 |
| f0069 | 388 | 203 | 0.00 | morning:12 | 5.81 | 15.9 |
| f0071 | 511 | 26 | 1.92 | morning:4 | 0.88 | 54.1 |
| f0072 | 416 | 307 | 0.05 | morning:2 | 1.03 | 53.6 |
| f0089 | 340 | 133 | 1.21 | noon:17 | 1.52 | 44.0 |
| f0095 | 242 | 486 | 0.09 | noon:4 | 1.39 | 47.4 |
| f0097 | 117 | 248 | 1.64 | noon:0 | 5.65 | 51.7 |
| f0107 | 323 | 595 | 0.05 | noon:17 | 7.68 | 26.3 |
| f0143 | 302 | 422 | 0.74 | noon:0 | 5.68 | 29.7 |
| f0144 | 511 | 265 | 1.19 | noon:14 | 0.96 | 18.2 |
| f0161 | 208 | 525 | 0.61 | afternoon:17 | 4.07 | 48.9 |
| f0162 | 208 | 512 | 2.48 | afternoon:17 | 4.06 | 47.5 |
| f0175 | 437 | 25 | 0.08 | afternoon:3 | 12.84 | 26.9 |
| f0176 | 501 | 447 | 0.95 | afternoon:3 | 15.78 | 26.5 |
| f0193 | 48 | 638 | 0.45 | afternoon:11 | 45.89 | 6.7 |
| f0196 | 298 | 620 | 1.99 | afternoon:17 | 63.85 | 5.9 |
| f0196 | 374 | 503 | 1.94 | afternoon:17 | 60.96 | 5.9 |
| f0196 | 354 | 501 | 1.31 | afternoon:17 | 57.83 | 5.9 |
| f0197 | 122 | 571 | 5.11 | afternoon:17 | 53.20 | 5.8 |
| f0197 | 46 | 545 | 1.61 | afternoon:11 | 47.42 | 5.8 |
| f0213 | 15 | 585 | 1.26 | afternoon:1 | 2.59 | 48.4 |

### (a0) and (c) answers

| frame | category | y | x | score | nearest site | dist (AT) |
|---|---|---|---|---|---|---|
| f0009 | c_unregistered | 94 | 5 | 5.31 |  |  |
| f0009 | c_unregistered | 147 | 14 | 0.32 |  |  |
| f0075 | c_unregistered | 102 | 317 | 1.08 |  |  |
| f0085 | c_unregistered | 337 | 85 | 0.05 |  |  |
| f0129 | c_unregistered | 367 | 485 | 0.34 |  |  |
| f0168 | c_unregistered | 376 | 275 | 0.27 |  |  |
| f0192 | c_unregistered | 394 | 545 | 0.04 |  |  |
| f0195 | c_unregistered | 372 | 610 | 1.84 |  |  |
| f0195 | c_unregistered | 394 | 612 | 1.15 |  |  |
| f0216 | c_unregistered | 279 | 424 | 5.11 |  |  |
| f0217 | c_unregistered | 510 | 283 | 8.07 |  |  |

## 3. Misses per physical object

265 missed boxes in total; 246 on a layout site, 19 on boxes without a site (unregistered frame or unmatched box). Cumulative share is of all missed boxes. Full table: `account_vis2_L2_objects.tsv`.

| session | site | class | boxes | missed | cum. share | med half-size missed px | med half-size found px |
|---|---|---|---|---|---|---|---|
| morning | morning:10 (110) | at_metal | 50 | 44 | 0.17 | 8.609 | 17.360 |
| noon | noon:15 (215) | ap_metal | 27 | 27 | 0.27 | 5.244 |  |
| morning | morning:6 (106) | at_plastic | 45 | 24 | 0.36 | 8.485 | 13.000 |
| noon | noon:1 (201) | ap_plastic | 39 | 15 | 0.42 | 2.739 | 6.084 |
| morning | morning:12 (112) | ap_plastic | 15 | 13 | 0.46 | 6.837 | 7.848 |
| morning | morning:9 (109) | at_plastic | 51 | 12 | 0.51 | 8.366 | 12.990 |
| morning | morning:11 (111) | at_metal | 48 | 11 | 0.55 | 6.982 | 10.954 |
| afternoon | afternoon:14 (314) | ap_plastic | 29 | 11 | 0.59 | 6.245 | 13.119 |
| noon | noon:4 (204) | ap_plastic | 39 | 10 | 0.63 | 4.795 | 7.649 |
| noon | noon:3 (203) | ap_plastic | 39 | 9 | 0.66 | 3.742 | 6.122 |
| noon | noon:17 (217) | at_metal | 30 | 6 | 0.69 | 6.565 | 9.983 |
| noon | noon:9 (209) | at_plastic | 42 | 5 | 0.71 | 7.984 | 10.173 |
| morning | morning:18 (118) | ap_metal | 9 | 4 | 0.72 | 7.114 | 10.198 |
| noon | noon:0 (200) | ap_metal | 27 | 4 | 0.74 | 2.475 | 5.500 |
| noon | noon:2 (202) | ap_plastic | 30 | 4 | 0.75 | 2.500 | 5.110 |
| afternoon | afternoon:12 (312) | at_plastic | 30 | 4 | 0.77 | 5.622 | 8.703 |
| morning | morning:8 (108) | at_plastic | 51 | 3 | 0.78 | 8.216 | 10.223 |
| afternoon | afternoon:0 (300) | ap_plastic | 13 | 3 | 0.79 | 4.975 | 5.239 |
| morning | morning:5 (105) | at_plastic | 44 | 2 | 0.80 | 6.995 | 10.601 |
| noon | noon:18 (218) | ap_plastic | 2 | 2 | 0.80 | 3.514 |  |
| noon | noon:20 (220) | ap_metal | 2 | 2 | 0.81 | 1.984 |  |
| afternoon | afternoon:1 (301) | ap_plastic | 11 | 2 | 0.82 | 4.106 | 5.000 |
| afternoon | afternoon:3 (303) | at_plastic | 14 | 2 | 0.83 | 8.601 | 10.986 |
| afternoon | afternoon:8 (308) | ap_metal | 14 | 2 | 0.83 | 4.486 | 5.000 |
| afternoon | afternoon:11 (311) | at_plastic | 31 | 2 | 0.84 | 4.077 | 8.660 |
| afternoon | afternoon:15 (315) | at_metal | 32 | 2 | 0.85 | 5.174 | 7.228 |
| afternoon | afternoon:16 (316) | ap_metal | 13 | 2 | 0.86 | 5.862 | 7.483 |
| morning | morning:7 (107) | at_plastic | 45 | 1 | 0.86 | 6.708 | 9.082 |
| morning | morning:14 (114) | at_plastic | 1 | 1 | 0.86 | 7.483 |  |
| morning | morning:15 (115) | at_plastic | 3 | 1 | 0.87 | 4.873 | 9.846 |
| morning | morning:17 (117) | ap_plastic | 1 | 1 | 0.87 | 8.485 |  |
| morning | morning:19 (119) | at_plastic | 1 | 1 | 0.88 | 8.155 |  |
| morning | morning:20 (120) | at_plastic | 1 | 1 | 0.88 | 6.344 |  |
| morning | morning:21 (121) | ap_metal | 6 | 1 | 0.88 | 9.000 | 8.216 |
| morning | morning:23 (123) | at_metal | 1 | 1 | 0.89 | 11.906 |  |
| noon | noon:7 (207) | at_metal | 50 | 1 | 0.89 | 7.483 | 12.460 |
| noon | noon:13 (213) | at_plastic | 41 | 1 | 0.89 | 5.745 | 10.210 |
| afternoon | afternoon:2 (302) | ap_plastic | 20 | 1 | 0.90 | 2.500 | 5.000 |
| afternoon | afternoon:4 (304) | at_plastic | 21 | 1 | 0.90 | 28.496 | 13.211 |
| afternoon | afternoon:5 (305) | at_plastic | 20 | 1 | 0.91 | 5.745 | 11.247 |
| afternoon | afternoon:9 (309) | at_plastic | 28 | 1 | 0.91 | 3.873 | 7.000 |
| afternoon | afternoon:10 (310) | at_plastic | 22 | 1 | 0.91 | 4.062 | 6.708 |
| afternoon | afternoon:13 (313) | at_plastic | 31 | 1 | 0.92 | 3.873 | 8.722 |
| afternoon | afternoon:18 (318) | ap_plastic | 1 | 1 | 0.92 | 4.743 |  |
| afternoon | afternoon:19 (319) | ap_plastic | 1 | 1 | 0.92 | 6.124 |  |
| afternoon | afternoon:20 (320) | ap_metal | 7 | 1 | 0.93 | 5.979 | 5.302 |
| morning | NO_SITE | - | 23 | 4 | | | |
| noon | NO_SITE | - | 30 | 5 | | | |
| afternoon | NO_SITE | - | 38 | 10 | | | |

Sites with at least one miss: 46 of 66. Sites never missed: 20.

## 4. Distinct physical objects behind each miss cell

| session | class | missed boxes | of which on a site | distinct sites | top site (misses) | top-3 share | boxes without site |
|---|---|---|---|---|---|---|---|
| morning | AP | 23 | 20 | 5 | morning:12 (13) | 0.78 | 3 |
| noon | AP | 78 | 73 | 8 | noon:15 (27) | 0.67 | 5 |
| afternoon | AP | 24 | 19 | 10 | afternoon:14 (6) | 0.46 | 5 |
| all | AP | 125 | 112 | 23 | noon:15 (27) | 0.44 | 13 |
| morning | AT | 102 | 101 | 12 | morning:10 (44) | 0.77 | 1 |
| noon | AT | 13 | 13 | 4 | noon:17 (6) | 0.92 | 0 |
| afternoon | AT | 25 | 20 | 10 | afternoon:14 (5) | 0.44 | 5 |
| all | AT | 140 | 134 | 26 | morning:10 (44) | 0.56 | 6 |

By box class (fine):

| session | box class | missed | distinct sites |
|---|---|---|---|
| morning | ap_metal | 9 | 3 |
| morning | ap_plastic | 14 | 2 |
| morning | at_metal | 56 | 4 |
| morning | at_plastic | 46 | 9 |
| noon | ap_metal | 33 | 3 |
| noon | ap_plastic | 45 | 7 |
| noon | at_metal | 6 | 1 |
| noon | at_plastic | 7 | 3 |
| afternoon | ap_metal | 7 | 2 |
| afternoon | ap_plastic | 17 | 9 |
| afternoon | at_metal | 4 | 1 |
| afternoon | at_plastic | 21 | 10 |
