# Error account vs session layouts: `work/r2/runs/out_C/dev.npz`

Threshold: 0.0. Evaluation: work/lib/evalmines.py count(). Layout: work/r2/layout/layouts.pkl (built from the boxes; analysis only). Tolerance for "on a site": 0.5 x frame AT size (layout-predicted).

## 1. Error counts

| | AP missed | AT missed | answers on no box | total |
|---|---|---|---|---|
| morning | 28 | 129 | 19 | 176 |
| noon | 76 | 39 | 9 | 124 |
| afternoon | 52 | 51 | 13 | 116 |
| all | 156 | 219 | 41 | 416 |

## 2. Answers on no box, by layout category

| category | morning | noon | afternoon | all |
|---|---|---|---|---|
| (a) on a site unboxed in this frame, site boxed in >= 5 frames | 5 | 2 | 1 | 8 |
| (a) on a site unboxed in this frame, site boxed in < 5 frames | 9 | 1 | 1 | 11 |
| (a0) near a site that is boxed in this frame (off-box / duplicate) | 0 | 0 | 0 | 0 |
| (b) on no site of the layout | 4 | 4 | 9 | 17 |
| (c) frame not registered | 1 | 2 | 2 | 5 |

In registered frames: 36 answers on no box; 19 of them on a site unboxed in that frame; 19 within 0.5 AT of some site.

### (a) answers on unboxed sites, by site

| site | class | boxed in frames | answers | frames |
|---|---|---|---|---|
| morning:16 (116) | ap_metal | 4 | 7 | f0006 f0021 f0026 f0032 f0058 f0071 f0072 |
| morning:5 (105) | at_plastic | 44 | 4 | f0066 f0067 f0068 f0070 |
| morning:22 (122) | ap_metal | 3 | 2 | f0072 f0074 |
| morning:9 (109) | at_plastic | 51 | 1 | f0066 |
| noon:9 (209) | at_plastic | 42 | 1 | f0126 |
| noon:11 (211) | at_plastic | 39 | 1 | f0139 |
| noon:20 (220) | ap_metal | 2 | 1 | f0114 |
| afternoon:19 (319) | ap_plastic | 1 | 1 | f0179 |
| afternoon:20 (320) | ap_metal | 7 | 1 | f0171 |

### (b) answers on no site (listed individually)

| frame | y | x | score | nearest site | dist to nearest site (AT) | frame AT px |
|---|---|---|---|---|---|---|
| f0026 | 212 | 506 | 0.50 | morning:14 | 7.20 | 26.4 |
| f0043 | 30 | 482 | 8.08 | morning:7 | 27.10 | 15.6 |
| f0069 | 388 | 203 | 0.48 | morning:12 | 5.81 | 15.9 |
| f0071 | 511 | 25 | 1.25 | morning:4 | 0.87 | 54.1 |
| f0117 | 209 | 392 | 0.77 | noon:0 | 5.63 | 20.0 |
| f0125 | 219 | 163 | 0.29 | noon:0 | 5.40 | 18.5 |
| f0126 | 270 | 231 | 1.42 | noon:0 | 5.72 | 18.3 |
| f0132 | 264 | 392 | 1.88 | noon:0 | 5.98 | 13.8 |
| f0160 | 231 | 552 | 0.56 | afternoon:17 | 4.00 | 50.0 |
| f0161 | 208 | 525 | 1.56 | afternoon:17 | 4.07 | 48.9 |
| f0162 | 208 | 512 | 2.59 | afternoon:17 | 4.06 | 47.5 |
| f0171 | 451 | 339 | 0.25 | afternoon:13 | 7.61 | 29.0 |
| f0176 | 501 | 447 | 0.24 | afternoon:3 | 15.78 | 26.5 |
| f0197 | 122 | 571 | 5.02 | afternoon:17 | 53.20 | 5.8 |
| f0197 | 46 | 545 | 1.84 | afternoon:11 | 47.42 | 5.8 |
| f0213 | 15 | 585 | 0.50 | afternoon:1 | 2.59 | 48.4 |
| f0213 | 327 | 367 | 0.08 | afternoon:10 | 2.78 | 48.4 |

### (a0) and (c) answers

| frame | category | y | x | score | nearest site | dist (AT) |
|---|---|---|---|---|---|---|
| f0075 | c_unregistered | 102 | 317 | 0.08 |  |  |
| f0098 | c_unregistered | 186 | 317 | 0.09 |  |  |
| f0128 | c_unregistered | 436 | 531 | 0.25 |  |  |
| f0216 | c_unregistered | 280 | 425 | 3.52 |  |  |
| f0217 | c_unregistered | 509 | 286 | 6.14 |  |  |

## 3. Misses per physical object

375 missed boxes in total; 353 on a layout site, 22 on boxes without a site (unregistered frame or unmatched box). Cumulative share is of all missed boxes. Full table: `account_out_C_objects.tsv`.

| session | site | class | boxes | missed | cum. share | med half-size missed px | med half-size found px |
|---|---|---|---|---|---|---|---|
| morning | morning:10 (110) | at_metal | 50 | 45 | 0.12 | 8.718 | 17.471 |
| morning | morning:6 (106) | at_plastic | 45 | 30 | 0.20 | 8.983 | 13.000 |
| noon | noon:15 (215) | ap_metal | 27 | 27 | 0.27 | 5.244 |  |
| afternoon | afternoon:14 (314) | ap_plastic | 29 | 19 | 0.32 | 8.746 | 14.374 |
| morning | morning:11 (111) | at_metal | 48 | 17 | 0.37 | 7.984 | 11.726 |
| noon | noon:9 (209) | at_plastic | 42 | 16 | 0.41 | 7.719 | 12.369 |
| morning | morning:12 (112) | ap_plastic | 15 | 15 | 0.45 | 7.211 |  |
| morning | morning:9 (109) | at_plastic | 51 | 14 | 0.49 | 8.602 | 12.990 |
| noon | noon:1 (201) | ap_plastic | 39 | 14 | 0.53 | 2.739 | 5.244 |
| noon | noon:17 (217) | at_metal | 30 | 12 | 0.56 | 6.977 | 11.368 |
| noon | noon:2 (202) | ap_plastic | 30 | 11 | 0.59 | 4.690 | 4.690 |
| morning | morning:8 (108) | at_plastic | 51 | 10 | 0.61 | 8.965 | 11.180 |
| noon | noon:3 (203) | ap_plastic | 39 | 9 | 0.64 | 3.742 | 6.122 |
| afternoon | afternoon:15 (315) | at_metal | 32 | 9 | 0.66 | 4.690 | 9.000 |
| noon | noon:4 (204) | ap_plastic | 39 | 8 | 0.68 | 4.975 | 7.246 |
| afternoon | afternoon:12 (312) | at_plastic | 30 | 7 | 0.70 | 5.745 | 12.990 |
| afternoon | afternoon:0 (300) | ap_plastic | 13 | 6 | 0.72 | 4.937 | 5.745 |
| afternoon | afternoon:2 (302) | ap_plastic | 20 | 6 | 0.73 | 2.500 | 5.372 |
| morning | morning:18 (118) | ap_metal | 9 | 5 | 0.75 | 6.745 | 10.723 |
| afternoon | afternoon:1 (301) | ap_plastic | 11 | 5 | 0.76 | 4.387 | 4.872 |
| afternoon | afternoon:16 (316) | ap_metal | 13 | 5 | 0.77 | 5.745 | 9.247 |
| afternoon | afternoon:20 (320) | ap_metal | 7 | 5 | 0.79 | 5.196 | 5.827 |
| morning | morning:7 (107) | at_plastic | 45 | 4 | 0.80 | 6.960 | 9.747 |
| afternoon | afternoon:5 (305) | at_plastic | 20 | 4 | 0.81 | 6.122 | 12.359 |
| afternoon | afternoon:8 (308) | ap_metal | 14 | 4 | 0.82 | 4.717 | 5.098 |
| afternoon | afternoon:9 (309) | at_plastic | 28 | 4 | 0.83 | 3.921 | 7.623 |
| noon | noon:5 (205) | at_plastic | 36 | 3 | 0.84 | 20.628 | 12.748 |
| noon | noon:13 (213) | at_plastic | 41 | 3 | 0.85 | 8.485 | 10.368 |
| afternoon | afternoon:3 (303) | at_plastic | 14 | 3 | 0.85 | 8.986 | 10.724 |
| afternoon | afternoon:11 (311) | at_plastic | 31 | 3 | 0.86 | 4.690 | 9.204 |
| morning | morning:4 (104) | at_plastic | 46 | 2 | 0.87 | 6.808 | 8.433 |
| morning | morning:5 (105) | at_plastic | 44 | 2 | 0.87 | 6.995 | 10.601 |
| morning | morning:21 (121) | ap_metal | 6 | 2 | 0.88 | 8.683 | 8.108 |
| noon | noon:7 (207) | at_metal | 50 | 2 | 0.88 | 9.293 | 13.076 |
| noon | noon:18 (218) | ap_plastic | 2 | 2 | 0.89 | 3.514 |  |
| noon | noon:20 (220) | ap_metal | 2 | 2 | 0.89 | 1.984 |  |
| afternoon | afternoon:4 (304) | at_plastic | 21 | 2 | 0.90 | 17.620 | 14.697 |
| afternoon | afternoon:10 (310) | at_plastic | 22 | 2 | 0.90 | 4.123 | 6.925 |
| afternoon | afternoon:13 (313) | at_plastic | 31 | 2 | 0.91 | 4.282 | 8.944 |
| morning | morning:14 (114) | at_plastic | 1 | 1 | 0.91 | 7.483 |  |
| morning | morning:15 (115) | at_plastic | 3 | 1 | 0.91 | 4.873 | 9.846 |
| morning | morning:16 (116) | ap_metal | 4 | 1 | 0.92 | 5.500 | 8.646 |
| morning | morning:17 (117) | ap_plastic | 1 | 1 | 0.92 | 8.485 |  |
| morning | morning:19 (119) | at_plastic | 1 | 1 | 0.92 | 8.155 |  |
| morning | morning:20 (120) | at_plastic | 1 | 1 | 0.93 | 6.344 |  |
| morning | morning:23 (123) | at_metal | 1 | 1 | 0.93 | 11.906 |  |
| noon | noon:0 (200) | ap_metal | 27 | 1 | 0.93 | 3.000 | 5.250 |
| noon | noon:6 (206) | at_plastic | 41 | 1 | 0.93 | 18.748 | 9.687 |
| noon | noon:12 (212) | at_plastic | 37 | 1 | 0.94 | 9.721 | 10.087 |
| afternoon | afternoon:18 (318) | ap_plastic | 1 | 1 | 0.94 | 4.743 |  |
| afternoon | afternoon:19 (319) | ap_plastic | 1 | 1 | 0.94 | 6.124 |  |
| morning | NO_SITE | - | 23 | 4 | | | |
| noon | NO_SITE | - | 30 | 3 | | | |
| afternoon | NO_SITE | - | 38 | 15 | | | |

Sites with at least one miss: 51 of 66. Sites never missed: 15.

## 4. Distinct physical objects behind each miss cell

| session | class | missed boxes | of which on a site | distinct sites | top site (misses) | top-3 share | boxes without site |
|---|---|---|---|---|---|---|---|
| morning | AP | 28 | 25 | 6 | morning:12 (15) | 0.79 | 3 |
| noon | AP | 76 | 74 | 8 | noon:15 (27) | 0.68 | 2 |
| afternoon | AP | 52 | 44 | 10 | afternoon:14 (8) | 0.38 | 8 |
| all | AP | 156 | 143 | 24 | noon:15 (27) | 0.36 | 13 |
| morning | AT | 129 | 128 | 13 | morning:10 (45) | 0.71 | 1 |
| noon | AT | 39 | 38 | 7 | noon:9 (16) | 0.79 | 1 |
| afternoon | AT | 51 | 44 | 10 | afternoon:14 (11) | 0.53 | 7 |
| all | AT | 219 | 210 | 30 | morning:10 (45) | 0.42 | 9 |

By box class (fine):

| session | box class | missed | distinct sites |
|---|---|---|---|
| morning | ap_metal | 12 | 4 |
| morning | ap_plastic | 16 | 2 |
| morning | at_metal | 63 | 4 |
| morning | at_plastic | 66 | 10 |
| noon | ap_metal | 31 | 3 |
| noon | ap_plastic | 45 | 6 |
| noon | at_metal | 11 | 2 |
| noon | at_plastic | 28 | 7 |
| afternoon | ap_metal | 22 | 6 |
| afternoon | ap_plastic | 30 | 9 |
| afternoon | at_metal | 7 | 1 |
| afternoon | at_plastic | 44 | 10 |
