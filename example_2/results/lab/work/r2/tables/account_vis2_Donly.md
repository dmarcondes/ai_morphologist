# Error account vs session layouts: `work/r2/runs/vis2_Donly/dev.npz`

Threshold: 0.0. Evaluation: work/lib/evalmines.py count(). Layout: work/r2/layout/layouts.pkl (built from the boxes; analysis only). Tolerance for "on a site": 0.5 x frame AT size (layout-predicted).

## 1. Error counts

| | AP missed | AT missed | answers on no box | total |
|---|---|---|---|---|
| morning | 38 | 211 | 31 | 280 |
| noon | 203 | 192 | 11 | 406 |
| afternoon | 102 | 143 | 17 | 262 |
| all | 343 | 546 | 59 | 948 |

## 2. Answers on no box, by layout category

| category | morning | noon | afternoon | all |
|---|---|---|---|---|
| (a) on a site unboxed in this frame, site boxed in >= 5 frames | 5 | 0 | 0 | 5 |
| (a) on a site unboxed in this frame, site boxed in < 5 frames | 7 | 0 | 0 | 7 |
| (a0) near a site that is boxed in this frame (off-box / duplicate) | 0 | 0 | 0 | 0 |
| (b) on no site of the layout | 16 | 8 | 13 | 37 |
| (c) frame not registered | 3 | 3 | 4 | 10 |

In registered frames: 49 answers on no box; 12 of them on a site unboxed in that frame; 12 within 0.5 AT of some site.

### (a) answers on unboxed sites, by site

| site | class | boxed in frames | answers | frames |
|---|---|---|---|---|
| morning:16 (116) | ap_metal | 4 | 6 | f0006 f0021 f0057 f0058 f0071 f0072 |
| morning:5 (105) | at_plastic | 44 | 4 | f0066 f0067 f0068 f0070 |
| morning:9 (109) | at_plastic | 51 | 1 | f0066 |
| morning:22 (122) | ap_metal | 3 | 1 | f0072 |

### (b) answers on no site (listed individually)

| frame | y | x | score | nearest site | dist to nearest site (AT) | frame AT px |
|---|---|---|---|---|---|---|
| f0011 | 63 | 412 | 3.24 | morning:7 | 16.24 | 23.5 |
| f0011 | 511 | 211 | 1.08 | morning:6 | 8.31 | 23.5 |
| f0011 | 476 | 172 | 0.59 | morning:6 | 10.08 | 23.5 |
| f0013 | 0 | 444 | 1.43 | morning:7 | 15.87 | 24.9 |
| f0013 | 478 | 177 | 0.27 | morning:12 | 6.05 | 24.9 |
| f0014 | 399 | 181 | 0.62 | morning:12 | 5.84 | 25.1 |
| f0015 | 322 | 0 | 0.82 | morning:6 | 12.61 | 26.2 |
| f0015 | 268 | 452 | 0.45 | morning:11 | 3.37 | 26.2 |
| f0015 | 421 | 162 | 0.22 | morning:12 | 5.96 | 26.2 |
| f0032 | 120 | 557 | 0.05 | morning:12 | 5.79 | 27.2 |
| f0043 | 22 | 477 | 2.56 | morning:7 | 27.44 | 15.6 |
| f0043 | 500 | 264 | 0.85 | morning:5 | 0.69 | 15.6 |
| f0043 | 193 | 394 | 0.08 | morning:7 | 15.30 | 15.6 |
| f0044 | 147 | 382 | 0.23 | morning:7 | 15.24 | 15.3 |
| f0060 | 94 | 553 | 0.06 | morning:6 | 5.72 | 28.4 |
| f0068 | 284 | 148 | 1.00 | morning:4 | 0.63 | 15.5 |
| f0076 | 219 | 218 | 0.85 | noon:12 | 1.56 | 36.7 |
| f0077 | 42 | 0 | 0.06 | noon:17 | 5.47 | 42.0 |
| f0081 | 511 | 0 | 0.07 | noon:5 | 7.00 | 48.3 |
| f0092 | 0 | 0 | 3.79 | noon:12 | 4.78 | 53.7 |
| f0095 | 508 | 410 | 0.01 | noon:5 | 2.52 | 47.4 |
| f0097 | 119 | 248 | 0.81 | noon:5 | 5.64 | 51.7 |
| f0103 | 119 | 349 | 0.20 | noon:5 | 6.58 | 24.6 |
| f0158 | 405 | 154 | 1.00 | noon:0 | 5.27 | 48.8 |
| f0160 | 236 | 554 | 2.73 | afternoon:17 | 3.98 | 50.0 |
| f0161 | 208 | 525 | 4.82 | afternoon:17 | 4.07 | 48.9 |
| f0161 | 330 | 215 | 1.01 | afternoon:16 | 2.38 | 48.9 |
| f0162 | 208 | 512 | 5.85 | afternoon:17 | 4.06 | 47.5 |
| f0162 | 324 | 211 | 0.90 | afternoon:16 | 2.36 | 47.5 |
| f0163 | 122 | 486 | 1.31 | afternoon:17 | 4.01 | 45.1 |
| f0193 | 48 | 638 | 1.13 | afternoon:11 | 45.89 | 6.7 |
| f0194 | 69 | 635 | 0.25 | afternoon:11 | 44.77 | 6.5 |
| f0196 | 346 | 362 | 0.03 | afternoon:13 | 48.07 | 5.9 |
| f0197 | 122 | 571 | 5.62 | afternoon:17 | 53.20 | 5.8 |
| f0197 | 48 | 547 | 2.27 | afternoon:11 | 47.78 | 5.8 |
| f0213 | 15 | 585 | 0.64 | afternoon:1 | 2.59 | 48.4 |
| f0213 | 327 | 367 | 0.23 | afternoon:10 | 2.78 | 48.4 |

### (a0) and (c) answers

| frame | category | y | x | score | nearest site | dist (AT) |
|---|---|---|---|---|---|---|
| f0009 | c_unregistered | 148 | 15 | 1.77 |  |  |
| f0012 | c_unregistered | 98 | 413 | 4.05 |  |  |
| f0012 | c_unregistered | 509 | 142 | 0.85 |  |  |
| f0090 | c_unregistered | 493 | 43 | 0.34 |  |  |
| f0098 | c_unregistered | 511 | 437 | 1.33 |  |  |
| f0127 | c_unregistered | 355 | 401 | 0.31 |  |  |
| f0195 | c_unregistered | 67 | 392 | 0.85 |  |  |
| f0216 | c_unregistered | 284 | 430 | 1.32 |  |  |
| f0217 | c_unregistered | 511 | 285 | 6.89 |  |  |
| f0217 | c_unregistered | 400 | 565 | 4.04 |  |  |

## 3. Misses per physical object

889 missed boxes in total; 847 on a layout site, 42 on boxes without a site (unregistered frame or unmatched box). Cumulative share is of all missed boxes. Full table: `account_vis2_Donly_objects.tsv`.

| session | site | class | boxes | missed | cum. share | med half-size missed px | med half-size found px |
|---|---|---|---|---|---|---|---|
| morning | morning:10 (110) | at_metal | 50 | 42 | 0.05 | 8.500 | 14.988 |
| noon | noon:4 (204) | ap_plastic | 39 | 39 | 0.09 | 6.928 |  |
| noon | noon:1 (201) | ap_plastic | 39 | 38 | 0.13 | 4.315 | 8.216 |
| morning | morning:7 (107) | at_plastic | 45 | 36 | 0.17 | 8.485 | 10.989 |
| morning | morning:4 (104) | at_plastic | 46 | 35 | 0.21 | 8.246 | 8.986 |
| noon | noon:3 (203) | ap_plastic | 39 | 33 | 0.25 | 4.899 | 10.624 |
| noon | noon:7 (207) | at_metal | 50 | 33 | 0.29 | 10.247 | 21.506 |
| noon | noon:9 (209) | at_plastic | 42 | 33 | 0.33 | 8.246 | 20.500 |
| noon | noon:2 (202) | ap_plastic | 30 | 28 | 0.36 | 4.690 | 7.857 |
| morning | morning:6 (106) | at_plastic | 45 | 25 | 0.38 | 8.485 | 12.497 |
| noon | noon:0 (200) | ap_metal | 27 | 25 | 0.41 | 4.743 | 8.000 |
| noon | noon:15 (215) | ap_metal | 27 | 25 | 0.44 | 5.244 | 8.658 |
| morning | morning:11 (111) | at_metal | 48 | 23 | 0.47 | 8.485 | 12.990 |
| afternoon | afternoon:15 (315) | at_metal | 32 | 23 | 0.49 | 6.500 | 11.247 |
| noon | noon:8 (208) | at_plastic | 47 | 22 | 0.52 | 9.500 | 15.248 |
| noon | noon:11 (211) | at_plastic | 39 | 21 | 0.54 | 6.982 | 13.440 |
| noon | noon:17 (217) | at_metal | 30 | 20 | 0.56 | 7.742 | 11.987 |
| afternoon | afternoon:11 (311) | at_plastic | 31 | 20 | 0.59 | 6.745 | 13.000 |
| afternoon | afternoon:2 (302) | ap_plastic | 20 | 18 | 0.61 | 4.493 | 11.614 |
| afternoon | afternoon:12 (312) | at_plastic | 30 | 16 | 0.62 | 7.114 | 14.339 |
| afternoon | afternoon:14 (314) | ap_plastic | 29 | 16 | 0.64 | 7.492 | 13.991 |
| morning | morning:12 (112) | ap_plastic | 15 | 15 | 0.66 | 7.211 |  |
| noon | noon:16 (216) | at_plastic | 30 | 15 | 0.68 | 8.986 | 13.491 |
| morning | morning:8 (108) | at_plastic | 51 | 14 | 0.69 | 8.373 | 11.958 |
| afternoon | afternoon:4 (304) | at_plastic | 21 | 14 | 0.71 | 10.560 | 24.739 |
| afternoon | afternoon:17 (317) | ap_plastic | 13 | 13 | 0.72 | 6.423 |  |
| morning | morning:9 (109) | at_plastic | 51 | 12 | 0.74 | 8.366 | 12.990 |
| noon | noon:10 (210) | at_plastic | 41 | 12 | 0.75 | 7.114 | 10.724 |
| afternoon | afternoon:0 (300) | ap_plastic | 13 | 12 | 0.76 | 4.987 | 7.500 |
| afternoon | afternoon:6 (306) | at_plastic | 20 | 12 | 0.78 | 5.862 | 10.612 |
| afternoon | afternoon:8 (308) | ap_metal | 14 | 12 | 0.79 | 4.743 | 7.996 |
| afternoon | afternoon:1 (301) | ap_plastic | 11 | 10 | 0.80 | 4.565 | 8.246 |
| afternoon | afternoon:3 (303) | at_plastic | 14 | 10 | 0.81 | 8.866 | 14.454 |
| afternoon | afternoon:10 (310) | at_plastic | 22 | 10 | 0.82 | 4.994 | 8.243 |
| morning | morning:3 (103) | at_plastic | 51 | 9 | 0.83 | 7.984 | 8.983 |
| morning | morning:18 (118) | ap_metal | 9 | 9 | 0.84 | 8.646 |  |
| afternoon | afternoon:5 (305) | at_plastic | 20 | 9 | 0.85 | 8.000 | 14.000 |
| afternoon | afternoon:9 (309) | at_plastic | 28 | 8 | 0.86 | 4.356 | 8.250 |
| morning | morning:2 (102) | at_plastic | 44 | 7 | 0.87 | 6.982 | 13.248 |
| noon | noon:5 (205) | at_plastic | 36 | 7 | 0.88 | 8.000 | 14.248 |
| noon | noon:14 (214) | at_plastic | 36 | 7 | 0.89 | 12.247 | 11.990 |
| afternoon | afternoon:16 (316) | ap_metal | 13 | 7 | 0.89 | 5.979 | 9.484 |
| morning | morning:21 (121) | ap_metal | 6 | 6 | 0.90 | 8.291 |  |
| noon | noon:12 (212) | at_plastic | 37 | 6 | 0.91 | 9.611 | 12.728 |
| noon | noon:13 (213) | at_plastic | 41 | 6 | 0.91 | 9.829 | 10.488 |
| afternoon | afternoon:20 (320) | ap_metal | 7 | 6 | 0.92 | 5.302 | 6.245 |
| afternoon | afternoon:7 (307) | at_plastic | 22 | 5 | 0.93 | 4.472 | 9.447 |
| afternoon | afternoon:13 (313) | at_plastic | 31 | 5 | 0.93 | 4.243 | 10.250 |
| morning | morning:5 (105) | at_plastic | 44 | 3 | 0.94 | 6.245 | 10.247 |
| morning | morning:15 (115) | at_plastic | 3 | 2 | 0.94 | 6.909 | 10.747 |
| noon | noon:18 (218) | ap_plastic | 2 | 2 | 0.94 | 3.514 |  |
| noon | noon:20 (220) | ap_metal | 2 | 2 | 0.94 | 1.984 |  |
| morning | morning:14 (114) | at_plastic | 1 | 1 | 0.94 | 7.483 |  |
| morning | morning:16 (116) | ap_metal | 4 | 1 | 0.94 | 5.500 | 8.646 |
| morning | morning:17 (117) | ap_plastic | 1 | 1 | 0.95 | 8.485 |  |
| morning | morning:19 (119) | at_plastic | 1 | 1 | 0.95 | 8.155 |  |
| morning | morning:20 (120) | at_plastic | 1 | 1 | 0.95 | 6.344 |  |
| morning | morning:23 (123) | at_metal | 1 | 1 | 0.95 | 11.906 |  |
| noon | noon:19 (219) | at_plastic | 1 | 1 | 0.95 | 8.155 |  |
| afternoon | afternoon:18 (318) | ap_plastic | 1 | 1 | 0.95 | 4.743 |  |
| afternoon | afternoon:19 (319) | ap_plastic | 1 | 1 | 0.95 | 6.124 |  |
| morning | NO_SITE | - | 23 | 5 | | | |
| noon | NO_SITE | - | 30 | 20 | | | |
| afternoon | NO_SITE | - | 38 | 17 | | | |

Sites with at least one miss: 61 of 66. Sites never missed: 5.

## 4. Distinct physical objects behind each miss cell

| session | class | missed boxes | of which on a site | distinct sites | top site (misses) | top-3 share | boxes without site |
|---|---|---|---|---|---|---|---|
| morning | AP | 38 | 35 | 7 | morning:12 (15) | 0.79 | 3 |
| noon | AP | 203 | 192 | 9 | noon:4 (39) | 0.54 | 11 |
| afternoon | AP | 102 | 92 | 13 | afternoon:2 (18) | 0.42 | 10 |
| all | AP | 343 | 319 | 29 | noon:4 (39) | 0.32 | 24 |
| morning | AT | 211 | 209 | 15 | morning:10 (42) | 0.54 | 2 |
| noon | AT | 192 | 183 | 13 | noon:9 (33) | 0.45 | 9 |
| afternoon | AT | 143 | 136 | 13 | afternoon:15 (22) | 0.41 | 7 |
| all | AT | 546 | 528 | 41 | morning:10 (42) | 0.21 | 18 |

By box class (fine):

| session | box class | missed | distinct sites |
|---|---|---|---|
| morning | ap_metal | 16 | 4 |
| morning | ap_plastic | 22 | 4 |
| morning | at_metal | 66 | 4 |
| morning | at_plastic | 145 | 13 |
| noon | ap_metal | 51 | 3 |
| noon | ap_plastic | 152 | 8 |
| noon | at_metal | 36 | 3 |
| noon | at_plastic | 156 | 12 |
| afternoon | ap_metal | 34 | 8 |
| afternoon | ap_plastic | 68 | 11 |
| afternoon | at_metal | 16 | 3 |
| afternoon | at_plastic | 127 | 13 |
