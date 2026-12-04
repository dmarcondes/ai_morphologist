# Error account vs session layouts: `work/r2/runs/ls_LS3_P/dev.npz`

Threshold: 0.0. Evaluation: work/lib/evalmines.py count(). Layout: work/r2/layout/layouts.pkl (built from the boxes; analysis only). Tolerance for "on a site": 0.5 x frame AT size (layout-predicted).

## 1. Error counts

| | AP missed | AT missed | answers on no box | total |
|---|---|---|---|---|
| morning | 21 | 212 | 38 | 271 |
| noon | 76 | 6 | 12 | 94 |
| afternoon | 36 | 31 | 14 | 81 |
| all | 133 | 249 | 64 | 446 |

## 2. Answers on no box, by layout category

| category | morning | noon | afternoon | all |
|---|---|---|---|---|
| (a) on a site unboxed in this frame, site boxed in >= 5 frames | 10 | 1 | 5 | 16 |
| (a) on a site unboxed in this frame, site boxed in < 5 frames | 6 | 2 | 0 | 8 |
| (a0) near a site that is boxed in this frame (off-box / duplicate) | 0 | 0 | 0 | 0 |
| (b) on no site of the layout | 14 | 8 | 6 | 28 |
| (c) frame not registered | 8 | 1 | 3 | 12 |

In registered frames: 52 answers on no box; 24 of them on a site unboxed in that frame; 24 within 0.5 AT of some site.

### (a) answers on unboxed sites, by site

| site | class | boxed in frames | answers | frames |
|---|---|---|---|---|
| morning:18 (118) | ap_metal | 9 | 6 | f0020 f0030 f0057 f0058 f0059 f0063 |
| morning:5 (105) | at_plastic | 44 | 4 | f0066 f0067 f0068 f0070 |
| morning:16 (116) | ap_metal | 4 | 4 | f0006 f0032 f0071 f0072 |
| morning:22 (122) | ap_metal | 3 | 2 | f0072 f0074 |
| noon:20 (220) | ap_metal | 2 | 2 | f0095 f0143 |
| afternoon:20 (320) | ap_metal | 7 | 2 | f0171 f0172 |
| noon:15 (215) | ap_metal | 27 | 1 | f0147 |
| afternoon:2 (302) | ap_plastic | 20 | 1 | f0183 |
| afternoon:5 (305) | at_plastic | 20 | 1 | f0187 |
| afternoon:17 (317) | ap_plastic | 13 | 1 | f0207 |

### (b) answers on no site (listed individually)

| frame | y | x | score | nearest site | dist to nearest site (AT) | frame AT px |
|---|---|---|---|---|---|---|
| f0001 | 68 | 357 | 3.34 | morning:17 | 4.39 | 48.6 |
| f0015 | 229 | 238 | 0.43 | morning:7 | 5.77 | 26.2 |
| f0017 | 463 | 91 | 0.23 | morning:12 | 5.54 | 25.4 |
| f0022 | 170 | 129 | 0.44 | morning:1 | 2.85 | 27.6 |
| f0027 | 469 | 85 | 1.07 | morning:1 | 3.43 | 26.6 |
| f0030 | 105 | 391 | 0.06 | morning:1 | 3.61 | 28.1 |
| f0036 | 388 | 3 | 0.18 | morning:12 | 11.13 | 19.8 |
| f0043 | 30 | 482 | 7.08 | morning:7 | 27.10 | 15.6 |
| f0043 | 37 | 437 | 1.31 | morning:7 | 25.61 | 15.6 |
| f0058 | 263 | 403 | 1.16 | morning:1 | 3.55 | 28.8 |
| f0061 | 382 | 43 | 0.02 | morning:12 | 12.17 | 19.0 |
| f0071 | 360 | 210 | 0.14 | morning:10 | 0.97 | 54.1 |
| f0072 | 215 | 524 | 1.51 | morning:14 | 2.22 | 53.6 |
| f0074 | 451 | 265 | 0.41 | morning:0 | 1.68 | 53.8 |
| f0095 | 242 | 486 | 0.05 | noon:4 | 1.39 | 47.4 |
| f0096 | 244 | 194 | 0.14 | noon:0 | 5.52 | 48.3 |
| f0097 | 117 | 248 | 0.24 | noon:0 | 5.65 | 51.7 |
| f0107 | 325 | 598 | 0.69 | noon:17 | 7.79 | 26.3 |
| f0109 | 34 | 525 | 0.06 | noon:16 | 11.44 | 25.9 |
| f0117 | 209 | 392 | 0.53 | noon:0 | 5.63 | 20.0 |
| f0126 | 320 | 39 | 0.22 | noon:0 | 15.20 | 18.3 |
| f0146 | 421 | 547 | 0.12 | noon:17 | 7.79 | 18.6 |
| f0172 | 429 | 161 | 0.14 | afternoon:13 | 7.94 | 27.2 |
| f0176 | 501 | 447 | 0.36 | afternoon:3 | 15.78 | 26.5 |
| f0196 | 354 | 501 | 1.27 | afternoon:17 | 57.83 | 5.9 |
| f0196 | 299 | 620 | 0.69 | afternoon:17 | 63.95 | 5.9 |
| f0204 | 268 | 228 | 0.75 | afternoon:8 | 2.66 | 18.6 |
| f0207 | 259 | 568 | 0.78 | afternoon:17 | 6.71 | 17.7 |

### (a0) and (c) answers

| frame | category | y | x | score | nearest site | dist (AT) |
|---|---|---|---|---|---|---|
| f0003 | c_unregistered | 511 | 146 | 6.96 |  |  |
| f0003 | c_unregistered | 95 | 392 | 4.29 |  |  |
| f0003 | c_unregistered | 84 | 463 | 1.96 |  |  |
| f0004 | c_unregistered | 76 | 368 | 1.76 |  |  |
| f0004 | c_unregistered | 62 | 442 | 1.03 |  |  |
| f0009 | c_unregistered | 94 | 5 | 4.61 |  |  |
| f0010 | c_unregistered | 101 | 473 | 3.80 |  |  |
| f0010 | c_unregistered | 128 | 90 | 0.00 |  |  |
| f0085 | c_unregistered | 337 | 85 | 0.11 |  |  |
| f0195 | c_unregistered | 372 | 610 | 0.57 |  |  |
| f0216 | c_unregistered | 280 | 425 | 3.85 |  |  |
| f0217 | c_unregistered | 509 | 284 | 5.10 |  |  |

## 3. Misses per physical object

382 missed boxes in total; 358 on a layout site, 24 on boxes without a site (unregistered frame or unmatched box). Cumulative share is of all missed boxes. Full table: `account_ls_LS3_P_objects.tsv`.

| session | site | class | boxes | missed | cum. share | med half-size missed px | med half-size found px |
|---|---|---|---|---|---|---|---|
| morning | morning:9 (109) | at_plastic | 51 | 44 | 0.12 | 12.227 | 15.732 |
| morning | morning:10 (110) | at_metal | 50 | 41 | 0.22 | 8.500 | 16.636 |
| morning | morning:6 (106) | at_plastic | 45 | 38 | 0.32 | 9.493 | 13.248 |
| morning | morning:11 (111) | at_metal | 48 | 34 | 0.41 | 8.746 | 12.995 |
| morning | morning:8 (108) | at_plastic | 51 | 31 | 0.49 | 9.747 | 11.624 |
| noon | noon:15 (215) | ap_metal | 27 | 24 | 0.55 | 5.220 | 7.000 |
| noon | noon:1 (201) | ap_plastic | 39 | 15 | 0.59 | 2.739 | 6.084 |
| morning | morning:12 (112) | ap_plastic | 15 | 12 | 0.63 | 6.678 | 7.246 |
| afternoon | afternoon:14 (314) | ap_plastic | 29 | 12 | 0.66 | 6.622 | 12.757 |
| noon | noon:4 (204) | ap_plastic | 39 | 10 | 0.68 | 4.795 | 7.649 |
| noon | noon:3 (203) | ap_plastic | 39 | 9 | 0.71 | 3.742 | 6.122 |
| morning | morning:5 (105) | at_plastic | 44 | 8 | 0.73 | 6.245 | 10.989 |
| noon | noon:2 (202) | ap_plastic | 30 | 6 | 0.74 | 3.121 | 5.589 |
| afternoon | afternoon:2 (302) | ap_plastic | 20 | 6 | 0.76 | 2.500 | 5.372 |
| afternoon | afternoon:3 (303) | at_plastic | 14 | 6 | 0.77 | 7.932 | 11.747 |
| morning | morning:18 (118) | ap_metal | 9 | 4 | 0.79 | 7.114 | 10.198 |
| noon | noon:0 (200) | ap_metal | 27 | 4 | 0.80 | 2.475 | 5.500 |
| afternoon | afternoon:0 (300) | ap_plastic | 13 | 4 | 0.81 | 4.987 | 5.477 |
| afternoon | afternoon:16 (316) | ap_metal | 13 | 4 | 0.82 | 6.613 | 7.483 |
| noon | noon:17 (217) | at_metal | 30 | 3 | 0.82 | 6.423 | 8.746 |
| afternoon | afternoon:4 (304) | at_plastic | 21 | 3 | 0.83 | 28.496 | 11.476 |
| afternoon | afternoon:8 (308) | ap_metal | 14 | 3 | 0.84 | 4.500 | 5.000 |
| afternoon | afternoon:9 (309) | at_plastic | 28 | 3 | 0.85 | 3.873 | 7.246 |
| afternoon | afternoon:12 (312) | at_plastic | 30 | 3 | 0.86 | 5.745 | 8.660 |
| afternoon | afternoon:20 (320) | ap_metal | 7 | 3 | 0.86 | 3.464 | 5.555 |
| morning | morning:3 (103) | at_plastic | 51 | 2 | 0.87 | 19.355 | 8.500 |
| noon | noon:18 (218) | ap_plastic | 2 | 2 | 0.87 | 3.514 |  |
| noon | noon:20 (220) | ap_metal | 2 | 2 | 0.88 | 1.984 |  |
| afternoon | afternoon:1 (301) | ap_plastic | 11 | 2 | 0.88 | 4.106 | 5.000 |
| afternoon | afternoon:10 (310) | at_plastic | 22 | 2 | 0.89 | 4.123 | 6.925 |
| afternoon | afternoon:11 (311) | at_plastic | 31 | 2 | 0.90 | 4.077 | 8.660 |
| morning | morning:1 (101) | at_plastic | 45 | 1 | 0.90 | 12.000 | 10.085 |
| morning | morning:7 (107) | at_plastic | 45 | 1 | 0.90 | 6.708 | 9.082 |
| morning | morning:14 (114) | at_plastic | 1 | 1 | 0.90 | 7.483 |  |
| morning | morning:15 (115) | at_plastic | 3 | 1 | 0.91 | 4.873 | 9.846 |
| morning | morning:16 (116) | ap_metal | 4 | 1 | 0.91 | 5.500 | 8.646 |
| morning | morning:17 (117) | ap_plastic | 1 | 1 | 0.91 | 8.485 |  |
| morning | morning:19 (119) | at_plastic | 1 | 1 | 0.91 | 8.155 |  |
| morning | morning:20 (120) | at_plastic | 1 | 1 | 0.92 | 6.344 |  |
| morning | morning:23 (123) | at_metal | 1 | 1 | 0.92 | 11.906 |  |
| noon | noon:7 (207) | at_metal | 50 | 1 | 0.92 | 14.230 | 12.460 |
| noon | noon:9 (209) | at_plastic | 42 | 1 | 0.92 | 5.050 | 9.487 |
| noon | noon:13 (213) | at_plastic | 41 | 1 | 0.93 | 5.745 | 10.210 |
| afternoon | afternoon:5 (305) | at_plastic | 20 | 1 | 0.93 | 9.708 | 11.247 |
| afternoon | afternoon:13 (313) | at_plastic | 31 | 1 | 0.93 | 3.873 | 8.722 |
| afternoon | afternoon:15 (315) | at_metal | 32 | 1 | 0.93 | 7.348 | 7.211 |
| afternoon | afternoon:19 (319) | ap_plastic | 1 | 1 | 0.94 | 6.124 |  |
| morning | NO_SITE | - | 23 | 10 | | | |
| noon | NO_SITE | - | 30 | 4 | | | |
| afternoon | NO_SITE | - | 38 | 10 | | | |

Sites with at least one miss: 47 of 66. Sites never missed: 19.

## 4. Distinct physical objects behind each miss cell

| session | class | missed boxes | of which on a site | distinct sites | top site (misses) | top-3 share | boxes without site |
|---|---|---|---|---|---|---|---|
| morning | AP | 21 | 18 | 4 | morning:12 (12) | 0.81 | 3 |
| noon | AP | 76 | 72 | 8 | noon:15 (24) | 0.64 | 4 |
| afternoon | AP | 36 | 31 | 9 | afternoon:14 (6) | 0.44 | 5 |
| all | AP | 133 | 121 | 21 | noon:15 (24) | 0.38 | 12 |
| morning | AT | 212 | 205 | 14 | morning:9 (44) | 0.58 | 7 |
| noon | AT | 6 | 6 | 4 | noon:17 (3) | 0.83 | 0 |
| afternoon | AT | 31 | 26 | 11 | afternoon:14 (6) | 0.39 | 5 |
| all | AT | 249 | 237 | 29 | morning:9 (44) | 0.49 | 12 |

By box class (fine):

| session | box class | missed | distinct sites |
|---|---|---|---|
| morning | ap_metal | 8 | 2 |
| morning | ap_plastic | 13 | 2 |
| morning | at_metal | 76 | 4 |
| morning | at_plastic | 136 | 11 |
| noon | ap_metal | 30 | 3 |
| noon | ap_plastic | 46 | 7 |
| noon | at_metal | 4 | 2 |
| noon | at_plastic | 2 | 2 |
| afternoon | ap_metal | 14 | 3 |
| afternoon | ap_plastic | 22 | 8 |
| afternoon | at_metal | 2 | 1 |
| afternoon | at_plastic | 29 | 11 |
