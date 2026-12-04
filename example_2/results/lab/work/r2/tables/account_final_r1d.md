# Error account vs session layouts: `work/runs/final_r1d/pred.npz`

Threshold: 0.0. Evaluation: work/lib/evalmines.py count(). Layout: work/r2/layout/layouts.pkl (built from the boxes; analysis only). Tolerance for "on a site": 0.5 x frame AT size (layout-predicted).

## 1. Error counts

| | AP missed | AT missed | answers on no box | total |
|---|---|---|---|---|
| morning | 23 | 91 | 24 | 138 |
| noon | 82 | 9 | 7 | 98 |
| afternoon | 44 | 28 | 14 | 86 |
| all | 149 | 128 | 45 | 322 |

## 2. Answers on no box, by layout category

| category | morning | noon | afternoon | all |
|---|---|---|---|---|
| (a) on a site unboxed in this frame, site boxed in >= 5 frames | 8 | 1 | 3 | 12 |
| (a) on a site unboxed in this frame, site boxed in < 5 frames | 8 | 2 | 0 | 10 |
| (a0) near a site that is boxed in this frame (off-box / duplicate) | 1 | 0 | 0 | 1 |
| (b) on no site of the layout | 5 | 4 | 9 | 18 |
| (c) frame not registered | 2 | 0 | 2 | 4 |

In registered frames: 41 answers on no box; 22 of them on a site unboxed in that frame; 23 within 0.5 AT of some site.

### (a) answers on unboxed sites, by site

| site | class | boxed in frames | answers | frames |
|---|---|---|---|---|
| morning:16 (116) | ap_metal | 4 | 6 | f0006 f0026 f0032 f0058 f0071 f0072 |
| morning:5 (105) | at_plastic | 44 | 4 | f0066 f0067 f0068 f0070 |
| morning:18 (118) | ap_metal | 9 | 3 | f0020 f0057 f0063 |
| morning:22 (122) | ap_metal | 3 | 2 | f0072 f0074 |
| noon:20 (220) | ap_metal | 2 | 2 | f0095 f0143 |
| morning:9 (109) | at_plastic | 51 | 1 | f0066 |
| noon:15 (215) | ap_metal | 27 | 1 | f0147 |
| afternoon:5 (305) | at_plastic | 20 | 1 | f0187 |
| afternoon:17 (317) | ap_plastic | 13 | 1 | f0207 |
| afternoon:20 (320) | ap_metal | 7 | 1 | f0171 |

### (b) answers on no site (listed individually)

| frame | y | x | score | nearest site | dist to nearest site (AT) | frame AT px |
|---|---|---|---|---|---|---|
| f0014 | 406 | 188 | 0.60 | morning:12 | 5.44 | 25.1 |
| f0043 | 30 | 482 | 12.25 | morning:7 | 27.10 | 15.6 |
| f0043 | 37 | 437 | 2.41 | morning:7 | 25.61 | 15.6 |
| f0060 | 80 | 542 | 0.25 | morning:12 | 5.13 | 28.4 |
| f0069 | 389 | 206 | 0.20 | morning:12 | 5.63 | 15.9 |
| f0096 | 244 | 197 | 0.55 | noon:5 | 5.49 | 48.3 |
| f0097 | 117 | 248 | 3.12 | noon:0 | 5.65 | 51.7 |
| f0107 | 323 | 595 | 1.63 | noon:17 | 7.68 | 26.3 |
| f0157 | 343 | 191 | 0.48 | noon:0 | 1.39 | 46.4 |
| f0160 | 236 | 554 | 1.29 | afternoon:17 | 3.98 | 50.0 |
| f0161 | 208 | 525 | 2.29 | afternoon:17 | 4.07 | 48.9 |
| f0162 | 208 | 512 | 1.48 | afternoon:17 | 4.06 | 47.5 |
| f0163 | 122 | 486 | 0.36 | afternoon:17 | 4.01 | 45.1 |
| f0176 | 502 | 447 | 0.77 | afternoon:3 | 15.81 | 26.5 |
| f0197 | 122 | 571 | 5.25 | afternoon:17 | 53.20 | 5.8 |
| f0197 | 46 | 545 | 1.96 | afternoon:11 | 47.42 | 5.8 |
| f0213 | 15 | 585 | 0.83 | afternoon:1 | 2.59 | 48.4 |
| f0213 | 327 | 367 | 0.67 | afternoon:10 | 2.78 | 48.4 |

### (a0) and (c) answers

| frame | category | y | x | score | nearest site | dist (AT) |
|---|---|---|---|---|---|---|
| f0006 | a0_boxed_site | 467 | 483 | 0.11 | morning:22 | 0.249 |
| f0009 | c_unregistered | 94 | 5 | 0.64 |  |  |
| f0075 | c_unregistered | 102 | 317 | 1.20 |  |  |
| f0216 | c_unregistered | 280 | 425 | 3.71 |  |  |
| f0217 | c_unregistered | 509 | 286 | 7.34 |  |  |

## 3. Misses per physical object

277 missed boxes in total; 254 on a layout site, 23 on boxes without a site (unregistered frame or unmatched box). Cumulative share is of all missed boxes. Full table: `account_final_r1d_objects.tsv`.

| session | site | class | boxes | missed | cum. share | med half-size missed px | med half-size found px |
|---|---|---|---|---|---|---|---|
| morning | morning:10 (110) | at_metal | 50 | 40 | 0.14 | 8.373 | 14.313 |
| noon | noon:15 (215) | ap_metal | 27 | 27 | 0.24 | 5.244 |  |
| morning | morning:6 (106) | at_plastic | 45 | 23 | 0.32 | 8.485 | 13.000 |
| noon | noon:1 (201) | ap_plastic | 39 | 15 | 0.38 | 2.739 | 6.084 |
| morning | morning:12 (112) | ap_plastic | 15 | 13 | 0.43 | 6.837 | 7.848 |
| noon | noon:4 (204) | ap_plastic | 39 | 11 | 0.47 | 4.899 | 7.681 |
| morning | morning:9 (109) | at_plastic | 51 | 10 | 0.50 | 7.996 | 12.990 |
| noon | noon:3 (203) | ap_plastic | 39 | 10 | 0.54 | 3.621 | 6.245 |
| morning | morning:11 (111) | at_metal | 48 | 9 | 0.57 | 6.982 | 10.747 |
| afternoon | afternoon:0 (300) | ap_plastic | 13 | 8 | 0.60 | 5.589 | 4.000 |
| afternoon | afternoon:14 (314) | ap_plastic | 29 | 8 | 0.63 | 5.872 | 12.757 |
| noon | noon:2 (202) | ap_plastic | 30 | 7 | 0.65 | 3.742 | 5.701 |
| noon | noon:17 (217) | at_metal | 30 | 5 | 0.67 | 6.423 | 9.220 |
| afternoon | afternoon:8 (308) | ap_metal | 14 | 5 | 0.69 | 4.500 | 5.196 |
| afternoon | afternoon:20 (320) | ap_metal | 7 | 5 | 0.71 | 5.196 | 5.973 |
| morning | morning:18 (118) | ap_metal | 9 | 4 | 0.72 | 7.114 | 10.198 |
| noon | noon:0 (200) | ap_metal | 27 | 4 | 0.74 | 2.475 | 5.500 |
| afternoon | afternoon:1 (301) | ap_plastic | 11 | 4 | 0.75 | 4.621 | 4.743 |
| afternoon | afternoon:2 (302) | ap_plastic | 20 | 4 | 0.77 | 2.500 | 5.220 |
| afternoon | afternoon:3 (303) | at_plastic | 14 | 4 | 0.78 | 7.932 | 11.497 |
| noon | noon:9 (209) | at_plastic | 42 | 3 | 0.79 | 7.937 | 9.487 |
| afternoon | afternoon:9 (309) | at_plastic | 28 | 3 | 0.80 | 3.873 | 7.246 |
| afternoon | afternoon:11 (311) | at_plastic | 31 | 3 | 0.81 | 4.000 | 9.204 |
| afternoon | afternoon:13 (313) | at_plastic | 31 | 3 | 0.82 | 3.873 | 9.472 |
| morning | morning:8 (108) | at_plastic | 51 | 2 | 0.83 | 8.580 | 10.223 |
| noon | noon:18 (218) | ap_plastic | 2 | 2 | 0.84 | 3.514 |  |
| noon | noon:20 (220) | ap_metal | 2 | 2 | 0.84 | 1.984 |  |
| afternoon | afternoon:10 (310) | at_plastic | 22 | 2 | 0.85 | 4.123 | 6.925 |
| afternoon | afternoon:12 (312) | at_plastic | 30 | 2 | 0.86 | 5.372 | 8.573 |
| afternoon | afternoon:15 (315) | at_metal | 32 | 2 | 0.87 | 4.792 | 7.228 |
| morning | morning:5 (105) | at_plastic | 44 | 1 | 0.87 | 7.746 | 10.247 |
| morning | morning:7 (107) | at_plastic | 45 | 1 | 0.87 | 6.708 | 9.082 |
| morning | morning:14 (114) | at_plastic | 1 | 1 | 0.88 | 7.483 |  |
| morning | morning:15 (115) | at_plastic | 3 | 1 | 0.88 | 4.873 | 9.846 |
| morning | morning:16 (116) | ap_metal | 4 | 1 | 0.88 | 5.500 | 8.646 |
| morning | morning:17 (117) | ap_plastic | 1 | 1 | 0.89 | 8.485 |  |
| morning | morning:19 (119) | at_plastic | 1 | 1 | 0.89 | 8.155 |  |
| morning | morning:20 (120) | at_plastic | 1 | 1 | 0.90 | 6.344 |  |
| morning | morning:23 (123) | at_metal | 1 | 1 | 0.90 | 11.906 |  |
| noon | noon:13 (213) | at_plastic | 41 | 1 | 0.90 | 5.745 | 10.210 |
| afternoon | afternoon:4 (304) | at_plastic | 21 | 1 | 0.91 | 7.211 | 14.964 |
| afternoon | afternoon:16 (316) | ap_metal | 13 | 1 | 0.91 | 6.481 | 7.114 |
| afternoon | afternoon:18 (318) | ap_plastic | 1 | 1 | 0.91 | 4.743 |  |
| afternoon | afternoon:19 (319) | ap_plastic | 1 | 1 | 0.92 | 6.124 |  |
| morning | NO_SITE | - | 23 | 4 | | | |
| noon | NO_SITE | - | 30 | 4 | | | |
| afternoon | NO_SITE | - | 38 | 15 | | | |

Sites with at least one miss: 44 of 66. Sites never missed: 22.

## 4. Distinct physical objects behind each miss cell

| session | class | missed boxes | of which on a site | distinct sites | top site (misses) | top-3 share | boxes without site |
|---|---|---|---|---|---|---|---|
| morning | AP | 23 | 20 | 5 | morning:12 (13) | 0.78 | 3 |
| noon | AP | 82 | 78 | 8 | noon:15 (27) | 0.65 | 4 |
| afternoon | AP | 44 | 36 | 10 | afternoon:0 (8) | 0.43 | 8 |
| all | AP | 149 | 134 | 23 | noon:15 (27) | 0.37 | 15 |
| morning | AT | 91 | 90 | 12 | morning:10 (40) | 0.79 | 1 |
| noon | AT | 9 | 9 | 3 | noon:17 (5) | 1.00 | 0 |
| afternoon | AT | 28 | 21 | 10 | afternoon:13 (3) | 0.32 | 7 |
| all | AT | 128 | 120 | 25 | morning:10 (40) | 0.56 | 8 |

By box class (fine):

| session | box class | missed | distinct sites |
|---|---|---|---|
| morning | ap_metal | 9 | 3 |
| morning | ap_plastic | 14 | 2 |
| morning | at_metal | 50 | 4 |
| morning | at_plastic | 41 | 9 |
| noon | ap_metal | 33 | 3 |
| noon | ap_plastic | 49 | 7 |
| noon | at_metal | 5 | 1 |
| noon | at_plastic | 4 | 2 |
| afternoon | ap_metal | 15 | 3 |
| afternoon | ap_plastic | 29 | 9 |
| afternoon | at_metal | 1 | 1 |
| afternoon | at_plastic | 27 | 10 |
