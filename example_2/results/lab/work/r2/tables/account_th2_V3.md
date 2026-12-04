# Error account vs session layouts: `work/r2/runs/th2_V3/dev.npz`

Threshold: 0.0. Evaluation: work/lib/evalmines.py count(). Layout: work/r2/layout/layouts.pkl (built from the boxes; analysis only). Tolerance for "on a site": 0.5 x frame AT size (layout-predicted).

## 1. Error counts

| | AP missed | AT missed | answers on no box | total |
|---|---|---|---|---|
| morning | 22 | 120 | 26 | 168 |
| noon | 78 | 3 | 15 | 96 |
| afternoon | 37 | 26 | 14 | 77 |
| all | 137 | 149 | 55 | 341 |

## 2. Answers on no box, by layout category

| category | morning | noon | afternoon | all |
|---|---|---|---|---|
| (a) on a site unboxed in this frame, site boxed in >= 5 frames | 9 | 1 | 5 | 15 |
| (a) on a site unboxed in this frame, site boxed in < 5 frames | 7 | 3 | 0 | 10 |
| (a0) near a site that is boxed in this frame (off-box / duplicate) | 0 | 1 | 0 | 1 |
| (b) on no site of the layout | 7 | 10 | 5 | 22 |
| (c) frame not registered | 3 | 0 | 4 | 7 |

In registered frames: 48 answers on no box; 25 of them on a site unboxed in that frame; 26 within 0.5 AT of some site.

### (a) answers on unboxed sites, by site

| site | class | boxed in frames | answers | frames |
|---|---|---|---|---|
| morning:16 (116) | ap_metal | 4 | 5 | f0006 f0026 f0032 f0071 f0072 |
| morning:5 (105) | at_plastic | 44 | 4 | f0066 f0067 f0068 f0070 |
| morning:18 (118) | ap_metal | 9 | 4 | f0020 f0030 f0057 f0059 |
| noon:20 (220) | ap_metal | 2 | 3 | f0095 f0113 f0143 |
| morning:22 (122) | ap_metal | 3 | 2 | f0072 f0074 |
| afternoon:20 (320) | ap_metal | 7 | 2 | f0171 f0172 |
| morning:9 (109) | at_plastic | 51 | 1 | f0066 |
| noon:15 (215) | ap_metal | 27 | 1 | f0147 |
| afternoon:2 (302) | ap_plastic | 20 | 1 | f0183 |
| afternoon:5 (305) | at_plastic | 20 | 1 | f0187 |
| afternoon:17 (317) | ap_plastic | 13 | 1 | f0207 |

### (b) answers on no site (listed individually)

| frame | y | x | score | nearest site | dist to nearest site (AT) | frame AT px |
|---|---|---|---|---|---|---|
| f0007 | 288 | 300 | 0.40 | morning:2 | 0.98 | 55.0 |
| f0027 | 469 | 85 | 0.66 | morning:1 | 3.43 | 26.6 |
| f0043 | 30 | 482 | 12.09 | morning:7 | 27.10 | 15.6 |
| f0043 | 37 | 437 | 0.66 | morning:7 | 25.61 | 15.6 |
| f0043 | 0 | 427 | 0.51 | morning:7 | 27.67 | 15.6 |
| f0058 | 262 | 402 | 0.65 | morning:1 | 3.52 | 28.8 |
| f0067 | 241 | 11 | 1.01 | morning:12 | 10.36 | 15.7 |
| f0096 | 244 | 197 | 1.04 | noon:5 | 5.49 | 48.3 |
| f0097 | 117 | 248 | 2.23 | noon:0 | 5.65 | 51.7 |
| f0107 | 323 | 595 | 2.71 | noon:17 | 7.68 | 26.3 |
| f0109 | 224 | 13 | 0.11 | noon:17 | 12.91 | 25.9 |
| f0117 | 209 | 392 | 0.51 | noon:0 | 5.63 | 20.0 |
| f0140 | 403 | 573 | 0.54 | noon:17 | 8.36 | 26.1 |
| f0141 | 78 | 73 | 0.32 | noon:17 | 8.29 | 27.7 |
| f0143 | 300 | 422 | 0.33 | noon:0 | 5.70 | 29.7 |
| f0146 | 421 | 547 | 0.21 | noon:17 | 7.79 | 18.6 |
| f0150 | 208 | 207 | 0.13 | noon:17 | 7.81 | 14.1 |
| f0176 | 501 | 447 | 0.16 | afternoon:3 | 15.78 | 26.5 |
| f0196 | 354 | 501 | 1.15 | afternoon:17 | 57.83 | 5.9 |
| f0196 | 299 | 620 | 0.56 | afternoon:17 | 63.95 | 5.9 |
| f0197 | 115 | 576 | 2.13 | afternoon:17 | 53.89 | 5.8 |
| f0197 | 40 | 547 | 1.42 | afternoon:11 | 47.72 | 5.8 |

### (a0) and (c) answers

| frame | category | y | x | score | nearest site | dist (AT) |
|---|---|---|---|---|---|---|
| f0009 | c_unregistered | 94 | 5 | 4.23 |  |  |
| f0009 | c_unregistered | 147 | 14 | 0.23 |  |  |
| f0075 | c_unregistered | 102 | 317 | 0.56 |  |  |
| f0096 | a0_boxed_site | 50 | 555 | 3.13 | noon:4 | 0.125 |
| f0168 | c_unregistered | 373 | 276 | 0.48 |  |  |
| f0195 | c_unregistered | 372 | 610 | 0.17 |  |  |
| f0216 | c_unregistered | 280 | 426 | 2.40 |  |  |
| f0217 | c_unregistered | 510 | 283 | 4.28 |  |  |

## 3. Misses per physical object

286 missed boxes in total; 265 on a layout site, 21 on boxes without a site (unregistered frame or unmatched box). Cumulative share is of all missed boxes. Full table: `account_th2_V3_objects.tsv`.

| session | site | class | boxes | missed | cum. share | med half-size missed px | med half-size found px |
|---|---|---|---|---|---|---|---|
| morning | morning:10 (110) | at_metal | 50 | 40 | 0.14 | 8.373 | 14.313 |
| morning | morning:6 (106) | at_plastic | 45 | 29 | 0.24 | 8.746 | 13.229 |
| noon | noon:15 (215) | ap_metal | 27 | 26 | 0.33 | 5.244 | 7.000 |
| morning | morning:9 (109) | at_plastic | 51 | 22 | 0.41 | 9.861 | 15.500 |
| morning | morning:11 (111) | at_metal | 48 | 15 | 0.46 | 7.746 | 11.726 |
| noon | noon:1 (201) | ap_plastic | 39 | 15 | 0.51 | 2.739 | 6.084 |
| morning | morning:12 (112) | ap_plastic | 15 | 12 | 0.56 | 6.678 | 7.246 |
| noon | noon:3 (203) | ap_plastic | 39 | 9 | 0.59 | 3.742 | 6.122 |
| noon | noon:4 (204) | ap_plastic | 39 | 9 | 0.62 | 4.690 | 7.447 |
| afternoon | afternoon:14 (314) | ap_plastic | 29 | 8 | 0.65 | 5.872 | 12.757 |
| morning | morning:8 (108) | at_plastic | 51 | 6 | 0.67 | 9.156 | 10.223 |
| noon | noon:2 (202) | ap_plastic | 30 | 6 | 0.69 | 3.121 | 5.589 |
| afternoon | afternoon:2 (302) | ap_plastic | 20 | 6 | 0.71 | 2.500 | 5.372 |
| morning | morning:18 (118) | ap_metal | 9 | 4 | 0.72 | 7.114 | 10.198 |
| noon | noon:0 (200) | ap_metal | 27 | 4 | 0.74 | 2.475 | 5.500 |
| afternoon | afternoon:0 (300) | ap_plastic | 13 | 4 | 0.75 | 4.987 | 5.477 |
| afternoon | afternoon:8 (308) | ap_metal | 14 | 4 | 0.77 | 4.622 | 5.098 |
| afternoon | afternoon:3 (303) | at_plastic | 14 | 3 | 0.78 | 7.649 | 11.247 |
| afternoon | afternoon:4 (304) | at_plastic | 21 | 3 | 0.79 | 7.211 | 14.964 |
| afternoon | afternoon:9 (309) | at_plastic | 28 | 3 | 0.80 | 3.873 | 7.246 |
| afternoon | afternoon:12 (312) | at_plastic | 30 | 3 | 0.81 | 5.745 | 8.660 |
| afternoon | afternoon:16 (316) | ap_metal | 13 | 3 | 0.82 | 6.481 | 7.996 |
| afternoon | afternoon:20 (320) | ap_metal | 7 | 3 | 0.83 | 3.464 | 5.555 |
| morning | morning:5 (105) | at_plastic | 44 | 2 | 0.84 | 6.975 | 10.601 |
| noon | noon:9 (209) | at_plastic | 42 | 2 | 0.84 | 6.494 | 9.487 |
| noon | noon:18 (218) | ap_plastic | 2 | 2 | 0.85 | 3.514 |  |
| noon | noon:20 (220) | ap_metal | 2 | 2 | 0.86 | 1.984 |  |
| afternoon | afternoon:1 (301) | ap_plastic | 11 | 2 | 0.86 | 4.106 | 5.000 |
| afternoon | afternoon:10 (310) | at_plastic | 22 | 2 | 0.87 | 4.123 | 6.925 |
| afternoon | afternoon:11 (311) | at_plastic | 31 | 2 | 0.88 | 4.077 | 8.660 |
| afternoon | afternoon:13 (313) | at_plastic | 31 | 2 | 0.88 | 4.282 | 8.944 |
| morning | morning:7 (107) | at_plastic | 45 | 1 | 0.89 | 6.708 | 9.082 |
| morning | morning:14 (114) | at_plastic | 1 | 1 | 0.89 | 7.483 |  |
| morning | morning:15 (115) | at_plastic | 3 | 1 | 0.90 | 4.873 | 9.846 |
| morning | morning:16 (116) | ap_metal | 4 | 1 | 0.90 | 5.500 | 8.646 |
| morning | morning:17 (117) | ap_plastic | 1 | 1 | 0.90 | 8.485 |  |
| morning | morning:19 (119) | at_plastic | 1 | 1 | 0.91 | 8.155 |  |
| morning | morning:20 (120) | at_plastic | 1 | 1 | 0.91 | 6.344 |  |
| morning | morning:23 (123) | at_metal | 1 | 1 | 0.91 | 11.906 |  |
| noon | noon:13 (213) | at_plastic | 41 | 1 | 0.92 | 5.745 | 10.210 |
| afternoon | afternoon:5 (305) | at_plastic | 20 | 1 | 0.92 | 9.708 | 11.247 |
| afternoon | afternoon:15 (315) | at_metal | 32 | 1 | 0.92 | 7.348 | 7.211 |
| afternoon | afternoon:19 (319) | ap_plastic | 1 | 1 | 0.93 | 6.124 |  |
| morning | NO_SITE | - | 23 | 4 | | | |
| noon | NO_SITE | - | 30 | 5 | | | |
| afternoon | NO_SITE | - | 38 | 12 | | | |

Sites with at least one miss: 43 of 66. Sites never missed: 23.

## 4. Distinct physical objects behind each miss cell

| session | class | missed boxes | of which on a site | distinct sites | top site (misses) | top-3 share | boxes without site |
|---|---|---|---|---|---|---|---|
| morning | AP | 22 | 19 | 5 | morning:12 (12) | 0.77 | 3 |
| noon | AP | 78 | 73 | 8 | noon:15 (26) | 0.64 | 5 |
| afternoon | AP | 37 | 30 | 9 | afternoon:14 (6) | 0.43 | 7 |
| all | AP | 137 | 122 | 22 | noon:15 (26) | 0.39 | 15 |
| morning | AT | 120 | 119 | 12 | morning:10 (40) | 0.75 | 1 |
| noon | AT | 3 | 3 | 2 | noon:9 (2) | 1.00 | 0 |
| afternoon | AT | 26 | 21 | 11 | afternoon:12 (3) | 0.35 | 5 |
| all | AT | 149 | 143 | 25 | morning:10 (40) | 0.60 | 6 |

By box class (fine):

| session | box class | missed | distinct sites |
|---|---|---|---|
| morning | ap_metal | 9 | 3 |
| morning | ap_plastic | 13 | 2 |
| morning | at_metal | 56 | 4 |
| morning | at_plastic | 64 | 9 |
| noon | ap_metal | 32 | 3 |
| noon | ap_plastic | 46 | 7 |
| noon | at_metal | 0 | 0 |
| noon | at_plastic | 3 | 2 |
| afternoon | ap_metal | 14 | 3 |
| afternoon | ap_plastic | 23 | 8 |
| afternoon | at_metal | 1 | 1 |
| afternoon | at_plastic | 25 | 11 |
