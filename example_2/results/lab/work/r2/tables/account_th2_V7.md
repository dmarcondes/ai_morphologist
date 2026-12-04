# Error account vs session layouts: `work/r2/runs/th2_V7/dev.npz`

Threshold: 0.0. Evaluation: work/lib/evalmines.py count(). Layout: work/r2/layout/layouts.pkl (built from the boxes; analysis only). Tolerance for "on a site": 0.5 x frame AT size (layout-predicted).

## 1. Error counts

| | AP missed | AT missed | answers on no box | total |
|---|---|---|---|---|
| morning | 22 | 105 | 28 | 155 |
| noon | 67 | 3 | 19 | 89 |
| afternoon | 37 | 22 | 19 | 78 |
| all | 126 | 130 | 66 | 322 |

## 2. Answers on no box, by layout category

| category | morning | noon | afternoon | all |
|---|---|---|---|---|
| (a) on a site unboxed in this frame, site boxed in >= 5 frames | 9 | 2 | 9 | 20 |
| (a) on a site unboxed in this frame, site boxed in < 5 frames | 7 | 3 | 0 | 10 |
| (a0) near a site that is boxed in this frame (off-box / duplicate) | 0 | 0 | 0 | 0 |
| (b) on no site of the layout | 9 | 14 | 7 | 30 |
| (c) frame not registered | 3 | 0 | 3 | 6 |

In registered frames: 60 answers on no box; 30 of them on a site unboxed in that frame; 30 within 0.5 AT of some site.

### (a) answers on unboxed sites, by site

| site | class | boxed in frames | answers | frames |
|---|---|---|---|---|
| morning:5 (105) | at_plastic | 44 | 5 | f0043 f0066 f0067 f0068 f0070 |
| morning:16 (116) | ap_metal | 4 | 5 | f0006 f0026 f0032 f0071 f0072 |
| afternoon:16 (316) | ap_metal | 13 | 4 | f0203 f0206 f0207 f0211 |
| noon:20 (220) | ap_metal | 2 | 3 | f0078 f0095 f0143 |
| morning:18 (118) | ap_metal | 9 | 2 | f0020 f0057 |
| morning:22 (122) | ap_metal | 3 | 2 | f0072 f0074 |
| noon:15 (215) | ap_metal | 27 | 2 | f0076 f0147 |
| afternoon:20 (320) | ap_metal | 7 | 2 | f0171 f0172 |
| morning:9 (109) | at_plastic | 51 | 1 | f0066 |
| morning:21 (121) | ap_metal | 6 | 1 | f0030 |
| afternoon:2 (302) | ap_plastic | 20 | 1 | f0183 |
| afternoon:5 (305) | at_plastic | 20 | 1 | f0187 |
| afternoon:17 (317) | ap_plastic | 13 | 1 | f0207 |

### (b) answers on no site (listed individually)

| frame | y | x | score | nearest site | dist to nearest site (AT) | frame AT px |
|---|---|---|---|---|---|---|
| f0006 | 393 | 327 | 0.65 | morning:2 | 0.96 | 54.4 |
| f0007 | 285 | 301 | 0.34 | morning:2 | 0.93 | 55.0 |
| f0027 | 469 | 85 | 0.34 | morning:1 | 3.43 | 26.6 |
| f0043 | 30 | 482 | 12.70 | morning:7 | 27.10 | 15.6 |
| f0043 | 10 | 435 | 0.55 | morning:7 | 27.21 | 15.6 |
| f0043 | 37 | 437 | 0.35 | morning:7 | 25.61 | 15.6 |
| f0058 | 262 | 402 | 0.37 | morning:1 | 3.52 | 28.8 |
| f0067 | 241 | 11 | 0.93 | morning:12 | 10.36 | 15.7 |
| f0072 | 415 | 307 | 2.06 | morning:2 | 1.01 | 53.6 |
| f0089 | 339 | 133 | 0.75 | noon:17 | 1.50 | 44.0 |
| f0096 | 244 | 197 | 1.91 | noon:5 | 5.49 | 48.3 |
| f0097 | 120 | 248 | 2.50 | noon:5 | 5.62 | 51.7 |
| f0102 | 201 | 513 | 0.11 | noon:5 | 5.66 | 24.7 |
| f0107 | 323 | 595 | 2.59 | noon:17 | 7.68 | 26.3 |
| f0109 | 219 | 13 | 0.96 | noon:17 | 12.96 | 25.9 |
| f0112 | 210 | 3 | 0.06 | noon:17 | 13.34 | 24.6 |
| f0117 | 209 | 394 | 0.91 | noon:0 | 5.68 | 20.0 |
| f0138 | 116 | 0 | 0.68 | noon:17 | 13.64 | 13.8 |
| f0140 | 403 | 573 | 0.46 | noon:17 | 8.36 | 26.1 |
| f0141 | 78 | 73 | 0.16 | noon:17 | 8.29 | 27.7 |
| f0143 | 302 | 422 | 0.24 | noon:0 | 5.68 | 29.7 |
| f0146 | 421 | 547 | 0.15 | noon:17 | 7.79 | 18.6 |
| f0150 | 209 | 206 | 0.05 | noon:17 | 7.88 | 14.1 |
| f0177 | 176 | 323 | 1.69 | afternoon:5 | 6.14 | 24.9 |
| f0196 | 354 | 501 | 1.17 | afternoon:17 | 57.83 | 5.9 |
| f0196 | 299 | 620 | 0.58 | afternoon:17 | 63.95 | 5.9 |
| f0197 | 115 | 576 | 1.95 | afternoon:17 | 53.89 | 5.8 |
| f0197 | 32 | 546 | 1.19 | afternoon:11 | 47.53 | 5.8 |
| f0205 | 493 | 407 | 1.58 | afternoon:16 | 0.61 | 17.6 |
| f0207 | 258 | 565 | 0.68 | afternoon:17 | 6.56 | 17.7 |

### (a0) and (c) answers

| frame | category | y | x | score | nearest site | dist (AT) |
|---|---|---|---|---|---|---|
| f0009 | c_unregistered | 94 | 5 | 4.25 |  |  |
| f0009 | c_unregistered | 147 | 14 | 0.52 |  |  |
| f0075 | c_unregistered | 99 | 319 | 0.94 |  |  |
| f0168 | c_unregistered | 376 | 276 | 0.34 |  |  |
| f0216 | c_unregistered | 280 | 425 | 2.52 |  |  |
| f0217 | c_unregistered | 509 | 286 | 4.23 |  |  |

## 3. Misses per physical object

256 missed boxes in total; 236 on a layout site, 20 on boxes without a site (unregistered frame or unmatched box). Cumulative share is of all missed boxes. Full table: `account_th2_V7_objects.tsv`.

| session | site | class | boxes | missed | cum. share | med half-size missed px | med half-size found px |
|---|---|---|---|---|---|---|---|
| morning | morning:10 (110) | at_metal | 50 | 40 | 0.16 | 8.373 | 14.313 |
| morning | morning:6 (106) | at_plastic | 45 | 29 | 0.27 | 8.746 | 13.229 |
| morning | morning:9 (109) | at_plastic | 51 | 16 | 0.33 | 9.470 | 15.000 |
| noon | noon:15 (215) | ap_metal | 27 | 16 | 0.39 | 5.220 | 5.244 |
| noon | noon:1 (201) | ap_plastic | 39 | 15 | 0.45 | 2.739 | 6.084 |
| morning | morning:12 (112) | ap_plastic | 15 | 12 | 0.50 | 6.678 | 7.246 |
| morning | morning:11 (111) | at_metal | 48 | 9 | 0.54 | 6.708 | 10.954 |
| noon | noon:3 (203) | ap_plastic | 39 | 9 | 0.57 | 3.742 | 6.122 |
| noon | noon:4 (204) | ap_plastic | 39 | 8 | 0.60 | 4.795 | 7.246 |
| afternoon | afternoon:14 (314) | ap_plastic | 29 | 7 | 0.63 | 5.500 | 12.752 |
| noon | noon:2 (202) | ap_plastic | 30 | 6 | 0.65 | 3.121 | 5.589 |
| afternoon | afternoon:2 (302) | ap_plastic | 20 | 6 | 0.68 | 2.500 | 5.372 |
| morning | morning:18 (118) | ap_metal | 9 | 5 | 0.70 | 6.745 | 10.723 |
| noon | noon:0 (200) | ap_metal | 27 | 4 | 0.71 | 2.475 | 5.500 |
| afternoon | afternoon:0 (300) | ap_plastic | 13 | 4 | 0.73 | 4.987 | 5.477 |
| afternoon | afternoon:8 (308) | ap_metal | 14 | 4 | 0.74 | 4.622 | 5.098 |
| afternoon | afternoon:20 (320) | ap_metal | 7 | 4 | 0.76 | 4.330 | 5.701 |
| afternoon | afternoon:3 (303) | at_plastic | 14 | 3 | 0.77 | 7.649 | 11.247 |
| afternoon | afternoon:15 (315) | at_metal | 32 | 3 | 0.78 | 4.243 | 7.246 |
| morning | morning:5 (105) | at_plastic | 44 | 2 | 0.79 | 6.975 | 10.601 |
| morning | morning:8 (108) | at_plastic | 51 | 2 | 0.80 | 8.580 | 10.223 |
| noon | noon:9 (209) | at_plastic | 42 | 2 | 0.80 | 6.494 | 9.487 |
| noon | noon:18 (218) | ap_plastic | 2 | 2 | 0.81 | 3.514 |  |
| noon | noon:20 (220) | ap_metal | 2 | 2 | 0.82 | 1.984 |  |
| afternoon | afternoon:1 (301) | ap_plastic | 11 | 2 | 0.83 | 4.106 | 5.000 |
| afternoon | afternoon:4 (304) | at_plastic | 21 | 2 | 0.84 | 6.978 | 15.232 |
| afternoon | afternoon:9 (309) | at_plastic | 28 | 2 | 0.84 | 3.921 | 7.123 |
| afternoon | afternoon:10 (310) | at_plastic | 22 | 2 | 0.85 | 4.123 | 6.925 |
| afternoon | afternoon:11 (311) | at_plastic | 31 | 2 | 0.86 | 4.077 | 8.660 |
| afternoon | afternoon:13 (313) | at_plastic | 31 | 2 | 0.87 | 4.282 | 8.944 |
| morning | morning:7 (107) | at_plastic | 45 | 1 | 0.87 | 6.708 | 9.082 |
| morning | morning:14 (114) | at_plastic | 1 | 1 | 0.88 | 7.483 |  |
| morning | morning:15 (115) | at_plastic | 3 | 1 | 0.88 | 4.873 | 9.846 |
| morning | morning:16 (116) | ap_metal | 4 | 1 | 0.88 | 5.500 | 8.646 |
| morning | morning:17 (117) | ap_plastic | 1 | 1 | 0.89 | 8.485 |  |
| morning | morning:19 (119) | at_plastic | 1 | 1 | 0.89 | 8.155 |  |
| morning | morning:20 (120) | at_plastic | 1 | 1 | 0.89 | 6.344 |  |
| morning | morning:23 (123) | at_metal | 1 | 1 | 0.90 | 11.906 |  |
| noon | noon:13 (213) | at_plastic | 41 | 1 | 0.90 | 5.745 | 10.210 |
| afternoon | afternoon:5 (305) | at_plastic | 20 | 1 | 0.91 | 9.708 | 11.247 |
| afternoon | afternoon:12 (312) | at_plastic | 30 | 1 | 0.91 | 5.745 | 8.485 |
| afternoon | afternoon:16 (316) | ap_metal | 13 | 1 | 0.91 | 6.481 | 7.114 |
| afternoon | afternoon:18 (318) | ap_plastic | 1 | 1 | 0.92 | 4.743 |  |
| afternoon | afternoon:19 (319) | ap_plastic | 1 | 1 | 0.92 | 6.124 |  |
| morning | NO_SITE | - | 23 | 4 | | | |
| noon | NO_SITE | - | 30 | 5 | | | |
| afternoon | NO_SITE | - | 38 | 11 | | | |

Sites with at least one miss: 44 of 66. Sites never missed: 22.

## 4. Distinct physical objects behind each miss cell

| session | class | missed boxes | of which on a site | distinct sites | top site (misses) | top-3 share | boxes without site |
|---|---|---|---|---|---|---|---|
| morning | AP | 22 | 19 | 4 | morning:12 (12) | 0.82 | 3 |
| noon | AP | 67 | 62 | 8 | noon:15 (16) | 0.60 | 5 |
| afternoon | AP | 37 | 30 | 10 | afternoon:14 (6) | 0.43 | 7 |
| all | AP | 126 | 111 | 22 | noon:15 (16) | 0.34 | 15 |
| morning | AT | 105 | 104 | 12 | morning:10 (40) | 0.81 | 1 |
| noon | AT | 3 | 3 | 2 | noon:9 (2) | 1.00 | 0 |
| afternoon | AT | 22 | 18 | 11 | afternoon:15 (3) | 0.32 | 4 |
| all | AT | 130 | 125 | 25 | morning:10 (40) | 0.65 | 5 |

By box class (fine):

| session | box class | missed | distinct sites |
|---|---|---|---|
| morning | ap_metal | 9 | 2 |
| morning | ap_plastic | 13 | 2 |
| morning | at_metal | 51 | 4 |
| morning | at_plastic | 54 | 8 |
| noon | ap_metal | 22 | 3 |
| noon | ap_plastic | 45 | 7 |
| noon | at_metal | 0 | 0 |
| noon | at_plastic | 3 | 2 |
| afternoon | ap_metal | 13 | 2 |
| afternoon | ap_plastic | 24 | 9 |
| afternoon | at_metal | 0 | 0 |
| afternoon | at_plastic | 22 | 11 |
