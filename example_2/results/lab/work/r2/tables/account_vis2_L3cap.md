# Error account vs session layouts: `work/r2/runs/vis2_L3cap/dev.npz`

Threshold: 0.0. Evaluation: work/lib/evalmines.py count(). Layout: work/r2/layout/layouts.pkl (built from the boxes; analysis only). Tolerance for "on a site": 0.5 x frame AT size (layout-predicted).

## 1. Error counts

| | AP missed | AT missed | answers on no box | total |
|---|---|---|---|---|
| morning | 24 | 92 | 28 | 144 |
| noon | 69 | 6 | 10 | 85 |
| afternoon | 25 | 25 | 23 | 73 |
| all | 118 | 123 | 61 | 302 |

## 2. Answers on no box, by layout category

| category | morning | noon | afternoon | all |
|---|---|---|---|---|
| (a) on a site unboxed in this frame, site boxed in >= 5 frames | 10 | 1 | 9 | 20 |
| (a) on a site unboxed in this frame, site boxed in < 5 frames | 9 | 3 | 2 | 14 |
| (a0) near a site that is boxed in this frame (off-box / duplicate) | 0 | 0 | 0 | 0 |
| (b) on no site of the layout | 7 | 6 | 10 | 23 |
| (c) frame not registered | 2 | 0 | 2 | 4 |

In registered frames: 57 answers on no box; 34 of them on a site unboxed in that frame; 34 within 0.5 AT of some site.

### (a) answers on unboxed sites, by site

| site | class | boxed in frames | answers | frames |
|---|---|---|---|---|
| morning:16 (116) | ap_metal | 4 | 7 | f0006 f0021 f0026 f0032 f0058 f0071 f0072 |
| morning:5 (105) | at_plastic | 44 | 5 | f0043 f0066 f0067 f0068 f0070 |
| morning:18 (118) | ap_metal | 9 | 3 | f0030 f0057 f0059 |
| noon:20 (220) | ap_metal | 2 | 3 | f0095 f0113 f0143 |
| afternoon:16 (316) | ap_metal | 13 | 3 | f0207 f0209 f0211 |
| afternoon:20 (320) | ap_metal | 7 | 3 | f0171 f0172 f0179 |
| morning:22 (122) | ap_metal | 3 | 2 | f0072 f0074 |
| morning:9 (109) | at_plastic | 51 | 1 | f0066 |
| morning:21 (121) | ap_metal | 6 | 1 | f0021 |
| noon:15 (215) | ap_metal | 27 | 1 | f0147 |
| afternoon:1 (301) | ap_plastic | 11 | 1 | f0209 |
| afternoon:2 (302) | ap_plastic | 20 | 1 | f0183 |
| afternoon:5 (305) | at_plastic | 20 | 1 | f0187 |
| afternoon:18 (318) | ap_plastic | 1 | 1 | f0202 |
| afternoon:19 (319) | ap_plastic | 1 | 1 | f0202 |

### (b) answers on no site (listed individually)

| frame | y | x | score | nearest site | dist to nearest site (AT) | frame AT px |
|---|---|---|---|---|---|---|
| f0027 | 469 | 85 | 0.69 | morning:1 | 3.43 | 26.6 |
| f0033 | 445 | 198 | 0.30 | morning:12 | 5.76 | 19.0 |
| f0043 | 27 | 485 | 11.76 | morning:7 | 27.36 | 15.6 |
| f0043 | 37 | 437 | 1.06 | morning:7 | 25.61 | 15.6 |
| f0045 | 260 | 40 | 0.58 | morning:12 | 8.27 | 15.6 |
| f0058 | 262 | 402 | 0.32 | morning:1 | 3.52 | 28.8 |
| f0069 | 388 | 203 | 0.84 | morning:12 | 5.81 | 15.9 |
| f0081 | 276 | 181 | 0.48 | noon:0 | 1.22 | 48.3 |
| f0096 | 244 | 197 | 0.41 | noon:5 | 5.49 | 48.3 |
| f0097 | 117 | 248 | 2.56 | noon:0 | 5.65 | 51.7 |
| f0107 | 323 | 595 | 1.57 | noon:17 | 7.68 | 26.3 |
| f0143 | 284 | 425 | 0.07 | noon:5 | 5.48 | 29.7 |
| f0157 | 343 | 191 | 0.23 | noon:0 | 1.39 | 46.4 |
| f0161 | 208 | 525 | 0.25 | afternoon:17 | 4.07 | 48.9 |
| f0162 | 208 | 512 | 2.19 | afternoon:17 | 4.06 | 47.5 |
| f0172 | 429 | 161 | 0.13 | afternoon:13 | 7.94 | 27.2 |
| f0176 | 501 | 447 | 0.32 | afternoon:3 | 15.78 | 26.5 |
| f0193 | 42 | 634 | 0.85 | afternoon:11 | 45.23 | 6.7 |
| f0196 | 354 | 501 | 0.55 | afternoon:17 | 57.83 | 5.9 |
| f0197 | 122 | 571 | 4.48 | afternoon:17 | 53.20 | 5.8 |
| f0197 | 31 | 547 | 0.87 | afternoon:11 | 47.71 | 5.8 |
| f0202 | 309 | 470 | 0.91 | afternoon:18 | 0.89 | 26.6 |
| f0213 | 327 | 367 | 1.09 | afternoon:10 | 2.78 | 48.4 |

### (a0) and (c) answers

| frame | category | y | x | score | nearest site | dist (AT) |
|---|---|---|---|---|---|---|
| f0009 | c_unregistered | 94 | 5 | 3.76 |  |  |
| f0075 | c_unregistered | 102 | 317 | 1.27 |  |  |
| f0216 | c_unregistered | 280 | 425 | 4.40 |  |  |
| f0217 | c_unregistered | 509 | 286 | 7.25 |  |  |

## 3. Misses per physical object

241 missed boxes in total; 223 on a layout site, 18 on boxes without a site (unregistered frame or unmatched box). Cumulative share is of all missed boxes. Full table: `account_vis2_L3cap_objects.tsv`.

| session | site | class | boxes | missed | cum. share | med half-size missed px | med half-size found px |
|---|---|---|---|---|---|---|---|
| morning | morning:10 (110) | at_metal | 50 | 39 | 0.16 | 8.246 | 11.990 |
| noon | noon:15 (215) | ap_metal | 27 | 25 | 0.27 | 5.244 | 4.250 |
| morning | morning:6 (106) | at_plastic | 45 | 22 | 0.36 | 8.366 | 12.990 |
| noon | noon:1 (201) | ap_plastic | 39 | 15 | 0.42 | 2.739 | 6.084 |
| morning | morning:12 (112) | ap_plastic | 15 | 14 | 0.48 | 7.042 | 7.211 |
| morning | morning:11 (111) | at_metal | 48 | 11 | 0.52 | 6.982 | 10.954 |
| morning | morning:9 (109) | at_plastic | 51 | 9 | 0.56 | 7.746 | 13.110 |
| afternoon | afternoon:14 (314) | ap_plastic | 29 | 8 | 0.59 | 5.872 | 12.757 |
| noon | noon:4 (204) | ap_plastic | 39 | 7 | 0.62 | 4.690 | 7.228 |
| noon | noon:3 (203) | ap_plastic | 39 | 6 | 0.65 | 3.370 | 6.000 |
| morning | morning:18 (118) | ap_metal | 9 | 4 | 0.66 | 7.114 | 10.198 |
| noon | noon:0 (200) | ap_metal | 27 | 4 | 0.68 | 2.475 | 5.500 |
| afternoon | afternoon:2 (302) | ap_plastic | 20 | 4 | 0.70 | 2.500 | 5.220 |
| afternoon | afternoon:9 (309) | at_plastic | 28 | 4 | 0.71 | 3.921 | 7.623 |
| afternoon | afternoon:15 (315) | at_metal | 32 | 4 | 0.73 | 4.250 | 7.865 |
| afternoon | afternoon:20 (320) | ap_metal | 7 | 4 | 0.75 | 4.330 | 5.701 |
| morning | morning:8 (108) | at_plastic | 51 | 3 | 0.76 | 8.216 | 10.223 |
| noon | noon:2 (202) | ap_plastic | 30 | 3 | 0.77 | 2.500 | 4.743 |
| noon | noon:17 (217) | at_metal | 30 | 3 | 0.78 | 6.245 | 8.746 |
| noon | noon:9 (209) | at_plastic | 42 | 2 | 0.79 | 6.494 | 9.487 |
| noon | noon:18 (218) | ap_plastic | 2 | 2 | 0.80 | 3.514 |  |
| noon | noon:20 (220) | ap_metal | 2 | 2 | 0.81 | 1.984 |  |
| afternoon | afternoon:0 (300) | ap_plastic | 13 | 2 | 0.82 | 4.949 | 5.477 |
| afternoon | afternoon:3 (303) | at_plastic | 14 | 2 | 0.83 | 8.601 | 10.986 |
| afternoon | afternoon:10 (310) | at_plastic | 22 | 2 | 0.83 | 4.123 | 6.925 |
| afternoon | afternoon:11 (311) | at_plastic | 31 | 2 | 0.84 | 4.077 | 8.660 |
| afternoon | afternoon:12 (312) | at_plastic | 30 | 2 | 0.85 | 5.372 | 8.573 |
| afternoon | afternoon:13 (313) | at_plastic | 31 | 2 | 0.86 | 4.282 | 8.944 |
| morning | morning:4 (104) | at_plastic | 46 | 1 | 0.86 | 6.982 | 8.367 |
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
| afternoon | afternoon:1 (301) | ap_plastic | 11 | 1 | 0.91 | 3.969 | 4.872 |
| afternoon | afternoon:4 (304) | at_plastic | 21 | 1 | 0.91 | 7.211 | 14.964 |
| afternoon | afternoon:5 (305) | at_plastic | 20 | 1 | 0.92 | 9.708 | 11.247 |
| afternoon | afternoon:16 (316) | ap_metal | 13 | 1 | 0.92 | 6.481 | 7.114 |
| afternoon | afternoon:19 (319) | ap_plastic | 1 | 1 | 0.93 | 6.124 |  |
| morning | NO_SITE | - | 23 | 4 | | | |
| noon | NO_SITE | - | 30 | 5 | | | |
| afternoon | NO_SITE | - | 38 | 9 | | | |

Sites with at least one miss: 44 of 66. Sites never missed: 22.

## 4. Distinct physical objects behind each miss cell

| session | class | missed boxes | of which on a site | distinct sites | top site (misses) | top-3 share | boxes without site |
|---|---|---|---|---|---|---|---|
| morning | AP | 24 | 21 | 5 | morning:12 (14) | 0.79 | 3 |
| noon | AP | 69 | 64 | 8 | noon:15 (25) | 0.68 | 5 |
| afternoon | AP | 25 | 19 | 7 | afternoon:14 (6) | 0.56 | 6 |
| all | AP | 118 | 104 | 20 | noon:15 (25) | 0.46 | 14 |
| morning | AT | 92 | 91 | 13 | morning:10 (39) | 0.78 | 1 |
| noon | AT | 6 | 6 | 3 | noon:17 (3) | 1.00 | 0 |
| afternoon | AT | 25 | 22 | 10 | afternoon:15 (4) | 0.40 | 3 |
| all | AT | 123 | 119 | 26 | morning:10 (39) | 0.59 | 4 |

By box class (fine):

| session | box class | missed | distinct sites |
|---|---|---|---|
| morning | ap_metal | 9 | 3 |
| morning | ap_plastic | 15 | 2 |
| morning | at_metal | 51 | 4 |
| morning | at_plastic | 41 | 10 |
| noon | ap_metal | 31 | 3 |
| noon | ap_plastic | 38 | 7 |
| noon | at_metal | 3 | 1 |
| noon | at_plastic | 3 | 2 |
| afternoon | ap_metal | 12 | 2 |
| afternoon | ap_plastic | 13 | 6 |
| afternoon | at_metal | 1 | 1 |
| afternoon | at_plastic | 24 | 10 |
