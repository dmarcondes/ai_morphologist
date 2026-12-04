# Error account vs session layouts: `work/r2/runs/vis2_L3L1/dev.npz`

Threshold: 0.0. Evaluation: work/lib/evalmines.py count(). Layout: work/r2/layout/layouts.pkl (built from the boxes; analysis only). Tolerance for "on a site": 0.5 x frame AT size (layout-predicted).

## 1. Error counts

| | AP missed | AT missed | answers on no box | total |
|---|---|---|---|---|
| morning | 28 | 106 | 18 | 152 |
| noon | 92 | 46 | 11 | 149 |
| afternoon | 70 | 64 | 14 | 148 |
| all | 190 | 216 | 43 | 449 |

## 2. Answers on no box, by layout category

| category | morning | noon | afternoon | all |
|---|---|---|---|---|
| (a) on a site unboxed in this frame, site boxed in >= 5 frames | 5 | 1 | 1 | 7 |
| (a) on a site unboxed in this frame, site boxed in < 5 frames | 7 | 2 | 0 | 9 |
| (a0) near a site that is boxed in this frame (off-box / duplicate) | 0 | 0 | 0 | 0 |
| (b) on no site of the layout | 6 | 7 | 10 | 23 |
| (c) frame not registered | 0 | 1 | 3 | 4 |

In registered frames: 39 answers on no box; 16 of them on a site unboxed in that frame; 16 within 0.5 AT of some site.

### (a) answers on unboxed sites, by site

| site | class | boxed in frames | answers | frames |
|---|---|---|---|---|
| morning:16 (116) | ap_metal | 4 | 5 | f0006 f0026 f0032 f0071 f0072 |
| morning:5 (105) | at_plastic | 44 | 4 | f0066 f0067 f0068 f0070 |
| morning:22 (122) | ap_metal | 3 | 2 | f0072 f0074 |
| noon:20 (220) | ap_metal | 2 | 2 | f0142 f0143 |
| morning:9 (109) | at_plastic | 51 | 1 | f0066 |
| noon:15 (215) | ap_metal | 27 | 1 | f0076 |
| afternoon:20 (320) | ap_metal | 7 | 1 | f0171 |

### (b) answers on no site (listed individually)

| frame | y | x | score | nearest site | dist to nearest site (AT) | frame AT px |
|---|---|---|---|---|---|---|
| f0014 | 398 | 183 | 0.15 | morning:12 | 5.82 | 25.1 |
| f0043 | 25 | 478 | 4.03 | morning:7 | 27.29 | 15.6 |
| f0043 | 4 | 435 | 0.73 | morning:7 | 27.58 | 15.6 |
| f0058 | 3 | 570 | 0.28 | morning:1 | 12.83 | 28.8 |
| f0069 | 389 | 207 | 0.79 | morning:12 | 5.58 | 15.9 |
| f0071 | 258 | 559 | 1.33 | morning:18 | 4.51 | 54.1 |
| f0076 | 450 | 578 | 0.33 | noon:10 | 3.24 | 36.7 |
| f0077 | 369 | 37 | 0.71 | noon:9 | 4.50 | 42.0 |
| f0081 | 275 | 185 | 0.84 | noon:0 | 1.15 | 48.3 |
| f0097 | 118 | 248 | 2.63 | noon:5 | 5.65 | 51.7 |
| f0105 | 175 | 105 | 0.31 | noon:6 | 6.56 | 27.1 |
| f0132 | 366 | 12 | 0.72 | noon:4 | 21.40 | 13.8 |
| f0142 | 42 | 571 | 0.58 | noon:14 | 6.07 | 28.9 |
| f0161 | 208 | 525 | 0.93 | afternoon:17 | 4.07 | 48.9 |
| f0162 | 208 | 512 | 2.86 | afternoon:17 | 4.06 | 47.5 |
| f0173 | 216 | 600 | 0.63 | afternoon:13 | 13.65 | 26.4 |
| f0173 | 177 | 547 | 0.20 | afternoon:17 | 11.60 | 26.4 |
| f0184 | 254 | 222 | 0.23 | afternoon:13 | 9.91 | 11.1 |
| f0197 | 122 | 571 | 4.53 | afternoon:17 | 53.20 | 5.8 |
| f0197 | 46 | 545 | 1.32 | afternoon:11 | 47.42 | 5.8 |
| f0201 | 334 | 360 | 0.29 | afternoon:18 | 1.19 | 25.5 |
| f0213 | 324 | 372 | 1.42 | afternoon:10 | 2.67 | 48.4 |
| f0213 | 15 | 585 | 0.31 | afternoon:1 | 2.59 | 48.4 |

### (a0) and (c) answers

| frame | category | y | x | score | nearest site | dist (AT) |
|---|---|---|---|---|---|---|
| f0131 | c_unregistered | 281 | 542 | 0.06 |  |  |
| f0192 | c_unregistered | 444 | 207 | 0.83 |  |  |
| f0216 | c_unregistered | 280 | 426 | 1.71 |  |  |
| f0217 | c_unregistered | 510 | 283 | 0.51 |  |  |

## 3. Misses per physical object

406 missed boxes in total; 377 on a layout site, 29 on boxes without a site (unregistered frame or unmatched box). Cumulative share is of all missed boxes. Full table: `account_vis2_L3L1_objects.tsv`.

| session | site | class | boxes | missed | cum. share | med half-size missed px | med half-size found px |
|---|---|---|---|---|---|---|---|
| morning | morning:10 (110) | at_metal | 50 | 30 | 0.07 | 7.746 | 12.000 |
| noon | noon:9 (209) | at_plastic | 42 | 21 | 0.13 | 7.984 | 15.700 |
| morning | morning:6 (106) | at_plastic | 45 | 20 | 0.17 | 7.865 | 12.990 |
| noon | noon:4 (204) | ap_plastic | 39 | 19 | 0.22 | 4.975 | 7.681 |
| morning | morning:11 (111) | at_metal | 48 | 18 | 0.27 | 7.865 | 12.308 |
| noon | noon:15 (215) | ap_metal | 27 | 18 | 0.31 | 4.717 | 7.000 |
| noon | noon:1 (201) | ap_plastic | 39 | 17 | 0.35 | 2.739 | 6.084 |
| morning | morning:7 (107) | at_plastic | 45 | 16 | 0.39 | 7.479 | 10.247 |
| morning | morning:12 (112) | ap_plastic | 15 | 15 | 0.43 | 7.211 |  |
| noon | noon:3 (203) | ap_plastic | 39 | 14 | 0.46 | 3.871 | 7.000 |
| afternoon | afternoon:13 (313) | at_plastic | 31 | 12 | 0.49 | 5.953 | 13.491 |
| afternoon | afternoon:4 (304) | at_plastic | 21 | 10 | 0.52 | 9.103 | 16.500 |
| afternoon | afternoon:8 (308) | ap_metal | 14 | 10 | 0.54 | 4.743 | 6.123 |
| afternoon | afternoon:17 (317) | ap_plastic | 13 | 10 | 0.57 | 6.224 | 8.832 |
| noon | noon:14 (214) | at_plastic | 36 | 9 | 0.59 | 9.987 | 14.491 |
| afternoon | afternoon:3 (303) | at_plastic | 14 | 9 | 0.61 | 8.746 | 12.227 |
| afternoon | afternoon:15 (315) | at_metal | 32 | 9 | 0.63 | 4.743 | 9.000 |
| noon | noon:2 (202) | ap_plastic | 30 | 8 | 0.65 | 3.604 | 5.589 |
| noon | noon:16 (216) | at_plastic | 30 | 8 | 0.67 | 8.246 | 12.237 |
| afternoon | afternoon:1 (301) | ap_plastic | 11 | 8 | 0.69 | 4.565 | 5.000 |
| morning | morning:9 (109) | at_plastic | 51 | 7 | 0.71 | 7.000 | 12.718 |
| afternoon | afternoon:2 (302) | ap_plastic | 20 | 7 | 0.73 | 2.500 | 5.500 |
| afternoon | afternoon:9 (309) | at_plastic | 28 | 7 | 0.74 | 3.969 | 8.000 |
| afternoon | afternoon:16 (316) | ap_metal | 13 | 7 | 0.76 | 5.745 | 9.484 |
| afternoon | afternoon:20 (320) | ap_metal | 7 | 7 | 0.78 | 5.408 |  |
| afternoon | afternoon:0 (300) | ap_plastic | 13 | 6 | 0.79 | 4.937 | 5.745 |
| morning | morning:18 (118) | ap_metal | 9 | 5 | 0.81 | 6.745 | 10.723 |
| morning | morning:5 (105) | at_plastic | 44 | 4 | 0.82 | 6.995 | 10.972 |
| noon | noon:0 (200) | ap_metal | 27 | 4 | 0.83 | 2.475 | 5.500 |
| afternoon | afternoon:11 (311) | at_plastic | 31 | 4 | 0.83 | 4.345 | 9.747 |
| afternoon | afternoon:14 (314) | ap_plastic | 29 | 4 | 0.84 | 5.861 | 12.550 |
| noon | noon:17 (217) | at_metal | 30 | 3 | 0.85 | 6.708 | 8.746 |
| afternoon | afternoon:10 (310) | at_plastic | 22 | 3 | 0.86 | 4.183 | 7.141 |
| morning | morning:4 (104) | at_plastic | 46 | 2 | 0.86 | 6.306 | 8.433 |
| morning | morning:8 (108) | at_plastic | 51 | 2 | 0.87 | 8.580 | 10.223 |
| morning | morning:15 (115) | at_plastic | 3 | 2 | 0.87 | 6.909 | 10.747 |
| noon | noon:18 (218) | ap_plastic | 2 | 2 | 0.88 | 3.514 |  |
| noon | noon:20 (220) | ap_metal | 2 | 2 | 0.88 | 1.984 |  |
| afternoon | afternoon:12 (312) | at_plastic | 30 | 2 | 0.89 | 5.372 | 8.573 |
| morning | morning:14 (114) | at_plastic | 1 | 1 | 0.89 | 7.483 |  |
| morning | morning:16 (116) | ap_metal | 4 | 1 | 0.89 | 5.500 | 8.646 |
| morning | morning:17 (117) | ap_plastic | 1 | 1 | 0.90 | 8.485 |  |
| morning | morning:19 (119) | at_plastic | 1 | 1 | 0.90 | 8.155 |  |
| morning | morning:20 (120) | at_plastic | 1 | 1 | 0.90 | 6.344 |  |
| morning | morning:21 (121) | ap_metal | 6 | 1 | 0.90 | 8.216 | 8.367 |
| morning | morning:22 (122) | ap_metal | 3 | 1 | 0.91 | 8.485 | 9.169 |
| morning | morning:23 (123) | at_metal | 1 | 1 | 0.91 | 11.906 |  |
| noon | noon:7 (207) | at_metal | 50 | 1 | 0.91 | 14.832 | 12.460 |
| noon | noon:8 (208) | at_plastic | 47 | 1 | 0.91 | 13.200 | 12.476 |
| noon | noon:10 (210) | at_plastic | 41 | 1 | 0.92 | 5.050 | 8.941 |
| noon | noon:13 (213) | at_plastic | 41 | 1 | 0.92 | 5.745 | 10.210 |
| afternoon | afternoon:5 (305) | at_plastic | 20 | 1 | 0.92 | 5.745 | 11.247 |
| afternoon | afternoon:6 (306) | at_plastic | 20 | 1 | 0.92 | 4.243 | 8.000 |
| afternoon | afternoon:7 (307) | at_plastic | 22 | 1 | 0.93 | 4.472 | 7.483 |
| afternoon | afternoon:19 (319) | ap_plastic | 1 | 1 | 0.93 | 6.124 |  |
| morning | NO_SITE | - | 23 | 5 | | | |
| noon | NO_SITE | - | 30 | 9 | | | |
| afternoon | NO_SITE | - | 38 | 15 | | | |

Sites with at least one miss: 55 of 66. Sites never missed: 11.

## 4. Distinct physical objects behind each miss cell

| session | class | missed boxes | of which on a site | distinct sites | top site (misses) | top-3 share | boxes without site |
|---|---|---|---|---|---|---|---|
| morning | AP | 28 | 25 | 7 | morning:12 (15) | 0.75 | 3 |
| noon | AP | 92 | 84 | 8 | noon:4 (19) | 0.59 | 8 |
| afternoon | AP | 70 | 62 | 11 | afternoon:17 (10) | 0.37 | 8 |
| all | AP | 190 | 171 | 26 | noon:4 (19) | 0.28 | 19 |
| morning | AT | 106 | 104 | 13 | morning:10 (30) | 0.64 | 2 |
| noon | AT | 46 | 45 | 8 | noon:9 (21) | 0.83 | 1 |
| afternoon | AT | 64 | 57 | 11 | afternoon:13 (12) | 0.48 | 7 |
| all | AT | 216 | 206 | 32 | morning:10 (30) | 0.33 | 10 |

By box class (fine):

| session | box class | missed | distinct sites |
|---|---|---|---|
| morning | ap_metal | 11 | 4 |
| morning | ap_plastic | 17 | 3 |
| morning | at_metal | 49 | 4 |
| morning | at_plastic | 57 | 11 |
| noon | ap_metal | 24 | 3 |
| noon | ap_plastic | 68 | 7 |
| noon | at_metal | 3 | 1 |
| noon | at_plastic | 43 | 7 |
| afternoon | ap_metal | 31 | 6 |
| afternoon | ap_plastic | 39 | 10 |
| afternoon | at_metal | 1 | 1 |
| afternoon | at_plastic | 63 | 11 |
