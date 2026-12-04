# Error account vs session layouts: `work/r2/runs/vis2_L0/dev.npz`

Threshold: 0.0. Evaluation: work/lib/evalmines.py count(). Layout: work/r2/layout/layouts.pkl (built from the boxes; analysis only). Tolerance for "on a site": 0.5 x frame AT size (layout-predicted).

## 1. Error counts

| | AP missed | AT missed | answers on no box | total |
|---|---|---|---|---|
| morning | 23 | 93 | 44 | 160 |
| noon | 70 | 5 | 15 | 90 |
| afternoon | 20 | 16 | 28 | 64 |
| all | 113 | 114 | 87 | 314 |

## 2. Answers on no box, by layout category

| category | morning | noon | afternoon | all |
|---|---|---|---|---|
| (a) on a site unboxed in this frame, site boxed in >= 5 frames | 13 | 1 | 7 | 21 |
| (a) on a site unboxed in this frame, site boxed in < 5 frames | 9 | 1 | 0 | 10 |
| (a0) near a site that is boxed in this frame (off-box / duplicate) | 0 | 0 | 1 | 1 |
| (b) on no site of the layout | 20 | 11 | 14 | 45 |
| (c) frame not registered | 2 | 2 | 6 | 10 |

In registered frames: 77 answers on no box; 31 of them on a site unboxed in that frame; 32 within 0.5 AT of some site.

### (a) answers on unboxed sites, by site

| site | class | boxed in frames | answers | frames |
|---|---|---|---|---|
| morning:16 (116) | ap_metal | 4 | 7 | f0006 f0021 f0026 f0032 f0058 f0071 f0072 |
| morning:5 (105) | at_plastic | 44 | 5 | f0043 f0066 f0067 f0068 f0070 |
| morning:18 (118) | ap_metal | 9 | 5 | f0020 f0021 f0030 f0057 f0059 |
| afternoon:20 (320) | ap_metal | 7 | 3 | f0171 f0172 f0174 |
| morning:21 (121) | ap_metal | 6 | 2 | f0021 f0023 |
| morning:22 (122) | ap_metal | 3 | 2 | f0072 f0074 |
| morning:9 (109) | at_plastic | 51 | 1 | f0066 |
| noon:15 (215) | ap_metal | 27 | 1 | f0147 |
| noon:20 (220) | ap_metal | 2 | 1 | f0143 |
| afternoon:2 (302) | ap_plastic | 20 | 1 | f0183 |
| afternoon:5 (305) | at_plastic | 20 | 1 | f0187 |
| afternoon:8 (308) | ap_metal | 14 | 1 | f0188 |
| afternoon:17 (317) | ap_plastic | 13 | 1 | f0207 |

### (b) answers on no site (listed individually)

| frame | y | x | score | nearest site | dist to nearest site (AT) | frame AT px |
|---|---|---|---|---|---|---|
| f0007 | 287 | 299 | 0.77 | morning:2 | 0.98 | 55.0 |
| f0008 | 75 | 283 | 0.31 | morning:11 | 0.82 | 51.5 |
| f0023 | 217 | 139 | 0.00 | morning:1 | 3.52 | 27.4 |
| f0024 | 111 | 117 | 0.32 | morning:1 | 3.32 | 27.9 |
| f0024 | 465 | 380 | 0.03 | morning:22 | 7.97 | 27.9 |
| f0025 | 441 | 387 | 0.26 | morning:22 | 8.14 | 26.8 |
| f0026 | 354 | 41 | 0.73 | morning:1 | 3.44 | 26.4 |
| f0027 | 469 | 85 | 1.87 | morning:1 | 3.43 | 26.6 |
| f0029 | 402 | 428 | 0.24 | morning:1 | 3.60 | 27.7 |
| f0033 | 443 | 196 | 0.02 | morning:12 | 5.90 | 19.0 |
| f0040 | 22 | 531 | 0.02 | morning:12 | 12.25 | 19.2 |
| f0043 | 29 | 483 | 18.27 | morning:7 | 27.19 | 15.6 |
| f0043 | 37 | 437 | 4.63 | morning:7 | 25.61 | 15.6 |
| f0054 | 467 | 627 | 0.62 | morning:22 | 17.42 | 12.4 |
| f0057 | 30 | 387 | 0.69 | morning:1 | 3.60 | 28.0 |
| f0058 | 262 | 402 | 2.22 | morning:1 | 3.52 | 28.8 |
| f0061 | 382 | 43 | 0.98 | morning:12 | 12.17 | 19.0 |
| f0067 | 243 | 12 | 0.53 | morning:12 | 10.31 | 15.7 |
| f0069 | 389 | 206 | 0.21 | morning:12 | 5.63 | 15.9 |
| f0072 | 416 | 307 | 0.93 | morning:2 | 1.03 | 53.6 |
| f0081 | 275 | 185 | 0.89 | noon:0 | 1.15 | 48.3 |
| f0089 | 340 | 133 | 2.48 | noon:17 | 1.52 | 44.0 |
| f0094 | 174 | 570 | 0.46 | noon:10 | 0.62 | 46.7 |
| f0095 | 242 | 486 | 0.89 | noon:4 | 1.39 | 47.4 |
| f0096 | 244 | 197 | 0.20 | noon:5 | 5.49 | 48.3 |
| f0097 | 117 | 248 | 2.46 | noon:0 | 5.65 | 51.7 |
| f0107 | 323 | 595 | 1.51 | noon:17 | 7.68 | 26.3 |
| f0117 | 209 | 392 | 0.76 | noon:0 | 5.63 | 20.0 |
| f0120 | 384 | 262 | 0.70 | noon:16 | 14.73 | 17.3 |
| f0143 | 302 | 422 | 1.10 | noon:0 | 5.68 | 29.7 |
| f0146 | 421 | 547 | 0.10 | noon:17 | 7.79 | 18.6 |
| f0161 | 208 | 525 | 0.29 | afternoon:17 | 4.07 | 48.9 |
| f0162 | 208 | 512 | 2.19 | afternoon:17 | 4.06 | 47.5 |
| f0162 | 74 | 514 | 0.03 | afternoon:11 | 2.18 | 47.5 |
| f0175 | 437 | 25 | 0.45 | afternoon:3 | 12.84 | 26.9 |
| f0176 | 502 | 447 | 0.66 | afternoon:3 | 15.81 | 26.5 |
| f0193 | 48 | 638 | 0.02 | afternoon:11 | 45.89 | 6.7 |
| f0194 | 412 | 521 | 1.24 | afternoon:17 | 55.91 | 6.5 |
| f0194 | 434 | 523 | 0.96 | afternoon:17 | 59.00 | 6.5 |
| f0196 | 354 | 501 | 1.97 | afternoon:17 | 57.83 | 5.9 |
| f0196 | 298 | 620 | 1.50 | afternoon:17 | 63.85 | 5.9 |
| f0196 | 374 | 503 | 0.70 | afternoon:17 | 60.96 | 5.9 |
| f0197 | 122 | 571 | 4.44 | afternoon:17 | 53.20 | 5.8 |
| f0197 | 43 | 550 | 0.34 | afternoon:11 | 48.26 | 5.8 |
| f0213 | 327 | 367 | 1.05 | afternoon:10 | 2.78 | 48.4 |

### (a0) and (c) answers

| frame | category | y | x | score | nearest site | dist (AT) |
|---|---|---|---|---|---|---|
| f0009 | c_unregistered | 94 | 5 | 9.64 |  |  |
| f0075 | c_unregistered | 102 | 317 | 1.52 |  |  |
| f0085 | c_unregistered | 337 | 85 | 1.59 |  |  |
| f0129 | c_unregistered | 367 | 485 | 0.10 |  |  |
| f0192 | c_unregistered | 394 | 545 | 2.08 |  |  |
| f0192 | c_unregistered | 371 | 542 | 1.98 |  |  |
| f0195 | c_unregistered | 372 | 610 | 2.36 |  |  |
| f0195 | c_unregistered | 394 | 612 | 1.36 |  |  |
| f0210 | a0_boxed_site | 287 | 265 | 1.30 | afternoon:3 | 0.328 |
| f0216 | c_unregistered | 280 | 425 | 5.00 |  |  |
| f0217 | c_unregistered | 509 | 286 | 8.23 |  |  |

## 3. Misses per physical object

227 missed boxes in total; 212 on a layout site, 15 on boxes without a site (unregistered frame or unmatched box). Cumulative share is of all missed boxes. Full table: `account_vis2_L0_objects.tsv`.

| session | site | class | boxes | missed | cum. share | med half-size missed px | med half-size found px |
|---|---|---|---|---|---|---|---|
| morning | morning:10 (110) | at_metal | 50 | 38 | 0.17 | 8.373 | 11.995 |
| noon | noon:15 (215) | ap_metal | 27 | 25 | 0.28 | 5.244 | 6.122 |
| morning | morning:6 (106) | at_plastic | 45 | 23 | 0.38 | 8.485 | 13.000 |
| noon | noon:1 (201) | ap_plastic | 39 | 15 | 0.44 | 2.739 | 6.084 |
| morning | morning:12 (112) | ap_plastic | 15 | 13 | 0.50 | 6.837 | 7.848 |
| morning | morning:9 (109) | at_plastic | 51 | 11 | 0.55 | 8.246 | 12.869 |
| morning | morning:11 (111) | at_metal | 48 | 11 | 0.60 | 6.982 | 10.954 |
| noon | noon:3 (203) | ap_plastic | 39 | 8 | 0.63 | 3.750 | 6.000 |
| noon | noon:4 (204) | ap_plastic | 39 | 8 | 0.67 | 4.833 | 7.246 |
| afternoon | afternoon:14 (314) | ap_plastic | 29 | 8 | 0.70 | 5.872 | 12.757 |
| morning | morning:18 (118) | ap_metal | 9 | 4 | 0.72 | 7.114 | 10.198 |
| noon | noon:0 (200) | ap_metal | 27 | 4 | 0.74 | 2.475 | 5.500 |
| noon | noon:2 (202) | ap_plastic | 30 | 4 | 0.76 | 2.500 | 5.110 |
| afternoon | afternoon:3 (303) | at_plastic | 14 | 3 | 0.77 | 8.216 | 11.247 |
| morning | morning:5 (105) | at_plastic | 44 | 2 | 0.78 | 6.995 | 10.601 |
| morning | morning:8 (108) | at_plastic | 51 | 2 | 0.79 | 8.580 | 10.223 |
| noon | noon:9 (209) | at_plastic | 42 | 2 | 0.80 | 6.494 | 9.487 |
| noon | noon:17 (217) | at_metal | 30 | 2 | 0.81 | 6.334 | 8.732 |
| noon | noon:18 (218) | ap_plastic | 2 | 2 | 0.81 | 3.514 |  |
| noon | noon:20 (220) | ap_metal | 2 | 2 | 0.82 | 1.984 |  |
| afternoon | afternoon:12 (312) | at_plastic | 30 | 2 | 0.83 | 5.372 | 8.573 |
| morning | morning:7 (107) | at_plastic | 45 | 1 | 0.84 | 6.708 | 9.082 |
| morning | morning:14 (114) | at_plastic | 1 | 1 | 0.84 | 7.483 |  |
| morning | morning:15 (115) | at_plastic | 3 | 1 | 0.85 | 4.873 | 9.846 |
| morning | morning:16 (116) | ap_metal | 4 | 1 | 0.85 | 5.500 | 8.646 |
| morning | morning:17 (117) | ap_plastic | 1 | 1 | 0.85 | 8.485 |  |
| morning | morning:19 (119) | at_plastic | 1 | 1 | 0.86 | 8.155 |  |
| morning | morning:20 (120) | at_plastic | 1 | 1 | 0.86 | 6.344 |  |
| morning | morning:23 (123) | at_metal | 1 | 1 | 0.87 | 11.906 |  |
| noon | noon:13 (213) | at_plastic | 41 | 1 | 0.87 | 5.745 | 10.210 |
| afternoon | afternoon:0 (300) | ap_plastic | 13 | 1 | 0.88 | 4.975 | 5.239 |
| afternoon | afternoon:1 (301) | ap_plastic | 11 | 1 | 0.88 | 4.243 | 4.872 |
| afternoon | afternoon:2 (302) | ap_plastic | 20 | 1 | 0.89 | 2.500 | 5.000 |
| afternoon | afternoon:4 (304) | at_plastic | 21 | 1 | 0.89 | 28.496 | 13.211 |
| afternoon | afternoon:8 (308) | ap_metal | 14 | 1 | 0.89 | 4.472 | 5.000 |
| afternoon | afternoon:9 (309) | at_plastic | 28 | 1 | 0.90 | 3.873 | 7.000 |
| afternoon | afternoon:10 (310) | at_plastic | 22 | 1 | 0.90 | 4.062 | 6.708 |
| afternoon | afternoon:11 (311) | at_plastic | 31 | 1 | 0.91 | 3.464 | 8.573 |
| afternoon | afternoon:13 (313) | at_plastic | 31 | 1 | 0.91 | 3.873 | 8.722 |
| afternoon | afternoon:15 (315) | at_metal | 32 | 1 | 0.92 | 7.348 | 7.211 |
| afternoon | afternoon:16 (316) | ap_metal | 13 | 1 | 0.92 | 6.481 | 7.114 |
| afternoon | afternoon:18 (318) | ap_plastic | 1 | 1 | 0.93 | 4.743 |  |
| afternoon | afternoon:19 (319) | ap_plastic | 1 | 1 | 0.93 | 6.124 |  |
| afternoon | afternoon:20 (320) | ap_metal | 7 | 1 | 0.93 | 3.464 | 5.555 |
| morning | NO_SITE | - | 23 | 4 | | | |
| noon | NO_SITE | - | 30 | 2 | | | |
| afternoon | NO_SITE | - | 38 | 9 | | | |

Sites with at least one miss: 44 of 66. Sites never missed: 22.

## 4. Distinct physical objects behind each miss cell

| session | class | missed boxes | of which on a site | distinct sites | top site (misses) | top-3 share | boxes without site |
|---|---|---|---|---|---|---|---|
| morning | AP | 23 | 20 | 5 | morning:12 (13) | 0.78 | 3 |
| noon | AP | 70 | 68 | 8 | noon:15 (25) | 0.69 | 2 |
| afternoon | AP | 20 | 14 | 9 | afternoon:14 (6) | 0.40 | 6 |
| all | AP | 113 | 102 | 22 | noon:15 (25) | 0.47 | 11 |
| morning | AT | 93 | 92 | 12 | morning:10 (38) | 0.77 | 1 |
| noon | AT | 5 | 5 | 3 | noon:9 (2) | 1.00 | 0 |
| afternoon | AT | 16 | 13 | 10 | afternoon:14 (2) | 0.38 | 3 |
| all | AT | 114 | 110 | 25 | morning:10 (38) | 0.63 | 4 |

By box class (fine):

| session | box class | missed | distinct sites |
|---|---|---|---|
| morning | ap_metal | 9 | 3 |
| morning | ap_plastic | 14 | 2 |
| morning | at_metal | 50 | 4 |
| morning | at_plastic | 43 | 9 |
| noon | ap_metal | 29 | 3 |
| noon | ap_plastic | 41 | 7 |
| noon | at_metal | 2 | 1 |
| noon | at_plastic | 3 | 2 |
| afternoon | ap_metal | 6 | 1 |
| afternoon | ap_plastic | 14 | 8 |
| afternoon | at_metal | 1 | 1 |
| afternoon | at_plastic | 15 | 10 |
