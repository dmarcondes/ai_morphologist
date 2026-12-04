# Error account vs session layouts: `work/r2/runs/out_VC2/dev.npz`

Threshold: 0.0. Evaluation: work/lib/evalmines.py count(). Layout: work/r2/layout/layouts.pkl (built from the boxes; analysis only). Tolerance for "on a site": 0.5 x frame AT size (layout-predicted).

## 1. Error counts

| | AP missed | AT missed | answers on no box | total |
|---|---|---|---|---|
| morning | 23 | 95 | 30 | 148 |
| noon | 75 | 9 | 12 | 96 |
| afternoon | 34 | 28 | 15 | 77 |
| all | 132 | 132 | 57 | 321 |

## 2. Answers on no box, by layout category

| category | morning | noon | afternoon | all |
|---|---|---|---|---|
| (a) on a site unboxed in this frame, site boxed in >= 5 frames | 10 | 2 | 4 | 16 |
| (a) on a site unboxed in this frame, site boxed in < 5 frames | 9 | 2 | 0 | 11 |
| (a0) near a site that is boxed in this frame (off-box / duplicate) | 1 | 0 | 0 | 1 |
| (b) on no site of the layout | 7 | 8 | 9 | 24 |
| (c) frame not registered | 3 | 0 | 2 | 5 |

In registered frames: 52 answers on no box; 27 of them on a site unboxed in that frame; 28 within 0.5 AT of some site.

### (a) answers on unboxed sites, by site

| site | class | boxed in frames | answers | frames |
|---|---|---|---|---|
| morning:16 (116) | ap_metal | 4 | 7 | f0006 f0021 f0026 f0032 f0058 f0071 f0072 |
| morning:5 (105) | at_plastic | 44 | 5 | f0043 f0066 f0067 f0068 f0070 |
| morning:18 (118) | ap_metal | 9 | 4 | f0020 f0030 f0057 f0059 |
| morning:22 (122) | ap_metal | 3 | 2 | f0072 f0074 |
| noon:20 (220) | ap_metal | 2 | 2 | f0095 f0143 |
| afternoon:20 (320) | ap_metal | 7 | 2 | f0171 f0172 |
| morning:9 (109) | at_plastic | 51 | 1 | f0066 |
| noon:11 (211) | at_plastic | 39 | 1 | f0139 |
| noon:15 (215) | ap_metal | 27 | 1 | f0147 |
| afternoon:5 (305) | at_plastic | 20 | 1 | f0187 |
| afternoon:17 (317) | ap_plastic | 13 | 1 | f0207 |

### (b) answers on no site (listed individually)

| frame | y | x | score | nearest site | dist to nearest site (AT) | frame AT px |
|---|---|---|---|---|---|---|
| f0014 | 211 | 108 | 0.02 | morning:7 | 11.04 | 25.1 |
| f0027 | 469 | 85 | 0.40 | morning:1 | 3.43 | 26.6 |
| f0043 | 30 | 482 | 12.80 | morning:7 | 27.10 | 15.6 |
| f0043 | 37 | 437 | 0.53 | morning:7 | 25.61 | 15.6 |
| f0058 | 262 | 402 | 0.61 | morning:1 | 3.52 | 28.8 |
| f0069 | 388 | 203 | 0.25 | morning:12 | 5.81 | 15.9 |
| f0071 | 511 | 25 | 0.05 | morning:4 | 0.87 | 54.1 |
| f0081 | 275 | 185 | 0.15 | noon:0 | 1.15 | 48.3 |
| f0096 | 244 | 197 | 0.76 | noon:5 | 5.49 | 48.3 |
| f0097 | 117 | 248 | 2.14 | noon:0 | 5.65 | 51.7 |
| f0107 | 325 | 598 | 1.82 | noon:17 | 7.79 | 26.3 |
| f0117 | 209 | 392 | 0.20 | noon:0 | 5.63 | 20.0 |
| f0126 | 270 | 231 | 0.37 | noon:0 | 5.72 | 18.3 |
| f0132 | 264 | 392 | 1.14 | noon:0 | 5.98 | 13.8 |
| f0143 | 302 | 422 | 0.87 | noon:0 | 5.68 | 29.7 |
| f0160 | 231 | 552 | 0.12 | afternoon:17 | 4.00 | 50.0 |
| f0161 | 208 | 525 | 0.06 | afternoon:17 | 4.07 | 48.9 |
| f0162 | 208 | 512 | 1.99 | afternoon:17 | 4.06 | 47.5 |
| f0176 | 501 | 447 | 0.14 | afternoon:3 | 15.78 | 26.5 |
| f0196 | 354 | 501 | 0.65 | afternoon:17 | 57.83 | 5.9 |
| f0196 | 299 | 620 | 0.08 | afternoon:17 | 63.95 | 5.9 |
| f0197 | 122 | 571 | 4.61 | afternoon:17 | 53.20 | 5.8 |
| f0197 | 43 | 550 | 1.26 | afternoon:11 | 48.26 | 5.8 |
| f0213 | 327 | 367 | 0.98 | afternoon:10 | 2.78 | 48.4 |

### (a0) and (c) answers

| frame | category | y | x | score | nearest site | dist (AT) |
|---|---|---|---|---|---|---|
| f0006 | a0_boxed_site | 467 | 483 | 1.80 | morning:22 | 0.249 |
| f0009 | c_unregistered | 94 | 5 | 3.92 |  |  |
| f0009 | c_unregistered | 147 | 14 | 0.05 |  |  |
| f0075 | c_unregistered | 102 | 317 | 1.04 |  |  |
| f0216 | c_unregistered | 280 | 425 | 4.20 |  |  |
| f0217 | c_unregistered | 509 | 286 | 7.05 |  |  |

## 3. Misses per physical object

264 missed boxes in total; 243 on a layout site, 21 on boxes without a site (unregistered frame or unmatched box). Cumulative share is of all missed boxes. Full table: `account_out_VC2_objects.tsv`.

| session | site | class | boxes | missed | cum. share | med half-size missed px | med half-size found px |
|---|---|---|---|---|---|---|---|
| morning | morning:10 (110) | at_metal | 50 | 40 | 0.15 | 8.373 | 14.313 |
| noon | noon:15 (215) | ap_metal | 27 | 26 | 0.25 | 5.244 | 7.000 |
| morning | morning:6 (106) | at_plastic | 45 | 23 | 0.34 | 8.485 | 13.000 |
| noon | noon:1 (201) | ap_plastic | 39 | 15 | 0.39 | 2.739 | 6.084 |
| morning | morning:12 (112) | ap_plastic | 15 | 13 | 0.44 | 6.837 | 7.848 |
| morning | morning:9 (109) | at_plastic | 51 | 11 | 0.48 | 8.246 | 12.869 |
| morning | morning:11 (111) | at_metal | 48 | 11 | 0.53 | 6.982 | 10.954 |
| noon | noon:4 (204) | ap_plastic | 39 | 9 | 0.56 | 4.690 | 7.447 |
| noon | noon:3 (203) | ap_plastic | 39 | 8 | 0.59 | 3.621 | 6.000 |
| afternoon | afternoon:14 (314) | ap_plastic | 29 | 8 | 0.62 | 5.872 | 12.757 |
| noon | noon:2 (202) | ap_plastic | 30 | 6 | 0.64 | 3.121 | 5.589 |
| afternoon | afternoon:2 (302) | ap_plastic | 20 | 6 | 0.67 | 2.500 | 5.372 |
| morning | morning:18 (118) | ap_metal | 9 | 4 | 0.68 | 7.114 | 10.198 |
| noon | noon:17 (217) | at_metal | 30 | 4 | 0.70 | 6.334 | 8.983 |
| afternoon | afternoon:9 (309) | at_plastic | 28 | 4 | 0.71 | 3.921 | 7.623 |
| noon | noon:9 (209) | at_plastic | 42 | 3 | 0.72 | 7.937 | 9.487 |
| afternoon | afternoon:0 (300) | ap_plastic | 13 | 3 | 0.73 | 4.975 | 5.239 |
| afternoon | afternoon:8 (308) | ap_metal | 14 | 3 | 0.75 | 4.743 | 5.000 |
| afternoon | afternoon:12 (312) | at_plastic | 30 | 3 | 0.76 | 5.745 | 8.660 |
| afternoon | afternoon:15 (315) | at_metal | 32 | 3 | 0.77 | 3.000 | 7.246 |
| afternoon | afternoon:20 (320) | ap_metal | 7 | 3 | 0.78 | 3.464 | 5.555 |
| morning | morning:5 (105) | at_plastic | 44 | 2 | 0.79 | 6.995 | 10.601 |
| morning | morning:8 (108) | at_plastic | 51 | 2 | 0.80 | 8.580 | 10.223 |
| noon | noon:0 (200) | ap_metal | 27 | 2 | 0.80 | 2.750 | 5.500 |
| noon | noon:18 (218) | ap_plastic | 2 | 2 | 0.81 | 3.514 |  |
| noon | noon:20 (220) | ap_metal | 2 | 2 | 0.82 | 1.984 |  |
| afternoon | afternoon:1 (301) | ap_plastic | 11 | 2 | 0.83 | 4.106 | 5.000 |
| afternoon | afternoon:3 (303) | at_plastic | 14 | 2 | 0.83 | 8.601 | 10.986 |
| afternoon | afternoon:4 (304) | at_plastic | 21 | 2 | 0.84 | 17.620 | 14.697 |
| afternoon | afternoon:5 (305) | at_plastic | 20 | 2 | 0.85 | 7.726 | 11.737 |
| afternoon | afternoon:10 (310) | at_plastic | 22 | 2 | 0.86 | 4.123 | 6.925 |
| afternoon | afternoon:11 (311) | at_plastic | 31 | 2 | 0.86 | 4.077 | 8.660 |
| afternoon | afternoon:13 (313) | at_plastic | 31 | 2 | 0.87 | 4.282 | 8.944 |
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
| afternoon | afternoon:16 (316) | ap_metal | 13 | 1 | 0.91 | 6.481 | 7.114 |
| afternoon | afternoon:18 (318) | ap_plastic | 1 | 1 | 0.92 | 4.743 |  |
| afternoon | afternoon:19 (319) | ap_plastic | 1 | 1 | 0.92 | 6.124 |  |
| morning | NO_SITE | - | 23 | 4 | | | |
| noon | NO_SITE | - | 30 | 5 | | | |
| afternoon | NO_SITE | - | 38 | 12 | | | |

Sites with at least one miss: 46 of 66. Sites never missed: 20.

## 4. Distinct physical objects behind each miss cell

| session | class | missed boxes | of which on a site | distinct sites | top site (misses) | top-3 share | boxes without site |
|---|---|---|---|---|---|---|---|
| morning | AP | 23 | 20 | 5 | morning:12 (13) | 0.78 | 3 |
| noon | AP | 75 | 70 | 8 | noon:15 (26) | 0.67 | 5 |
| afternoon | AP | 34 | 27 | 10 | afternoon:14 (6) | 0.44 | 7 |
| all | AP | 132 | 117 | 23 | noon:15 (26) | 0.41 | 15 |
| morning | AT | 95 | 94 | 12 | morning:10 (40) | 0.78 | 1 |
| noon | AT | 9 | 9 | 4 | noon:17 (4) | 0.89 | 0 |
| afternoon | AT | 28 | 23 | 10 | afternoon:9 (4) | 0.36 | 5 |
| all | AT | 132 | 126 | 26 | morning:10 (40) | 0.56 | 6 |

By box class (fine):

| session | box class | missed | distinct sites |
|---|---|---|---|
| morning | ap_metal | 9 | 3 |
| morning | ap_plastic | 14 | 2 |
| morning | at_metal | 52 | 4 |
| morning | at_plastic | 43 | 9 |
| noon | ap_metal | 31 | 3 |
| noon | ap_plastic | 44 | 6 |
| noon | at_metal | 4 | 1 |
| noon | at_plastic | 5 | 3 |
| afternoon | ap_metal | 12 | 2 |
| afternoon | ap_plastic | 22 | 9 |
| afternoon | at_metal | 1 | 1 |
| afternoon | at_plastic | 27 | 10 |
