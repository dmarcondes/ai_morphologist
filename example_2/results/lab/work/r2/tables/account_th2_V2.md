# Error account vs session layouts: `work/r2/runs/th2_V2/dev.npz`

Threshold: 0.0. Evaluation: work/lib/evalmines.py count(). Layout: work/r2/layout/layouts.pkl (built from the boxes; analysis only). Tolerance for "on a site": 0.5 x frame AT size (layout-predicted).

## 1. Error counts

| | AP missed | AT missed | answers on no box | total |
|---|---|---|---|---|
| morning | 21 | 106 | 29 | 156 |
| noon | 77 | 5 | 12 | 94 |
| afternoon | 34 | 25 | 14 | 73 |
| all | 132 | 136 | 55 | 323 |

## 2. Answers on no box, by layout category

| category | morning | noon | afternoon | all |
|---|---|---|---|---|
| (a) on a site unboxed in this frame, site boxed in >= 5 frames | 10 | 1 | 5 | 16 |
| (a) on a site unboxed in this frame, site boxed in < 5 frames | 7 | 2 | 0 | 9 |
| (a0) near a site that is boxed in this frame (off-box / duplicate) | 0 | 0 | 1 | 1 |
| (b) on no site of the layout | 10 | 9 | 5 | 24 |
| (c) frame not registered | 2 | 0 | 3 | 5 |

In registered frames: 50 answers on no box; 25 of them on a site unboxed in that frame; 26 within 0.5 AT of some site.

### (a) answers on unboxed sites, by site

| site | class | boxed in frames | answers | frames |
|---|---|---|---|---|
| morning:16 (116) | ap_metal | 4 | 5 | f0006 f0026 f0032 f0071 f0072 |
| morning:18 (118) | ap_metal | 9 | 5 | f0020 f0030 f0057 f0058 f0059 |
| morning:5 (105) | at_plastic | 44 | 4 | f0066 f0067 f0068 f0070 |
| morning:22 (122) | ap_metal | 3 | 2 | f0072 f0074 |
| noon:20 (220) | ap_metal | 2 | 2 | f0095 f0143 |
| afternoon:20 (320) | ap_metal | 7 | 2 | f0171 f0172 |
| morning:9 (109) | at_plastic | 51 | 1 | f0066 |
| noon:15 (215) | ap_metal | 27 | 1 | f0147 |
| afternoon:2 (302) | ap_plastic | 20 | 1 | f0183 |
| afternoon:5 (305) | at_plastic | 20 | 1 | f0187 |
| afternoon:17 (317) | ap_plastic | 13 | 1 | f0207 |

### (b) answers on no site (listed individually)

| frame | y | x | score | nearest site | dist to nearest site (AT) | frame AT px |
|---|---|---|---|---|---|---|
| f0008 | 79 | 282 | 0.48 | morning:11 | 0.88 | 51.5 |
| f0011 | 67 | 413 | 0.42 | morning:7 | 16.07 | 23.5 |
| f0027 | 469 | 85 | 1.06 | morning:1 | 3.43 | 26.6 |
| f0043 | 30 | 482 | 11.78 | morning:7 | 27.10 | 15.6 |
| f0043 | 37 | 437 | 0.94 | morning:7 | 25.61 | 15.6 |
| f0058 | 263 | 403 | 1.07 | morning:1 | 3.55 | 28.8 |
| f0066 | 287 | 28 | 0.23 | morning:12 | 10.59 | 15.4 |
| f0067 | 241 | 11 | 1.44 | morning:12 | 10.36 | 15.7 |
| f0073 | 497 | 4 | 0.16 | morning:1 | 2.71 | 53.6 |
| f0073 | 347 | 320 | 0.09 | morning:2 | 1.01 | 53.6 |
| f0081 | 276 | 181 | 0.28 | noon:0 | 1.22 | 48.3 |
| f0096 | 244 | 197 | 1.30 | noon:5 | 5.49 | 48.3 |
| f0097 | 117 | 248 | 2.46 | noon:0 | 5.65 | 51.7 |
| f0107 | 325 | 598 | 2.67 | noon:17 | 7.79 | 26.3 |
| f0109 | 224 | 13 | 0.12 | noon:17 | 12.91 | 25.9 |
| f0117 | 209 | 392 | 0.35 | noon:0 | 5.63 | 20.0 |
| f0140 | 403 | 573 | 0.73 | noon:17 | 8.36 | 26.1 |
| f0143 | 300 | 422 | 0.64 | noon:0 | 5.70 | 29.7 |
| f0146 | 421 | 547 | 0.26 | noon:17 | 7.79 | 18.6 |
| f0176 | 501 | 447 | 0.23 | afternoon:3 | 15.78 | 26.5 |
| f0196 | 354 | 501 | 1.24 | afternoon:17 | 57.83 | 5.9 |
| f0196 | 299 | 620 | 0.65 | afternoon:17 | 63.95 | 5.9 |
| f0197 | 123 | 572 | 0.19 | afternoon:17 | 53.40 | 5.8 |
| f0207 | 259 | 568 | 0.18 | afternoon:17 | 6.71 | 17.7 |

### (a0) and (c) answers

| frame | category | y | x | score | nearest site | dist (AT) |
|---|---|---|---|---|---|---|
| f0009 | c_unregistered | 94 | 5 | 4.36 |  |  |
| f0075 | c_unregistered | 102 | 317 | 0.72 |  |  |
| f0195 | c_unregistered | 372 | 610 | 0.22 |  |  |
| f0210 | a0_boxed_site | 287 | 265 | 0.52 | afternoon:3 | 0.328 |
| f0216 | c_unregistered | 280 | 426 | 3.56 |  |  |
| f0217 | c_unregistered | 510 | 283 | 4.92 |  |  |

## 3. Misses per physical object

268 missed boxes in total; 248 on a layout site, 20 on boxes without a site (unregistered frame or unmatched box). Cumulative share is of all missed boxes. Full table: `account_th2_V2_objects.tsv`.

| session | site | class | boxes | missed | cum. share | med half-size missed px | med half-size found px |
|---|---|---|---|---|---|---|---|
| morning | morning:10 (110) | at_metal | 50 | 39 | 0.15 | 8.246 | 11.990 |
| morning | morning:6 (106) | at_plastic | 45 | 27 | 0.25 | 8.485 | 13.114 |
| noon | noon:15 (215) | ap_metal | 27 | 25 | 0.34 | 5.244 | 6.122 |
| morning | morning:9 (109) | at_plastic | 51 | 17 | 0.40 | 8.718 | 14.848 |
| noon | noon:1 (201) | ap_plastic | 39 | 15 | 0.46 | 2.739 | 6.084 |
| morning | morning:11 (111) | at_metal | 48 | 12 | 0.50 | 7.315 | 11.090 |
| morning | morning:12 (112) | ap_plastic | 15 | 12 | 0.55 | 6.678 | 7.246 |
| noon | noon:3 (203) | ap_plastic | 39 | 9 | 0.58 | 3.742 | 6.122 |
| noon | noon:4 (204) | ap_plastic | 39 | 9 | 0.62 | 4.690 | 7.447 |
| afternoon | afternoon:14 (314) | ap_plastic | 29 | 8 | 0.65 | 5.872 | 12.757 |
| noon | noon:2 (202) | ap_plastic | 30 | 6 | 0.67 | 3.121 | 5.589 |
| afternoon | afternoon:2 (302) | ap_plastic | 20 | 6 | 0.69 | 2.500 | 5.372 |
| morning | morning:18 (118) | ap_metal | 9 | 4 | 0.71 | 7.114 | 10.198 |
| noon | noon:0 (200) | ap_metal | 27 | 4 | 0.72 | 2.475 | 5.500 |
| afternoon | afternoon:0 (300) | ap_plastic | 13 | 4 | 0.74 | 4.987 | 5.477 |
| morning | morning:8 (108) | at_plastic | 51 | 3 | 0.75 | 8.944 | 10.223 |
| afternoon | afternoon:4 (304) | at_plastic | 21 | 3 | 0.76 | 7.211 | 14.964 |
| afternoon | afternoon:8 (308) | ap_metal | 14 | 3 | 0.77 | 4.500 | 5.000 |
| afternoon | afternoon:9 (309) | at_plastic | 28 | 3 | 0.78 | 3.873 | 7.246 |
| afternoon | afternoon:12 (312) | at_plastic | 30 | 3 | 0.79 | 5.745 | 8.660 |
| afternoon | afternoon:20 (320) | ap_metal | 7 | 3 | 0.80 | 3.464 | 5.555 |
| morning | morning:5 (105) | at_plastic | 44 | 2 | 0.81 | 6.975 | 10.601 |
| noon | noon:9 (209) | at_plastic | 42 | 2 | 0.82 | 6.494 | 9.487 |
| noon | noon:17 (217) | at_metal | 30 | 2 | 0.82 | 7.203 | 8.732 |
| noon | noon:18 (218) | ap_plastic | 2 | 2 | 0.83 | 3.514 |  |
| noon | noon:20 (220) | ap_metal | 2 | 2 | 0.84 | 1.984 |  |
| afternoon | afternoon:1 (301) | ap_plastic | 11 | 2 | 0.85 | 4.106 | 5.000 |
| afternoon | afternoon:3 (303) | at_plastic | 14 | 2 | 0.85 | 6.229 | 10.986 |
| afternoon | afternoon:10 (310) | at_plastic | 22 | 2 | 0.86 | 4.123 | 6.925 |
| afternoon | afternoon:11 (311) | at_plastic | 31 | 2 | 0.87 | 4.077 | 8.660 |
| afternoon | afternoon:13 (313) | at_plastic | 31 | 2 | 0.88 | 4.282 | 8.944 |
| afternoon | afternoon:16 (316) | ap_metal | 13 | 2 | 0.88 | 6.982 | 6.745 |
| morning | morning:7 (107) | at_plastic | 45 | 1 | 0.89 | 6.708 | 9.082 |
| morning | morning:14 (114) | at_plastic | 1 | 1 | 0.89 | 7.483 |  |
| morning | morning:15 (115) | at_plastic | 3 | 1 | 0.90 | 4.873 | 9.846 |
| morning | morning:17 (117) | ap_plastic | 1 | 1 | 0.90 | 8.485 |  |
| morning | morning:19 (119) | at_plastic | 1 | 1 | 0.90 | 8.155 |  |
| morning | morning:20 (120) | at_plastic | 1 | 1 | 0.91 | 6.344 |  |
| morning | morning:23 (123) | at_metal | 1 | 1 | 0.91 | 11.906 |  |
| noon | noon:13 (213) | at_plastic | 41 | 1 | 0.91 | 5.745 | 10.210 |
| afternoon | afternoon:5 (305) | at_plastic | 20 | 1 | 0.92 | 9.708 | 11.247 |
| afternoon | afternoon:15 (315) | at_metal | 32 | 1 | 0.92 | 7.348 | 7.211 |
| afternoon | afternoon:19 (319) | ap_plastic | 1 | 1 | 0.93 | 6.124 |  |
| morning | NO_SITE | - | 23 | 4 | | | |
| noon | NO_SITE | - | 30 | 5 | | | |
| afternoon | NO_SITE | - | 38 | 11 | | | |

Sites with at least one miss: 43 of 66. Sites never missed: 23.

## 4. Distinct physical objects behind each miss cell

| session | class | missed boxes | of which on a site | distinct sites | top site (misses) | top-3 share | boxes without site |
|---|---|---|---|---|---|---|---|
| morning | AP | 21 | 18 | 4 | morning:12 (12) | 0.81 | 3 |
| noon | AP | 77 | 72 | 8 | noon:15 (25) | 0.64 | 5 |
| afternoon | AP | 34 | 27 | 9 | afternoon:14 (6) | 0.47 | 7 |
| all | AP | 132 | 117 | 21 | noon:15 (25) | 0.39 | 15 |
| morning | AT | 106 | 105 | 12 | morning:10 (39) | 0.77 | 1 |
| noon | AT | 5 | 5 | 3 | noon:9 (2) | 1.00 | 0 |
| afternoon | AT | 25 | 21 | 11 | afternoon:12 (3) | 0.36 | 4 |
| all | AT | 136 | 131 | 26 | morning:10 (39) | 0.60 | 5 |

By box class (fine):

| session | box class | missed | distinct sites |
|---|---|---|---|
| morning | ap_metal | 8 | 2 |
| morning | ap_plastic | 13 | 2 |
| morning | at_metal | 52 | 4 |
| morning | at_plastic | 54 | 9 |
| noon | ap_metal | 31 | 3 |
| noon | ap_plastic | 46 | 7 |
| noon | at_metal | 2 | 1 |
| noon | at_plastic | 3 | 2 |
| afternoon | ap_metal | 13 | 3 |
| afternoon | ap_plastic | 21 | 8 |
| afternoon | at_metal | 1 | 1 |
| afternoon | at_plastic | 24 | 11 |
