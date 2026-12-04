# Error account vs session layouts: `work/r2/runs/th2_V4/dev.npz`

Threshold: 0.0. Evaluation: work/lib/evalmines.py count(). Layout: work/r2/layout/layouts.pkl (built from the boxes; analysis only). Tolerance for "on a site": 0.5 x frame AT size (layout-predicted).

## 1. Error counts

| | AP missed | AT missed | answers on no box | total |
|---|---|---|---|---|
| morning | 22 | 102 | 32 | 156 |
| noon | 77 | 6 | 14 | 97 |
| afternoon | 36 | 23 | 14 | 73 |
| all | 135 | 131 | 60 | 326 |

## 2. Answers on no box, by layout category

| category | morning | noon | afternoon | all |
|---|---|---|---|---|
| (a) on a site unboxed in this frame, site boxed in >= 5 frames | 8 | 2 | 4 | 14 |
| (a) on a site unboxed in this frame, site boxed in < 5 frames | 9 | 4 | 0 | 13 |
| (a0) near a site that is boxed in this frame (off-box / duplicate) | 3 | 0 | 1 | 4 |
| (b) on no site of the layout | 7 | 8 | 6 | 21 |
| (c) frame not registered | 5 | 0 | 3 | 8 |

In registered frames: 52 answers on no box; 27 of them on a site unboxed in that frame; 31 within 0.5 AT of some site.

### (a) answers on unboxed sites, by site

| site | class | boxed in frames | answers | frames |
|---|---|---|---|---|
| morning:16 (116) | ap_metal | 4 | 7 | f0006 f0021 f0026 f0032 f0056 f0071 f0072 |
| morning:5 (105) | at_plastic | 44 | 5 | f0043 f0066 f0067 f0068 f0070 |
| noon:20 (220) | ap_metal | 2 | 4 | f0080 f0095 f0113 f0143 |
| morning:18 (118) | ap_metal | 9 | 2 | f0020 f0057 |
| morning:22 (122) | ap_metal | 3 | 2 | f0072 f0074 |
| noon:15 (215) | ap_metal | 27 | 2 | f0076 f0147 |
| afternoon:20 (320) | ap_metal | 7 | 2 | f0171 f0172 |
| morning:9 (109) | at_plastic | 51 | 1 | f0066 |
| afternoon:5 (305) | at_plastic | 20 | 1 | f0187 |
| afternoon:17 (317) | ap_plastic | 13 | 1 | f0207 |

### (b) answers on no site (listed individually)

| frame | y | x | score | nearest site | dist to nearest site (AT) | frame AT px |
|---|---|---|---|---|---|---|
| f0007 | 286 | 299 | 0.57 | morning:2 | 0.96 | 55.0 |
| f0008 | 77 | 282 | 0.57 | morning:11 | 0.86 | 51.5 |
| f0043 | 30 | 482 | 12.04 | morning:7 | 27.10 | 15.6 |
| f0043 | 37 | 437 | 0.18 | morning:7 | 25.61 | 15.6 |
| f0058 | 262 | 402 | 0.75 | morning:1 | 3.52 | 28.8 |
| f0069 | 388 | 203 | 0.22 | morning:12 | 5.81 | 15.9 |
| f0073 | 499 | 1 | 0.40 | morning:1 | 2.78 | 53.6 |
| f0081 | 277 | 181 | 0.72 | noon:0 | 1.24 | 48.3 |
| f0096 | 244 | 197 | 2.52 | noon:5 | 5.49 | 48.3 |
| f0097 | 117 | 248 | 2.23 | noon:0 | 5.65 | 51.7 |
| f0107 | 323 | 595 | 1.68 | noon:17 | 7.68 | 26.3 |
| f0109 | 224 | 13 | 0.14 | noon:17 | 12.91 | 25.9 |
| f0117 | 209 | 392 | 0.15 | noon:0 | 5.63 | 20.0 |
| f0143 | 300 | 422 | 0.95 | noon:0 | 5.70 | 29.7 |
| f0146 | 421 | 547 | 0.38 | noon:17 | 7.79 | 18.6 |
| f0162 | 208 | 512 | 1.91 | afternoon:17 | 4.06 | 47.5 |
| f0196 | 354 | 501 | 0.92 | afternoon:17 | 57.83 | 5.9 |
| f0196 | 299 | 620 | 0.33 | afternoon:17 | 63.95 | 5.9 |
| f0197 | 122 | 571 | 6.49 | afternoon:17 | 53.20 | 5.8 |
| f0197 | 46 | 545 | 2.61 | afternoon:11 | 47.42 | 5.8 |
| f0207 | 260 | 570 | 0.68 | afternoon:17 | 6.83 | 17.7 |

### (a0) and (c) answers

| frame | category | y | x | score | nearest site | dist (AT) |
|---|---|---|---|---|---|---|
| f0006 | a0_boxed_site | 274 | 128 | 0.03 | morning:3 | 0.327 |
| f0009 | c_unregistered | 94 | 5 | 4.09 |  |  |
| f0009 | c_unregistered | 147 | 14 | 2.44 |  |  |
| f0010 | c_unregistered | 101 | 474 | 4.15 |  |  |
| f0010 | c_unregistered | 262 | 371 | 1.39 |  |  |
| f0072 | a0_boxed_site | 278 | 123 | 2.72 | morning:3 | 0.185 |
| f0072 | a0_boxed_site | 294 | 113 | 2.67 | morning:3 | 0.323 |
| f0075 | c_unregistered | 102 | 317 | 0.55 |  |  |
| f0195 | c_unregistered | 372 | 610 | 0.29 |  |  |
| f0210 | a0_boxed_site | 287 | 265 | 0.87 | afternoon:3 | 0.328 |
| f0216 | c_unregistered | 281 | 425 | 3.82 |  |  |
| f0217 | c_unregistered | 510 | 283 | 5.76 |  |  |

## 3. Misses per physical object

266 missed boxes in total; 248 on a layout site, 18 on boxes without a site (unregistered frame or unmatched box). Cumulative share is of all missed boxes. Full table: `account_th2_V4_objects.tsv`.

| session | site | class | boxes | missed | cum. share | med half-size missed px | med half-size found px |
|---|---|---|---|---|---|---|---|
| morning | morning:10 (110) | at_metal | 50 | 40 | 0.15 | 8.373 | 14.313 |
| morning | morning:6 (106) | at_plastic | 45 | 25 | 0.24 | 8.485 | 13.000 |
| noon | noon:15 (215) | ap_metal | 27 | 23 | 0.33 | 5.196 | 6.239 |
| noon | noon:1 (201) | ap_plastic | 39 | 15 | 0.39 | 2.739 | 6.084 |
| morning | morning:9 (109) | at_plastic | 51 | 14 | 0.44 | 9.470 | 14.142 |
| morning | morning:12 (112) | ap_plastic | 15 | 12 | 0.48 | 6.678 | 7.246 |
| morning | morning:11 (111) | at_metal | 48 | 11 | 0.53 | 6.982 | 10.954 |
| noon | noon:4 (204) | ap_plastic | 39 | 11 | 0.57 | 4.899 | 7.681 |
| noon | noon:3 (203) | ap_plastic | 39 | 9 | 0.60 | 3.742 | 6.122 |
| afternoon | afternoon:14 (314) | ap_plastic | 29 | 8 | 0.63 | 5.872 | 12.757 |
| noon | noon:2 (202) | ap_plastic | 30 | 6 | 0.65 | 3.121 | 5.589 |
| afternoon | afternoon:2 (302) | ap_plastic | 20 | 6 | 0.68 | 2.500 | 5.372 |
| morning | morning:18 (118) | ap_metal | 9 | 5 | 0.70 | 6.745 | 10.723 |
| noon | noon:0 (200) | ap_metal | 27 | 4 | 0.71 | 2.475 | 5.500 |
| afternoon | afternoon:0 (300) | ap_plastic | 13 | 4 | 0.73 | 4.987 | 5.477 |
| afternoon | afternoon:8 (308) | ap_metal | 14 | 4 | 0.74 | 4.622 | 5.098 |
| afternoon | afternoon:9 (309) | at_plastic | 28 | 4 | 0.76 | 3.921 | 7.623 |
| morning | morning:8 (108) | at_plastic | 51 | 3 | 0.77 | 8.216 | 10.223 |
| noon | noon:17 (217) | at_metal | 30 | 3 | 0.78 | 6.423 | 8.746 |
| afternoon | afternoon:3 (303) | at_plastic | 14 | 3 | 0.79 | 7.649 | 11.247 |
| afternoon | afternoon:15 (315) | at_metal | 32 | 3 | 0.80 | 4.243 | 7.246 |
| afternoon | afternoon:20 (320) | ap_metal | 7 | 3 | 0.81 | 3.464 | 5.555 |
| morning | morning:5 (105) | at_plastic | 44 | 2 | 0.82 | 6.995 | 10.601 |
| noon | noon:9 (209) | at_plastic | 42 | 2 | 0.83 | 6.494 | 9.487 |
| noon | noon:18 (218) | ap_plastic | 2 | 2 | 0.83 | 3.514 |  |
| noon | noon:20 (220) | ap_metal | 2 | 2 | 0.84 | 1.984 |  |
| afternoon | afternoon:1 (301) | ap_plastic | 11 | 2 | 0.85 | 4.106 | 5.000 |
| afternoon | afternoon:10 (310) | at_plastic | 22 | 2 | 0.86 | 4.123 | 6.925 |
| afternoon | afternoon:11 (311) | at_plastic | 31 | 2 | 0.86 | 4.077 | 8.660 |
| afternoon | afternoon:12 (312) | at_plastic | 30 | 2 | 0.87 | 5.372 | 8.573 |
| morning | morning:7 (107) | at_plastic | 45 | 1 | 0.88 | 6.708 | 9.082 |
| morning | morning:14 (114) | at_plastic | 1 | 1 | 0.88 | 7.483 |  |
| morning | morning:15 (115) | at_plastic | 3 | 1 | 0.88 | 4.873 | 9.846 |
| morning | morning:16 (116) | ap_metal | 4 | 1 | 0.89 | 5.500 | 8.646 |
| morning | morning:17 (117) | ap_plastic | 1 | 1 | 0.89 | 8.485 |  |
| morning | morning:19 (119) | at_plastic | 1 | 1 | 0.89 | 8.155 |  |
| morning | morning:20 (120) | at_plastic | 1 | 1 | 0.90 | 6.344 |  |
| morning | morning:21 (121) | ap_metal | 6 | 1 | 0.90 | 9.000 | 8.216 |
| morning | morning:23 (123) | at_metal | 1 | 1 | 0.91 | 11.906 |  |
| noon | noon:13 (213) | at_plastic | 41 | 1 | 0.91 | 5.745 | 10.210 |
| afternoon | afternoon:4 (304) | at_plastic | 21 | 1 | 0.91 | 7.211 | 14.964 |
| afternoon | afternoon:5 (305) | at_plastic | 20 | 1 | 0.92 | 9.708 | 11.247 |
| afternoon | afternoon:13 (313) | at_plastic | 31 | 1 | 0.92 | 3.873 | 8.722 |
| afternoon | afternoon:16 (316) | ap_metal | 13 | 1 | 0.92 | 6.481 | 7.114 |
| afternoon | afternoon:18 (318) | ap_plastic | 1 | 1 | 0.93 | 4.743 |  |
| afternoon | afternoon:19 (319) | ap_plastic | 1 | 1 | 0.93 | 6.124 |  |
| morning | NO_SITE | - | 23 | 3 | | | |
| noon | NO_SITE | - | 30 | 5 | | | |
| afternoon | NO_SITE | - | 38 | 10 | | | |

Sites with at least one miss: 46 of 66. Sites never missed: 20.

## 4. Distinct physical objects behind each miss cell

| session | class | missed boxes | of which on a site | distinct sites | top site (misses) | top-3 share | boxes without site |
|---|---|---|---|---|---|---|---|
| morning | AP | 22 | 20 | 5 | morning:12 (12) | 0.82 | 2 |
| noon | AP | 77 | 72 | 8 | noon:15 (23) | 0.64 | 5 |
| afternoon | AP | 36 | 29 | 10 | afternoon:14 (6) | 0.44 | 7 |
| all | AP | 135 | 121 | 23 | noon:15 (23) | 0.37 | 14 |
| morning | AT | 102 | 101 | 12 | morning:10 (40) | 0.77 | 1 |
| noon | AT | 6 | 6 | 3 | noon:17 (3) | 1.00 | 0 |
| afternoon | AT | 23 | 20 | 11 | afternoon:9 (4) | 0.39 | 3 |
| all | AT | 131 | 127 | 26 | morning:10 (40) | 0.60 | 4 |

By box class (fine):

| session | box class | missed | distinct sites |
|---|---|---|---|
| morning | ap_metal | 9 | 3 |
| morning | ap_plastic | 13 | 2 |
| morning | at_metal | 52 | 4 |
| morning | at_plastic | 50 | 9 |
| noon | ap_metal | 29 | 3 |
| noon | ap_plastic | 48 | 7 |
| noon | at_metal | 3 | 1 |
| noon | at_plastic | 3 | 2 |
| afternoon | ap_metal | 12 | 2 |
| afternoon | ap_plastic | 24 | 9 |
| afternoon | at_metal | 1 | 1 |
| afternoon | at_plastic | 22 | 11 |
