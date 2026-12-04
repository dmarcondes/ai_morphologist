# Error account vs session layouts: `work/r2/runs/vis2_D/dev.npz`

Threshold: 0.0. Evaluation: work/lib/evalmines.py count(). Layout: work/r2/layout/layouts.pkl (built from the boxes; analysis only). Tolerance for "on a site": 0.5 x frame AT size (layout-predicted).

## 1. Error counts

| | AP missed | AT missed | answers on no box | total |
|---|---|---|---|---|
| morning | 24 | 90 | 38 | 152 |
| noon | 80 | 9 | 14 | 103 |
| afternoon | 34 | 27 | 19 | 80 |
| all | 138 | 126 | 71 | 335 |

## 2. Answers on no box, by layout category

| category | morning | noon | afternoon | all |
|---|---|---|---|---|
| (a) on a site unboxed in this frame, site boxed in >= 5 frames | 9 | 1 | 4 | 14 |
| (a) on a site unboxed in this frame, site boxed in < 5 frames | 10 | 2 | 0 | 12 |
| (a0) near a site that is boxed in this frame (off-box / duplicate) | 0 | 0 | 0 | 0 |
| (b) on no site of the layout | 14 | 10 | 12 | 36 |
| (c) frame not registered | 5 | 1 | 3 | 9 |

In registered frames: 62 answers on no box; 26 of them on a site unboxed in that frame; 26 within 0.5 AT of some site.

### (a) answers on unboxed sites, by site

| site | class | boxed in frames | answers | frames |
|---|---|---|---|---|
| morning:16 (116) | ap_metal | 4 | 8 | f0006 f0021 f0023 f0026 f0032 f0058 f0071 f0072 |
| morning:5 (105) | at_plastic | 44 | 5 | f0043 f0066 f0067 f0068 f0070 |
| morning:18 (118) | ap_metal | 9 | 3 | f0020 f0030 f0057 |
| morning:22 (122) | ap_metal | 3 | 2 | f0072 f0074 |
| noon:20 (220) | ap_metal | 2 | 2 | f0095 f0143 |
| afternoon:20 (320) | ap_metal | 7 | 2 | f0171 f0172 |
| morning:9 (109) | at_plastic | 51 | 1 | f0066 |
| noon:15 (215) | ap_metal | 27 | 1 | f0147 |
| afternoon:5 (305) | at_plastic | 20 | 1 | f0187 |
| afternoon:17 (317) | ap_plastic | 13 | 1 | f0207 |

### (b) answers on no site (listed individually)

| frame | y | x | score | nearest site | dist to nearest site (AT) | frame AT px |
|---|---|---|---|---|---|---|
| f0011 | 63 | 412 | 2.85 | morning:7 | 16.24 | 23.5 |
| f0011 | 509 | 214 | 0.71 | morning:6 | 8.18 | 23.5 |
| f0013 | 8 | 444 | 0.82 | morning:7 | 15.55 | 24.9 |
| f0014 | 406 | 188 | 0.33 | morning:12 | 5.44 | 25.1 |
| f0015 | 314 | 0 | 1.07 | morning:6 | 12.68 | 26.2 |
| f0015 | 424 | 160 | 0.04 | morning:12 | 5.92 | 26.2 |
| f0027 | 469 | 85 | 0.57 | morning:1 | 3.43 | 26.6 |
| f0040 | 0 | 215 | 0.49 | morning:1 | 0.78 | 19.2 |
| f0043 | 30 | 482 | 13.12 | morning:7 | 27.10 | 15.6 |
| f0044 | 145 | 380 | 0.12 | morning:7 | 15.32 | 15.3 |
| f0058 | 262 | 402 | 0.50 | morning:1 | 3.52 | 28.8 |
| f0060 | 90 | 551 | 0.34 | morning:12 | 5.60 | 28.4 |
| f0069 | 71 | 311 | 0.57 | morning:7 | 14.85 | 15.9 |
| f0069 | 387 | 204 | 0.27 | morning:12 | 5.81 | 15.9 |
| f0076 | 219 | 218 | 0.40 | noon:12 | 1.56 | 36.7 |
| f0081 | 275 | 185 | 0.36 | noon:0 | 1.15 | 48.3 |
| f0081 | 511 | 0 | 0.19 | noon:5 | 7.00 | 48.3 |
| f0092 | 0 | 0 | 3.47 | noon:12 | 4.78 | 53.7 |
| f0096 | 244 | 197 | 0.67 | noon:5 | 5.49 | 48.3 |
| f0097 | 117 | 248 | 2.43 | noon:0 | 5.65 | 51.7 |
| f0107 | 325 | 598 | 2.02 | noon:17 | 7.79 | 26.3 |
| f0117 | 208 | 392 | 0.15 | noon:0 | 5.67 | 20.0 |
| f0143 | 302 | 422 | 1.10 | noon:0 | 5.68 | 29.7 |
| f0158 | 407 | 151 | 1.08 | noon:0 | 5.34 | 48.8 |
| f0160 | 231 | 552 | 3.75 | afternoon:17 | 4.00 | 50.0 |
| f0161 | 208 | 525 | 4.66 | afternoon:17 | 4.07 | 48.9 |
| f0161 | 330 | 215 | 1.09 | afternoon:16 | 2.38 | 48.9 |
| f0162 | 206 | 509 | 5.48 | afternoon:17 | 4.03 | 47.5 |
| f0162 | 324 | 211 | 0.82 | afternoon:16 | 2.36 | 47.5 |
| f0163 | 119 | 484 | 1.24 | afternoon:17 | 4.03 | 45.1 |
| f0176 | 501 | 447 | 0.15 | afternoon:3 | 15.78 | 26.5 |
| f0196 | 354 | 501 | 0.75 | afternoon:17 | 57.83 | 5.9 |
| f0196 | 298 | 620 | 0.17 | afternoon:17 | 63.85 | 5.9 |
| f0197 | 122 | 571 | 5.42 | afternoon:17 | 53.20 | 5.8 |
| f0197 | 48 | 547 | 2.13 | afternoon:11 | 47.78 | 5.8 |
| f0213 | 327 | 367 | 0.88 | afternoon:10 | 2.78 | 48.4 |

### (a0) and (c) answers

| frame | category | y | x | score | nearest site | dist (AT) |
|---|---|---|---|---|---|---|
| f0009 | c_unregistered | 94 | 5 | 4.10 |  |  |
| f0009 | c_unregistered | 148 | 15 | 1.67 |  |  |
| f0012 | c_unregistered | 103 | 415 | 3.61 |  |  |
| f0012 | c_unregistered | 509 | 142 | 0.44 |  |  |
| f0075 | c_unregistered | 102 | 317 | 0.90 |  |  |
| f0098 | c_unregistered | 511 | 437 | 0.72 |  |  |
| f0216 | c_unregistered | 280 | 425 | 4.43 |  |  |
| f0217 | c_unregistered | 511 | 285 | 7.49 |  |  |
| f0217 | c_unregistered | 400 | 565 | 3.73 |  |  |

## 3. Misses per physical object

264 missed boxes in total; 244 on a layout site, 20 on boxes without a site (unregistered frame or unmatched box). Cumulative share is of all missed boxes. Full table: `account_vis2_D_objects.tsv`.

| session | site | class | boxes | missed | cum. share | med half-size missed px | med half-size found px |
|---|---|---|---|---|---|---|---|
| morning | morning:10 (110) | at_metal | 50 | 35 | 0.13 | 8.246 | 12.000 |
| noon | noon:15 (215) | ap_metal | 27 | 26 | 0.23 | 5.244 | 7.000 |
| morning | morning:6 (106) | at_plastic | 45 | 23 | 0.32 | 8.485 | 13.000 |
| noon | noon:1 (201) | ap_plastic | 39 | 15 | 0.38 | 2.739 | 6.084 |
| morning | morning:12 (112) | ap_plastic | 15 | 13 | 0.42 | 6.837 | 7.848 |
| morning | morning:9 (109) | at_plastic | 51 | 11 | 0.47 | 8.246 | 12.869 |
| morning | morning:11 (111) | at_metal | 48 | 11 | 0.51 | 6.982 | 10.954 |
| noon | noon:4 (204) | ap_plastic | 39 | 11 | 0.55 | 4.899 | 7.681 |
| noon | noon:3 (203) | ap_plastic | 39 | 9 | 0.58 | 3.742 | 6.122 |
| afternoon | afternoon:14 (314) | ap_plastic | 29 | 8 | 0.61 | 5.872 | 12.757 |
| noon | noon:2 (202) | ap_plastic | 30 | 6 | 0.64 | 3.121 | 5.589 |
| afternoon | afternoon:2 (302) | ap_plastic | 20 | 6 | 0.66 | 2.500 | 5.372 |
| morning | morning:18 (118) | ap_metal | 9 | 5 | 0.68 | 6.745 | 10.723 |
| afternoon | afternoon:0 (300) | ap_plastic | 13 | 5 | 0.70 | 5.000 | 4.739 |
| noon | noon:0 (200) | ap_metal | 27 | 4 | 0.71 | 2.475 | 5.500 |
| noon | noon:17 (217) | at_metal | 30 | 4 | 0.73 | 6.334 | 8.983 |
| afternoon | afternoon:8 (308) | ap_metal | 14 | 4 | 0.74 | 4.622 | 5.098 |
| afternoon | afternoon:9 (309) | at_plastic | 28 | 4 | 0.76 | 3.921 | 7.623 |
| noon | noon:9 (209) | at_plastic | 42 | 3 | 0.77 | 7.937 | 9.487 |
| afternoon | afternoon:12 (312) | at_plastic | 30 | 3 | 0.78 | 5.745 | 8.660 |
| afternoon | afternoon:15 (315) | at_metal | 32 | 3 | 0.79 | 3.000 | 7.246 |
| afternoon | afternoon:20 (320) | ap_metal | 7 | 3 | 0.80 | 3.464 | 5.555 |
| morning | morning:7 (107) | at_plastic | 45 | 2 | 0.81 | 6.960 | 9.220 |
| morning | morning:8 (108) | at_plastic | 51 | 2 | 0.82 | 8.580 | 10.223 |
| noon | noon:18 (218) | ap_plastic | 2 | 2 | 0.83 | 3.514 |  |
| noon | noon:20 (220) | ap_metal | 2 | 2 | 0.83 | 1.984 |  |
| afternoon | afternoon:1 (301) | ap_plastic | 11 | 2 | 0.84 | 4.106 | 5.000 |
| afternoon | afternoon:4 (304) | at_plastic | 21 | 2 | 0.85 | 6.978 | 15.232 |
| afternoon | afternoon:10 (310) | at_plastic | 22 | 2 | 0.86 | 4.123 | 6.925 |
| afternoon | afternoon:11 (311) | at_plastic | 31 | 2 | 0.86 | 4.077 | 8.660 |
| afternoon | afternoon:13 (313) | at_plastic | 31 | 2 | 0.87 | 4.282 | 8.944 |
| morning | morning:5 (105) | at_plastic | 44 | 1 | 0.88 | 6.245 | 10.247 |
| morning | morning:14 (114) | at_plastic | 1 | 1 | 0.88 | 7.483 |  |
| morning | morning:15 (115) | at_plastic | 3 | 1 | 0.88 | 4.873 | 9.846 |
| morning | morning:16 (116) | ap_metal | 4 | 1 | 0.89 | 5.500 | 8.646 |
| morning | morning:17 (117) | ap_plastic | 1 | 1 | 0.89 | 8.485 |  |
| morning | morning:19 (119) | at_plastic | 1 | 1 | 0.89 | 8.155 |  |
| morning | morning:20 (120) | at_plastic | 1 | 1 | 0.90 | 6.344 |  |
| morning | morning:23 (123) | at_metal | 1 | 1 | 0.90 | 11.906 |  |
| noon | noon:7 (207) | at_metal | 50 | 1 | 0.91 | 14.832 | 12.460 |
| noon | noon:13 (213) | at_plastic | 41 | 1 | 0.91 | 5.745 | 10.210 |
| afternoon | afternoon:3 (303) | at_plastic | 14 | 1 | 0.91 | 8.216 | 10.724 |
| afternoon | afternoon:5 (305) | at_plastic | 20 | 1 | 0.92 | 9.708 | 11.247 |
| afternoon | afternoon:16 (316) | ap_metal | 13 | 1 | 0.92 | 6.481 | 7.114 |
| afternoon | afternoon:19 (319) | ap_plastic | 1 | 1 | 0.92 | 6.124 |  |
| morning | NO_SITE | - | 23 | 4 | | | |
| noon | NO_SITE | - | 30 | 5 | | | |
| afternoon | NO_SITE | - | 38 | 11 | | | |

Sites with at least one miss: 45 of 66. Sites never missed: 21.

## 4. Distinct physical objects behind each miss cell

| session | class | missed boxes | of which on a site | distinct sites | top site (misses) | top-3 share | boxes without site |
|---|---|---|---|---|---|---|---|
| morning | AP | 24 | 21 | 5 | morning:12 (13) | 0.79 | 3 |
| noon | AP | 80 | 75 | 8 | noon:15 (26) | 0.65 | 5 |
| afternoon | AP | 34 | 27 | 8 | afternoon:14 (6) | 0.50 | 7 |
| all | AP | 138 | 123 | 21 | noon:15 (26) | 0.39 | 15 |
| morning | AT | 90 | 89 | 12 | morning:10 (35) | 0.77 | 1 |
| noon | AT | 9 | 9 | 4 | noon:17 (4) | 0.89 | 0 |
| afternoon | AT | 27 | 23 | 11 | afternoon:9 (4) | 0.37 | 4 |
| all | AT | 126 | 121 | 27 | morning:10 (35) | 0.55 | 5 |

By box class (fine):

| session | box class | missed | distinct sites |
|---|---|---|---|
| morning | ap_metal | 10 | 3 |
| morning | ap_plastic | 14 | 2 |
| morning | at_metal | 47 | 4 |
| morning | at_plastic | 43 | 9 |
| noon | ap_metal | 32 | 3 |
| noon | ap_plastic | 48 | 7 |
| noon | at_metal | 4 | 1 |
| noon | at_plastic | 5 | 3 |
| afternoon | ap_metal | 12 | 2 |
| afternoon | ap_plastic | 22 | 7 |
| afternoon | at_metal | 1 | 1 |
| afternoon | at_plastic | 26 | 11 |
