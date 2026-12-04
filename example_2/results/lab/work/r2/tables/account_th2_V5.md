# Error account vs session layouts: `work/r2/runs/th2_V5/dev.npz`

Threshold: 0.0. Evaluation: work/lib/evalmines.py count(). Layout: work/r2/layout/layouts.pkl (built from the boxes; analysis only). Tolerance for "on a site": 0.5 x frame AT size (layout-predicted).

## 1. Error counts

| | AP missed | AT missed | answers on no box | total |
|---|---|---|---|---|
| morning | 20 | 96 | 38 | 154 |
| noon | 74 | 5 | 11 | 90 |
| afternoon | 36 | 24 | 20 | 80 |
| all | 130 | 125 | 69 | 324 |

## 2. Answers on no box, by layout category

| category | morning | noon | afternoon | all |
|---|---|---|---|---|
| (a) on a site unboxed in this frame, site boxed in >= 5 frames | 11 | 1 | 8 | 20 |
| (a) on a site unboxed in this frame, site boxed in < 5 frames | 9 | 3 | 0 | 12 |
| (a0) near a site that is boxed in this frame (off-box / duplicate) | 2 | 0 | 0 | 2 |
| (b) on no site of the layout | 11 | 7 | 9 | 27 |
| (c) frame not registered | 5 | 0 | 3 | 8 |

In registered frames: 61 answers on no box; 32 of them on a site unboxed in that frame; 34 within 0.5 AT of some site.

### (a) answers on unboxed sites, by site

| site | class | boxed in frames | answers | frames |
|---|---|---|---|---|
| morning:16 (116) | ap_metal | 4 | 7 | f0006 f0021 f0026 f0032 f0056 f0071 f0072 |
| morning:5 (105) | at_plastic | 44 | 5 | f0043 f0066 f0067 f0068 f0070 |
| morning:18 (118) | ap_metal | 9 | 4 | f0020 f0030 f0057 f0059 |
| afternoon:16 (316) | ap_metal | 13 | 4 | f0203 f0206 f0207 f0211 |
| noon:20 (220) | ap_metal | 2 | 3 | f0078 f0095 f0143 |
| morning:22 (122) | ap_metal | 3 | 2 | f0072 f0074 |
| afternoon:20 (320) | ap_metal | 7 | 2 | f0171 f0172 |
| morning:9 (109) | at_plastic | 51 | 1 | f0066 |
| morning:21 (121) | ap_metal | 6 | 1 | f0030 |
| noon:15 (215) | ap_metal | 27 | 1 | f0147 |
| afternoon:5 (305) | at_plastic | 20 | 1 | f0187 |
| afternoon:17 (317) | ap_plastic | 13 | 1 | f0207 |

### (b) answers on no site (listed individually)

| frame | y | x | score | nearest site | dist to nearest site (AT) | frame AT px |
|---|---|---|---|---|---|---|
| f0006 | 393 | 328 | 0.65 | morning:2 | 0.96 | 54.4 |
| f0007 | 288 | 300 | 0.75 | morning:2 | 0.98 | 55.0 |
| f0008 | 75 | 283 | 1.77 | morning:11 | 0.82 | 51.5 |
| f0027 | 469 | 85 | 0.16 | morning:1 | 3.43 | 26.6 |
| f0043 | 30 | 482 | 11.82 | morning:7 | 27.10 | 15.6 |
| f0043 | 37 | 437 | 0.20 | morning:7 | 25.61 | 15.6 |
| f0058 | 262 | 402 | 0.83 | morning:1 | 3.52 | 28.8 |
| f0069 | 389 | 206 | 0.34 | morning:12 | 5.63 | 15.9 |
| f0072 | 416 | 307 | 1.15 | morning:2 | 1.03 | 53.6 |
| f0073 | 499 | 1 | 0.48 | morning:1 | 2.78 | 53.6 |
| f0073 | 347 | 320 | 0.07 | morning:2 | 1.01 | 53.6 |
| f0081 | 276 | 181 | 0.21 | noon:0 | 1.22 | 48.3 |
| f0096 | 244 | 197 | 0.90 | noon:5 | 5.49 | 48.3 |
| f0097 | 120 | 248 | 1.84 | noon:5 | 5.62 | 51.7 |
| f0107 | 323 | 595 | 1.82 | noon:17 | 7.68 | 26.3 |
| f0117 | 209 | 392 | 0.68 | noon:0 | 5.63 | 20.0 |
| f0143 | 300 | 422 | 1.30 | noon:0 | 5.70 | 29.7 |
| f0146 | 421 | 547 | 0.09 | noon:17 | 7.79 | 18.6 |
| f0162 | 208 | 512 | 1.61 | afternoon:17 | 4.06 | 47.5 |
| f0176 | 501 | 447 | 0.04 | afternoon:3 | 15.78 | 26.5 |
| f0177 | 177 | 323 | 0.66 | afternoon:5 | 6.15 | 24.9 |
| f0196 | 354 | 501 | 1.18 | afternoon:17 | 57.83 | 5.9 |
| f0196 | 299 | 620 | 0.59 | afternoon:17 | 63.95 | 5.9 |
| f0197 | 122 | 571 | 6.59 | afternoon:17 | 53.20 | 5.8 |
| f0197 | 46 | 545 | 2.77 | afternoon:11 | 47.42 | 5.8 |
| f0205 | 492 | 408 | 1.03 | afternoon:16 | 0.64 | 17.6 |
| f0207 | 259 | 568 | 0.43 | afternoon:17 | 6.71 | 17.7 |

### (a0) and (c) answers

| frame | category | y | x | score | nearest site | dist (AT) |
|---|---|---|---|---|---|---|
| f0009 | c_unregistered | 94 | 5 | 3.79 |  |  |
| f0009 | c_unregistered | 147 | 14 | 2.25 |  |  |
| f0010 | c_unregistered | 101 | 474 | 4.22 |  |  |
| f0010 | c_unregistered | 262 | 371 | 1.43 |  |  |
| f0072 | a0_boxed_site | 288 | 115 | 2.35 | morning:3 | 0.254 |
| f0072 | a0_boxed_site | 273 | 125 | 2.10 | morning:3 | 0.255 |
| f0075 | c_unregistered | 102 | 317 | 0.60 |  |  |
| f0195 | c_unregistered | 372 | 610 | 0.20 |  |  |
| f0216 | c_unregistered | 280 | 425 | 3.75 |  |  |
| f0217 | c_unregistered | 510 | 283 | 5.77 |  |  |

## 3. Misses per physical object

255 missed boxes in total; 236 on a layout site, 19 on boxes without a site (unregistered frame or unmatched box). Cumulative share is of all missed boxes. Full table: `account_th2_V5_objects.tsv`.

| session | site | class | boxes | missed | cum. share | med half-size missed px | med half-size found px |
|---|---|---|---|---|---|---|---|
| morning | morning:10 (110) | at_metal | 50 | 40 | 0.16 | 8.373 | 14.313 |
| noon | noon:15 (215) | ap_metal | 27 | 23 | 0.25 | 5.244 | 5.872 |
| morning | morning:6 (106) | at_plastic | 45 | 22 | 0.33 | 8.485 | 13.000 |
| noon | noon:1 (201) | ap_plastic | 39 | 15 | 0.39 | 2.739 | 6.084 |
| morning | morning:9 (109) | at_plastic | 51 | 12 | 0.44 | 8.482 | 14.142 |
| morning | morning:12 (112) | ap_plastic | 15 | 12 | 0.49 | 6.678 | 7.246 |
| morning | morning:11 (111) | at_metal | 48 | 10 | 0.53 | 6.845 | 10.851 |
| noon | noon:3 (203) | ap_plastic | 39 | 9 | 0.56 | 3.742 | 6.122 |
| noon | noon:4 (204) | ap_plastic | 39 | 8 | 0.59 | 4.795 | 7.246 |
| afternoon | afternoon:14 (314) | ap_plastic | 29 | 8 | 0.62 | 5.872 | 12.757 |
| noon | noon:2 (202) | ap_plastic | 30 | 6 | 0.65 | 3.121 | 5.589 |
| afternoon | afternoon:2 (302) | ap_plastic | 20 | 6 | 0.67 | 2.500 | 5.372 |
| afternoon | afternoon:0 (300) | ap_plastic | 13 | 5 | 0.69 | 5.000 | 4.739 |
| morning | morning:18 (118) | ap_metal | 9 | 4 | 0.71 | 7.114 | 10.198 |
| noon | noon:0 (200) | ap_metal | 27 | 4 | 0.72 | 2.475 | 5.500 |
| morning | morning:8 (108) | at_plastic | 51 | 3 | 0.73 | 8.216 | 10.223 |
| afternoon | afternoon:4 (304) | at_plastic | 21 | 3 | 0.75 | 7.211 | 14.964 |
| afternoon | afternoon:8 (308) | ap_metal | 14 | 3 | 0.76 | 4.500 | 5.000 |
| afternoon | afternoon:15 (315) | at_metal | 32 | 3 | 0.77 | 4.243 | 7.246 |
| afternoon | afternoon:20 (320) | ap_metal | 7 | 3 | 0.78 | 3.464 | 5.555 |
| morning | morning:5 (105) | at_plastic | 44 | 2 | 0.79 | 6.995 | 10.601 |
| noon | noon:9 (209) | at_plastic | 42 | 2 | 0.80 | 6.494 | 9.487 |
| noon | noon:18 (218) | ap_plastic | 2 | 2 | 0.80 | 3.514 |  |
| noon | noon:20 (220) | ap_metal | 2 | 2 | 0.81 | 1.984 |  |
| afternoon | afternoon:1 (301) | ap_plastic | 11 | 2 | 0.82 | 4.106 | 5.000 |
| afternoon | afternoon:3 (303) | at_plastic | 14 | 2 | 0.83 | 7.932 | 10.986 |
| afternoon | afternoon:9 (309) | at_plastic | 28 | 2 | 0.84 | 3.921 | 7.123 |
| afternoon | afternoon:10 (310) | at_plastic | 22 | 2 | 0.84 | 4.123 | 6.925 |
| afternoon | afternoon:11 (311) | at_plastic | 31 | 2 | 0.85 | 4.077 | 8.660 |
| afternoon | afternoon:13 (313) | at_plastic | 31 | 2 | 0.86 | 4.282 | 8.944 |
| morning | morning:7 (107) | at_plastic | 45 | 1 | 0.86 | 6.708 | 9.082 |
| morning | morning:14 (114) | at_plastic | 1 | 1 | 0.87 | 7.483 |  |
| morning | morning:15 (115) | at_plastic | 3 | 1 | 0.87 | 4.873 | 9.846 |
| morning | morning:16 (116) | ap_metal | 4 | 1 | 0.87 | 5.500 | 8.646 |
| morning | morning:17 (117) | ap_plastic | 1 | 1 | 0.88 | 8.485 |  |
| morning | morning:19 (119) | at_plastic | 1 | 1 | 0.88 | 8.155 |  |
| morning | morning:20 (120) | at_plastic | 1 | 1 | 0.89 | 6.344 |  |
| morning | morning:23 (123) | at_metal | 1 | 1 | 0.89 | 11.906 |  |
| noon | noon:7 (207) | at_metal | 50 | 1 | 0.89 | 14.832 | 12.460 |
| noon | noon:13 (213) | at_plastic | 41 | 1 | 0.90 | 5.745 | 10.210 |
| noon | noon:17 (217) | at_metal | 30 | 1 | 0.90 | 6.423 | 8.718 |
| afternoon | afternoon:5 (305) | at_plastic | 20 | 1 | 0.91 | 9.708 | 11.247 |
| afternoon | afternoon:12 (312) | at_plastic | 30 | 1 | 0.91 | 5.745 | 8.485 |
| afternoon | afternoon:16 (316) | ap_metal | 13 | 1 | 0.91 | 6.481 | 7.114 |
| afternoon | afternoon:17 (317) | ap_plastic | 13 | 1 | 0.92 | 4.387 | 6.826 |
| afternoon | afternoon:18 (318) | ap_plastic | 1 | 1 | 0.92 | 4.743 |  |
| afternoon | afternoon:19 (319) | ap_plastic | 1 | 1 | 0.93 | 6.124 |  |
| morning | NO_SITE | - | 23 | 3 | | | |
| noon | NO_SITE | - | 30 | 5 | | | |
| afternoon | NO_SITE | - | 38 | 11 | | | |

Sites with at least one miss: 47 of 66. Sites never missed: 19.

## 4. Distinct physical objects behind each miss cell

| session | class | missed boxes | of which on a site | distinct sites | top site (misses) | top-3 share | boxes without site |
|---|---|---|---|---|---|---|---|
| morning | AP | 20 | 18 | 4 | morning:12 (12) | 0.85 | 2 |
| noon | AP | 74 | 69 | 8 | noon:15 (23) | 0.64 | 5 |
| afternoon | AP | 36 | 29 | 11 | afternoon:14 (6) | 0.47 | 7 |
| all | AP | 130 | 116 | 23 | noon:15 (23) | 0.38 | 14 |
| morning | AT | 96 | 95 | 12 | morning:10 (40) | 0.77 | 1 |
| noon | AT | 5 | 5 | 4 | noon:9 (2) | 0.80 | 0 |
| afternoon | AT | 24 | 20 | 11 | afternoon:15 (3) | 0.33 | 4 |
| all | AT | 125 | 120 | 27 | morning:10 (40) | 0.59 | 5 |

By box class (fine):

| session | box class | missed | distinct sites |
|---|---|---|---|
| morning | ap_metal | 7 | 2 |
| morning | ap_plastic | 13 | 2 |
| morning | at_metal | 51 | 4 |
| morning | at_plastic | 45 | 9 |
| noon | ap_metal | 29 | 3 |
| noon | ap_plastic | 45 | 7 |
| noon | at_metal | 1 | 1 |
| noon | at_plastic | 4 | 3 |
| afternoon | ap_metal | 12 | 2 |
| afternoon | ap_plastic | 24 | 10 |
| afternoon | at_metal | 1 | 1 |
| afternoon | at_plastic | 23 | 11 |
