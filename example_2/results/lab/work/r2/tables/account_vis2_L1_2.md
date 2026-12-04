# Error account vs session layouts: `work/r2/runs/vis2_L1_2/dev.npz`

Threshold: 0.0. Evaluation: work/lib/evalmines.py count(). Layout: work/r2/layout/layouts.pkl (built from the boxes; analysis only). Tolerance for "on a site": 0.5 x frame AT size (layout-predicted).

## 1. Error counts

| | AP missed | AT missed | answers on no box | total |
|---|---|---|---|---|
| morning | 28 | 110 | 19 | 157 |
| noon | 156 | 52 | 7 | 215 |
| afternoon | 73 | 75 | 23 | 171 |
| all | 257 | 237 | 49 | 543 |

## 2. Answers on no box, by layout category

| category | morning | noon | afternoon | all |
|---|---|---|---|---|
| (a) on a site unboxed in this frame, site boxed in >= 5 frames | 5 | 1 | 5 | 11 |
| (a) on a site unboxed in this frame, site boxed in < 5 frames | 6 | 3 | 0 | 9 |
| (a0) near a site that is boxed in this frame (off-box / duplicate) | 2 | 0 | 0 | 2 |
| (b) on no site of the layout | 6 | 2 | 12 | 20 |
| (c) frame not registered | 0 | 1 | 6 | 7 |

In registered frames: 42 answers on no box; 20 of them on a site unboxed in that frame; 22 within 0.5 AT of some site.

### (a) answers on unboxed sites, by site

| site | class | boxed in frames | answers | frames |
|---|---|---|---|---|
| morning:5 (105) | at_plastic | 44 | 4 | f0066 f0067 f0068 f0070 |
| morning:16 (116) | ap_metal | 4 | 4 | f0006 f0058 f0071 f0072 |
| noon:20 (220) | ap_metal | 2 | 3 | f0113 f0116 f0143 |
| afternoon:20 (320) | ap_metal | 7 | 3 | f0171 f0174 f0206 |
| morning:22 (122) | ap_metal | 3 | 2 | f0072 f0074 |
| morning:9 (109) | at_plastic | 51 | 1 | f0066 |
| noon:15 (215) | ap_metal | 27 | 1 | f0076 |
| afternoon:1 (301) | ap_plastic | 11 | 1 | f0208 |
| afternoon:16 (316) | ap_metal | 13 | 1 | f0207 |

### (b) answers on no site (listed individually)

| frame | y | x | score | nearest site | dist to nearest site (AT) | frame AT px |
|---|---|---|---|---|---|---|
| f0027 | 119 | 103 | 0.19 | morning:14 | 2.09 | 26.6 |
| f0043 | 25 | 477 | 4.10 | morning:7 | 27.27 | 15.6 |
| f0055 | 57 | 304 | 2.10 | morning:11 | 2.83 | 12.5 |
| f0068 | 284 | 148 | 0.62 | morning:4 | 0.63 | 15.5 |
| f0069 | 388 | 203 | 2.29 | morning:12 | 5.81 | 15.9 |
| f0071 | 259 | 559 | 0.26 | morning:18 | 4.51 | 54.1 |
| f0106 | 386 | 463 | 2.47 | noon:17 | 0.98 | 28.0 |
| f0115 | 223 | 270 | 0.98 | noon:4 | 1.16 | 30.1 |
| f0160 | 240 | 558 | 1.21 | afternoon:17 | 4.01 | 50.0 |
| f0161 | 208 | 525 | 0.68 | afternoon:17 | 4.07 | 48.9 |
| f0162 | 208 | 512 | 2.63 | afternoon:17 | 4.06 | 47.5 |
| f0183 | 5 | 253 | 0.74 | afternoon:9 | 6.38 | 11.2 |
| f0185 | 312 | 317 | 0.21 | afternoon:13 | 11.68 | 11.1 |
| f0185 | 272 | 269 | 0.14 | afternoon:13 | 9.88 | 11.1 |
| f0193 | 48 | 638 | 1.50 | afternoon:11 | 45.89 | 6.7 |
| f0197 | 122 | 571 | 4.55 | afternoon:17 | 53.20 | 5.8 |
| f0197 | 46 | 545 | 1.38 | afternoon:11 | 47.42 | 5.8 |
| f0206 | 498 | 62 | 0.77 | afternoon:13 | 14.10 | 17.6 |
| f0213 | 327 | 367 | 1.28 | afternoon:10 | 2.78 | 48.4 |
| f0213 | 15 | 585 | 0.25 | afternoon:1 | 2.59 | 48.4 |

### (a0) and (c) answers

| frame | category | y | x | score | nearest site | dist (AT) |
|---|---|---|---|---|---|---|
| f0066 | a0_boxed_site | 281 | 238 | 1.97 | morning:4 | 0.467 |
| f0069 | a0_boxed_site | 452 | 324 | 1.48 | morning:4 | 0.496 |
| f0098 | c_unregistered | 197 | 321 | 0.10 |  |  |
| f0164 | c_unregistered | 132 | 191 | 0.30 |  |  |
| f0178 | c_unregistered | 258 | 37 | 2.72 |  |  |
| f0178 | c_unregistered | 301 | 501 | 0.94 |  |  |
| f0195 | c_unregistered | 394 | 612 | 0.44 |  |  |
| f0216 | c_unregistered | 280 | 425 | 0.58 |  |  |
| f0217 | c_unregistered | 510 | 283 | 3.28 |  |  |

## 3. Misses per physical object

494 missed boxes in total; 462 on a layout site, 32 on boxes without a site (unregistered frame or unmatched box). Cumulative share is of all missed boxes. Full table: `account_vis2_L1_2_objects.tsv`.

| session | site | class | boxes | missed | cum. share | med half-size missed px | med half-size found px |
|---|---|---|---|---|---|---|---|
| noon | noon:4 (204) | ap_plastic | 39 | 39 | 0.08 | 6.928 |  |
| noon | noon:1 (201) | ap_plastic | 39 | 38 | 0.16 | 4.315 | 5.244 |
| morning | morning:10 (110) | at_metal | 50 | 34 | 0.22 | 8.123 | 12.000 |
| noon | noon:15 (215) | ap_metal | 27 | 24 | 0.27 | 5.220 | 7.211 |
| noon | noon:9 (209) | at_plastic | 42 | 21 | 0.32 | 7.937 | 15.700 |
| noon | noon:3 (203) | ap_plastic | 39 | 18 | 0.35 | 4.092 | 7.246 |
| morning | morning:11 (111) | at_metal | 48 | 17 | 0.39 | 7.984 | 12.247 |
| noon | noon:2 (202) | ap_plastic | 30 | 17 | 0.42 | 4.690 | 4.690 |
| morning | morning:12 (112) | ap_plastic | 15 | 15 | 0.45 | 7.211 |  |
| morning | morning:7 (107) | at_plastic | 45 | 14 | 0.48 | 7.211 | 10.247 |
| afternoon | afternoon:4 (304) | at_plastic | 21 | 14 | 0.51 | 10.560 | 17.000 |
| morning | morning:6 (106) | at_plastic | 45 | 13 | 0.53 | 7.714 | 12.237 |
| noon | noon:16 (216) | at_plastic | 30 | 13 | 0.56 | 9.747 | 12.500 |
| afternoon | afternoon:17 (317) | ap_plastic | 13 | 13 | 0.59 | 6.423 |  |
| afternoon | afternoon:1 (301) | ap_plastic | 11 | 11 | 0.61 | 4.743 |  |
| afternoon | afternoon:13 (313) | at_plastic | 31 | 10 | 0.63 | 5.701 | 13.248 |
| morning | morning:4 (104) | at_plastic | 46 | 9 | 0.65 | 5.979 | 8.660 |
| afternoon | afternoon:8 (308) | ap_metal | 14 | 9 | 0.67 | 5.000 | 4.690 |
| afternoon | afternoon:9 (309) | at_plastic | 28 | 9 | 0.68 | 5.477 | 8.500 |
| afternoon | afternoon:15 (315) | at_metal | 32 | 9 | 0.70 | 4.743 | 9.000 |
| afternoon | afternoon:0 (300) | ap_plastic | 13 | 8 | 0.72 | 5.226 | 5.000 |
| afternoon | afternoon:3 (303) | at_plastic | 14 | 8 | 0.73 | 8.866 | 11.987 |
| afternoon | afternoon:14 (314) | ap_plastic | 29 | 7 | 0.75 | 6.245 | 12.752 |
| morning | morning:8 (108) | at_plastic | 51 | 6 | 0.76 | 8.077 | 10.223 |
| morning | morning:9 (109) | at_plastic | 51 | 6 | 0.77 | 6.750 | 12.748 |
| noon | noon:0 (200) | ap_metal | 27 | 6 | 0.79 | 2.750 | 6.245 |
| noon | noon:14 (214) | at_plastic | 36 | 6 | 0.80 | 10.105 | 13.728 |
| afternoon | afternoon:6 (306) | at_plastic | 20 | 6 | 0.81 | 4.493 | 9.367 |
| afternoon | afternoon:20 (320) | ap_metal | 7 | 6 | 0.82 | 5.302 | 5.701 |
| morning | morning:18 (118) | ap_metal | 9 | 5 | 0.83 | 6.745 | 10.723 |
| noon | noon:17 (217) | at_metal | 30 | 5 | 0.84 | 6.708 | 9.220 |
| afternoon | afternoon:11 (311) | at_plastic | 31 | 4 | 0.85 | 4.345 | 9.747 |
| morning | morning:3 (103) | at_plastic | 51 | 3 | 0.86 | 5.916 | 8.718 |
| morning | morning:5 (105) | at_plastic | 44 | 3 | 0.86 | 6.245 | 10.954 |
| afternoon | afternoon:2 (302) | ap_plastic | 20 | 3 | 0.87 | 2.500 | 5.196 |
| afternoon | afternoon:5 (305) | at_plastic | 20 | 3 | 0.87 | 6.500 | 12.227 |
| afternoon | afternoon:10 (310) | at_plastic | 22 | 3 | 0.88 | 4.183 | 7.141 |
| afternoon | afternoon:16 (316) | ap_metal | 13 | 3 | 0.89 | 6.481 | 8.365 |
| noon | noon:10 (210) | at_plastic | 41 | 2 | 0.89 | 5.647 | 9.165 |
| noon | noon:18 (218) | ap_plastic | 2 | 2 | 0.89 | 3.514 |  |
| noon | noon:20 (220) | ap_metal | 2 | 2 | 0.90 | 1.984 |  |
| afternoon | afternoon:12 (312) | at_plastic | 30 | 2 | 0.90 | 5.372 | 8.573 |
| morning | morning:14 (114) | at_plastic | 1 | 1 | 0.90 | 7.483 |  |
| morning | morning:15 (115) | at_plastic | 3 | 1 | 0.91 | 4.873 | 9.846 |
| morning | morning:16 (116) | ap_metal | 4 | 1 | 0.91 | 5.500 | 8.646 |
| morning | morning:17 (117) | ap_plastic | 1 | 1 | 0.91 | 8.485 |  |
| morning | morning:19 (119) | at_plastic | 1 | 1 | 0.91 | 8.155 |  |
| morning | morning:20 (120) | at_plastic | 1 | 1 | 0.91 | 6.344 |  |
| morning | morning:21 (121) | ap_metal | 6 | 1 | 0.92 | 8.216 | 8.367 |
| morning | morning:22 (122) | ap_metal | 3 | 1 | 0.92 | 8.485 | 9.169 |
| morning | morning:23 (123) | at_metal | 1 | 1 | 0.92 | 11.906 |  |
| noon | noon:7 (207) | at_metal | 50 | 1 | 0.92 | 14.832 | 12.460 |
| noon | noon:8 (208) | at_plastic | 47 | 1 | 0.93 | 13.200 | 12.476 |
| noon | noon:11 (211) | at_plastic | 39 | 1 | 0.93 | 6.481 | 8.623 |
| noon | noon:13 (213) | at_plastic | 41 | 1 | 0.93 | 5.745 | 10.210 |
| afternoon | afternoon:7 (307) | at_plastic | 22 | 1 | 0.93 | 4.472 | 7.483 |
| afternoon | afternoon:18 (318) | ap_plastic | 1 | 1 | 0.93 | 4.743 |  |
| afternoon | afternoon:19 (319) | ap_plastic | 1 | 1 | 0.94 | 6.124 |  |
| morning | NO_SITE | - | 23 | 4 | | | |
| noon | NO_SITE | - | 30 | 11 | | | |
| afternoon | NO_SITE | - | 38 | 17 | | | |

Sites with at least one miss: 58 of 66. Sites never missed: 8.

## 4. Distinct physical objects behind each miss cell

| session | class | missed boxes | of which on a site | distinct sites | top site (misses) | top-3 share | boxes without site |
|---|---|---|---|---|---|---|---|
| morning | AP | 28 | 25 | 7 | morning:12 (15) | 0.75 | 3 |
| noon | AP | 156 | 146 | 8 | noon:4 (39) | 0.65 | 10 |
| afternoon | AP | 73 | 63 | 12 | afternoon:17 (13) | 0.44 | 10 |
| all | AP | 257 | 234 | 27 | noon:4 (39) | 0.39 | 23 |
| morning | AT | 110 | 109 | 14 | morning:10 (34) | 0.59 | 1 |
| noon | AT | 52 | 51 | 9 | noon:9 (21) | 0.77 | 1 |
| afternoon | AT | 75 | 68 | 13 | afternoon:4 (14) | 0.44 | 7 |
| all | AT | 237 | 228 | 36 | morning:10 (34) | 0.30 | 9 |

By box class (fine):

| session | box class | missed | distinct sites |
|---|---|---|---|
| morning | ap_metal | 11 | 4 |
| morning | ap_plastic | 17 | 3 |
| morning | at_metal | 52 | 4 |
| morning | at_plastic | 58 | 11 |
| noon | ap_metal | 32 | 3 |
| noon | ap_plastic | 124 | 7 |
| noon | at_metal | 5 | 1 |
| noon | at_plastic | 47 | 8 |
| afternoon | ap_metal | 24 | 6 |
| afternoon | ap_plastic | 49 | 11 |
| afternoon | at_metal | 1 | 1 |
| afternoon | at_plastic | 74 | 12 |
