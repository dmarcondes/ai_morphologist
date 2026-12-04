# Error account vs session layouts: `work/r2/runs/th2_V1/dev.npz`

Threshold: 0.0. Evaluation: work/lib/evalmines.py count(). Layout: work/r2/layout/layouts.pkl (built from the boxes; analysis only). Tolerance for "on a site": 0.5 x frame AT size (layout-predicted).

## 1. Error counts

| | AP missed | AT missed | answers on no box | total |
|---|---|---|---|---|
| morning | 20 | 103 | 35 | 158 |
| noon | 79 | 5 | 11 | 95 |
| afternoon | 35 | 24 | 15 | 74 |
| all | 134 | 132 | 61 | 327 |

## 2. Answers on no box, by layout category

| category | morning | noon | afternoon | all |
|---|---|---|---|---|
| (a) on a site unboxed in this frame, site boxed in >= 5 frames | 9 | 1 | 4 | 14 |
| (a) on a site unboxed in this frame, site boxed in < 5 frames | 9 | 3 | 0 | 12 |
| (a0) near a site that is boxed in this frame (off-box / duplicate) | 3 | 0 | 1 | 4 |
| (b) on no site of the layout | 9 | 7 | 7 | 23 |
| (c) frame not registered | 5 | 0 | 3 | 8 |

In registered frames: 53 answers on no box; 26 of them on a site unboxed in that frame; 30 within 0.5 AT of some site.

### (a) answers on unboxed sites, by site

| site | class | boxed in frames | answers | frames |
|---|---|---|---|---|
| morning:16 (116) | ap_metal | 4 | 7 | f0006 f0021 f0026 f0032 f0056 f0071 f0072 |
| morning:5 (105) | at_plastic | 44 | 5 | f0043 f0066 f0067 f0068 f0070 |
| morning:18 (118) | ap_metal | 9 | 3 | f0020 f0030 f0057 |
| noon:20 (220) | ap_metal | 2 | 3 | f0095 f0113 f0143 |
| morning:22 (122) | ap_metal | 3 | 2 | f0072 f0074 |
| afternoon:20 (320) | ap_metal | 7 | 2 | f0171 f0172 |
| morning:9 (109) | at_plastic | 51 | 1 | f0066 |
| noon:15 (215) | ap_metal | 27 | 1 | f0147 |
| afternoon:5 (305) | at_plastic | 20 | 1 | f0187 |
| afternoon:17 (317) | ap_plastic | 13 | 1 | f0207 |

### (b) answers on no site (listed individually)

| frame | y | x | score | nearest site | dist to nearest site (AT) | frame AT px |
|---|---|---|---|---|---|---|
| f0007 | 288 | 300 | 0.75 | morning:2 | 0.98 | 55.0 |
| f0008 | 76 | 281 | 0.34 | morning:11 | 0.86 | 51.5 |
| f0027 | 469 | 85 | 0.14 | morning:1 | 3.43 | 26.6 |
| f0043 | 27 | 485 | 12.00 | morning:7 | 27.36 | 15.6 |
| f0043 | 37 | 437 | 0.42 | morning:7 | 25.61 | 15.6 |
| f0058 | 262 | 402 | 0.97 | morning:1 | 3.52 | 28.8 |
| f0069 | 389 | 206 | 0.35 | morning:12 | 5.63 | 15.9 |
| f0073 | 499 | 1 | 0.49 | morning:1 | 2.78 | 53.6 |
| f0073 | 347 | 320 | 0.07 | morning:2 | 1.01 | 53.6 |
| f0081 | 276 | 181 | 0.16 | noon:0 | 1.22 | 48.3 |
| f0096 | 244 | 197 | 0.87 | noon:5 | 5.49 | 48.3 |
| f0097 | 120 | 248 | 1.82 | noon:5 | 5.62 | 51.7 |
| f0107 | 323 | 595 | 1.82 | noon:17 | 7.68 | 26.3 |
| f0117 | 209 | 392 | 0.33 | noon:0 | 5.63 | 20.0 |
| f0143 | 300 | 422 | 1.07 | noon:0 | 5.70 | 29.7 |
| f0146 | 421 | 547 | 0.05 | noon:17 | 7.79 | 18.6 |
| f0162 | 208 | 512 | 1.61 | afternoon:17 | 4.06 | 47.5 |
| f0176 | 501 | 447 | 0.13 | afternoon:3 | 15.78 | 26.5 |
| f0196 | 354 | 501 | 1.12 | afternoon:17 | 57.83 | 5.9 |
| f0196 | 299 | 620 | 0.53 | afternoon:17 | 63.95 | 5.9 |
| f0197 | 122 | 571 | 6.60 | afternoon:17 | 53.20 | 5.8 |
| f0197 | 46 | 545 | 2.74 | afternoon:11 | 47.42 | 5.8 |
| f0207 | 259 | 568 | 0.60 | afternoon:17 | 6.71 | 17.7 |

### (a0) and (c) answers

| frame | category | y | x | score | nearest site | dist (AT) |
|---|---|---|---|---|---|---|
| f0009 | c_unregistered | 94 | 5 | 3.95 |  |  |
| f0009 | c_unregistered | 147 | 14 | 2.25 |  |  |
| f0010 | c_unregistered | 101 | 474 | 4.21 |  |  |
| f0010 | c_unregistered | 262 | 371 | 1.43 |  |  |
| f0072 | a0_boxed_site | 291 | 125 | 3.02 | morning:3 | 0.110 |
| f0072 | a0_boxed_site | 276 | 122 | 2.82 | morning:3 | 0.226 |
| f0072 | a0_boxed_site | 294 | 113 | 2.82 | morning:3 | 0.323 |
| f0075 | c_unregistered | 102 | 317 | 0.60 |  |  |
| f0195 | c_unregistered | 372 | 610 | 0.49 |  |  |
| f0210 | a0_boxed_site | 287 | 265 | 0.78 | afternoon:3 | 0.328 |
| f0216 | c_unregistered | 280 | 425 | 3.76 |  |  |
| f0217 | c_unregistered | 509 | 286 | 5.78 |  |  |

## 3. Misses per physical object

266 missed boxes in total; 248 on a layout site, 18 on boxes without a site (unregistered frame or unmatched box). Cumulative share is of all missed boxes. Full table: `account_th2_V1_objects.tsv`.

| session | site | class | boxes | missed | cum. share | med half-size missed px | med half-size found px |
|---|---|---|---|---|---|---|---|
| morning | morning:10 (110) | at_metal | 50 | 40 | 0.15 | 8.373 | 14.313 |
| noon | noon:15 (215) | ap_metal | 27 | 26 | 0.25 | 5.244 | 7.000 |
| morning | morning:6 (106) | at_plastic | 45 | 25 | 0.34 | 8.485 | 13.000 |
| morning | morning:9 (109) | at_plastic | 51 | 15 | 0.40 | 10.223 | 14.420 |
| noon | noon:1 (201) | ap_plastic | 39 | 15 | 0.45 | 2.739 | 6.084 |
| morning | morning:12 (112) | ap_plastic | 15 | 12 | 0.50 | 6.678 | 7.246 |
| morning | morning:11 (111) | at_metal | 48 | 11 | 0.54 | 6.982 | 10.954 |
| noon | noon:4 (204) | ap_plastic | 39 | 10 | 0.58 | 4.795 | 7.649 |
| noon | noon:3 (203) | ap_plastic | 39 | 9 | 0.61 | 3.742 | 6.122 |
| afternoon | afternoon:14 (314) | ap_plastic | 29 | 8 | 0.64 | 5.872 | 12.757 |
| noon | noon:2 (202) | ap_plastic | 30 | 6 | 0.67 | 3.121 | 5.589 |
| afternoon | afternoon:2 (302) | ap_plastic | 20 | 6 | 0.69 | 2.500 | 5.372 |
| morning | morning:18 (118) | ap_metal | 9 | 4 | 0.70 | 7.114 | 10.198 |
| noon | noon:0 (200) | ap_metal | 27 | 4 | 0.72 | 2.475 | 5.500 |
| afternoon | afternoon:0 (300) | ap_plastic | 13 | 4 | 0.73 | 4.987 | 5.477 |
| afternoon | afternoon:8 (308) | ap_metal | 14 | 4 | 0.75 | 4.622 | 5.098 |
| afternoon | afternoon:9 (309) | at_plastic | 28 | 4 | 0.76 | 3.921 | 7.623 |
| morning | morning:8 (108) | at_plastic | 51 | 3 | 0.77 | 8.216 | 10.223 |
| afternoon | afternoon:3 (303) | at_plastic | 14 | 3 | 0.79 | 7.649 | 11.247 |
| afternoon | afternoon:4 (304) | at_plastic | 21 | 3 | 0.80 | 7.211 | 14.964 |
| afternoon | afternoon:12 (312) | at_plastic | 30 | 3 | 0.81 | 5.745 | 8.660 |
| afternoon | afternoon:20 (320) | ap_metal | 7 | 3 | 0.82 | 3.464 | 5.555 |
| morning | morning:5 (105) | at_plastic | 44 | 2 | 0.83 | 6.995 | 10.601 |
| noon | noon:9 (209) | at_plastic | 42 | 2 | 0.83 | 6.494 | 9.487 |
| noon | noon:18 (218) | ap_plastic | 2 | 2 | 0.84 | 3.514 |  |
| noon | noon:20 (220) | ap_metal | 2 | 2 | 0.85 | 1.984 |  |
| afternoon | afternoon:1 (301) | ap_plastic | 11 | 2 | 0.86 | 4.106 | 5.000 |
| afternoon | afternoon:10 (310) | at_plastic | 22 | 2 | 0.86 | 4.123 | 6.925 |
| afternoon | afternoon:11 (311) | at_plastic | 31 | 2 | 0.87 | 4.077 | 8.660 |
| morning | morning:7 (107) | at_plastic | 45 | 1 | 0.88 | 6.708 | 9.082 |
| morning | morning:14 (114) | at_plastic | 1 | 1 | 0.88 | 7.483 |  |
| morning | morning:15 (115) | at_plastic | 3 | 1 | 0.88 | 4.873 | 9.846 |
| morning | morning:16 (116) | ap_metal | 4 | 1 | 0.89 | 5.500 | 8.646 |
| morning | morning:17 (117) | ap_plastic | 1 | 1 | 0.89 | 8.485 |  |
| morning | morning:19 (119) | at_plastic | 1 | 1 | 0.89 | 8.155 |  |
| morning | morning:20 (120) | at_plastic | 1 | 1 | 0.90 | 6.344 |  |
| morning | morning:23 (123) | at_metal | 1 | 1 | 0.90 | 11.906 |  |
| noon | noon:7 (207) | at_metal | 50 | 1 | 0.91 | 14.832 | 12.460 |
| noon | noon:13 (213) | at_plastic | 41 | 1 | 0.91 | 5.745 | 10.210 |
| noon | noon:17 (217) | at_metal | 30 | 1 | 0.91 | 6.423 | 8.718 |
| afternoon | afternoon:5 (305) | at_plastic | 20 | 1 | 0.92 | 9.708 | 11.247 |
| afternoon | afternoon:13 (313) | at_plastic | 31 | 1 | 0.92 | 3.873 | 8.722 |
| afternoon | afternoon:15 (315) | at_metal | 32 | 1 | 0.92 | 7.348 | 7.211 |
| afternoon | afternoon:16 (316) | ap_metal | 13 | 1 | 0.93 | 6.481 | 7.114 |
| afternoon | afternoon:19 (319) | ap_plastic | 1 | 1 | 0.93 | 6.124 |  |
| morning | NO_SITE | - | 23 | 3 | | | |
| noon | NO_SITE | - | 30 | 5 | | | |
| afternoon | NO_SITE | - | 38 | 10 | | | |

Sites with at least one miss: 45 of 66. Sites never missed: 21.

## 4. Distinct physical objects behind each miss cell

| session | class | missed boxes | of which on a site | distinct sites | top site (misses) | top-3 share | boxes without site |
|---|---|---|---|---|---|---|---|
| morning | AP | 20 | 18 | 4 | morning:12 (12) | 0.85 | 2 |
| noon | AP | 79 | 74 | 8 | noon:15 (26) | 0.65 | 5 |
| afternoon | AP | 35 | 28 | 9 | afternoon:14 (6) | 0.46 | 7 |
| all | AP | 134 | 120 | 21 | noon:15 (26) | 0.40 | 14 |
| morning | AT | 103 | 102 | 12 | morning:10 (40) | 0.78 | 1 |
| noon | AT | 5 | 5 | 4 | noon:9 (2) | 0.80 | 0 |
| afternoon | AT | 24 | 21 | 11 | afternoon:9 (4) | 0.42 | 3 |
| all | AT | 132 | 128 | 27 | morning:10 (40) | 0.61 | 4 |

By box class (fine):

| session | box class | missed | distinct sites |
|---|---|---|---|
| morning | ap_metal | 7 | 2 |
| morning | ap_plastic | 13 | 2 |
| morning | at_metal | 52 | 4 |
| morning | at_plastic | 51 | 9 |
| noon | ap_metal | 32 | 3 |
| noon | ap_plastic | 47 | 7 |
| noon | at_metal | 1 | 1 |
| noon | at_plastic | 4 | 3 |
| afternoon | ap_metal | 12 | 2 |
| afternoon | ap_plastic | 23 | 8 |
| afternoon | at_metal | 1 | 1 |
| afternoon | at_plastic | 23 | 11 |
