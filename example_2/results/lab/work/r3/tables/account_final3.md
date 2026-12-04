# Error account vs session layouts: `work/r3/runs/final3/dev.npz`

Threshold: per-frame <fid>_thr. Evaluation: work/lib/evalmines.py count(). Layout: work/r3/layout/layouts.pkl (repaired) (built from the boxes; analysis only). Tolerance for "on a site": 0.5 x frame AT size (layout-predicted).

## 1. Error counts

| | AP missed | AT missed | answers on no box | total |
|---|---|---|---|---|
| morning | 20 | 46 | 69 | 135 |
| noon | 49 | 2 | 30 | 81 |
| afternoon | 21 | 18 | 49 | 88 |
| all | 90 | 66 | 148 | 304 |

## 2. Answers on no box, by layout category

| category | morning | noon | afternoon | all |
|---|---|---|---|---|
| (a) on a boxed-elsewhere site unboxed in this frame, site boxed in >= 5 frames | 16 | 1 | 20 | 37 |
| (a) on a boxed-elsewhere site unboxed in this frame, site boxed in < 5 frames | 20 | 8 | 1 | 29 |
| (ap) on a probable never-boxed site | 10 | 0 | 0 | 10 |
| (a0) near a site that is boxed in this frame (off-box / duplicate) | 0 | 0 | 0 | 0 |
| (b) on no site of the layout | 21 | 21 | 26 | 68 |
| (c) frame not registered | 2 | 0 | 2 | 4 |

In registered frames: 144 answers on no box; 66 of them on a boxed-elsewhere site unboxed in that frame, 10 on a probable never-boxed site; 76 within 0.5 AT of some site.

### (a), (ap) answers on unboxed sites, by site

| site | kind | class | boxed in frames | answers | frames |
|---|---|---|---|---|---|
| morning:16 (116) | boxed | ap_metal | 4 | 18 | f0006 f0017 f0018 f0019 f0020 f0021 f0023 f0026 f0030 f0032 f0038 f0056 f0057 f0058 f0063 f0065 f0071 f0072 |
| afternoon:16 (316) | boxed | ap_metal | 13 | 10 | f0185 f0188 f0189 f0190 f0203 f0206 f0207 f0208 f0209 f0211 |
| noon:20 (220) | boxed | ap_metal | 2 | 8 | f0078 f0080 f0081 f0095 f0113 f0143 f0145 f0156 |
| morning:18 (118) | boxed | ap_metal | 9 | 6 | f0020 f0030 f0057 f0058 f0059 f0063 |
| morning:5 (105) | boxed | at_plastic | 44 | 5 | f0043 f0066 f0067 f0068 f0070 |
| morning:90 (190) | probable_unboxed | unknown | 0 | 5 | f0021 f0029 f0035 f0048 f0063 |
| morning:91 (191) | probable_unboxed | unknown | 0 | 5 | f0026 f0027 f0030 f0057 f0058 |
| morning:21 (121) | boxed | ap_metal | 6 | 3 | f0021 f0056 f0057 |
| morning:22 (122) | boxed | ap_metal | 3 | 2 | f0072 f0074 |
| afternoon:3 (303) | boxed | at_plastic | 14 | 2 | f0187 f0190 |
| afternoon:17 (317) | boxed | ap_plastic | 13 | 2 | f0207 f0211 |
| afternoon:20 (320) | boxed | ap_metal | 7 | 2 | f0171 f0172 |
| morning:6 (106) | boxed | at_plastic | 45 | 1 | f0054 |
| morning:9 (109) | boxed | at_plastic | 52 | 1 | f0066 |
| noon:15 (215) | boxed | ap_metal | 27 | 1 | f0147 |
| afternoon:2 (302) | boxed | ap_plastic | 20 | 1 | f0183 |
| afternoon:4 (304) | boxed | at_plastic | 21 | 1 | f0189 |
| afternoon:5 (305) | boxed | at_plastic | 20 | 1 | f0187 |
| afternoon:8 (308) | boxed | ap_metal | 14 | 1 | f0188 |
| afternoon:18 (318) | boxed | ap_plastic | 1 | 1 | f0199 |

### (b) answers on no site (listed individually)

| frame | y | x | score | nearest site | dist to nearest site (AT) | frame AT px |
|---|---|---|---|---|---|---|
| f0006 | 394 | 326 | 0.14 | morning:2 | 0.99 | 54.4 |
| f0007 | 286 | 299 | 0.29 | morning:2 | 0.96 | 55.0 |
| f0008 | 75 | 283 | 0.14 | morning:11 | 0.82 | 51.5 |
| f0014 | 406 | 188 | 0.68 | morning:12 | 5.44 | 25.1 |
| f0016 | 460 | 191 | 0.63 | morning:12 | 2.10 | 26.1 |
| f0019 | 440 | 207 | 0.28 | morning:12 | 2.10 | 27.1 |
| f0031 | 34 | 416 | 0.62 | morning:12 | 2.02 | 28.5 |
| f0031 | 4 | 63 | 0.03 | morning:21 | 3.74 | 28.5 |
| f0032 | 109 | 547 | 0.34 | morning:12 | 5.25 | 27.2 |
| f0034 | 355 | 218 | 0.11 | morning:12 | 5.59 | 19.1 |
| f0034 | 475 | 188 | 0.04 | morning:12 | 5.74 | 19.1 |
| f0036 | 467 | 464 | 0.13 | morning:21 | 4.22 | 19.8 |
| f0037 | 379 | 283 | 0.05 | morning:0 | 2.21 | 19.7 |
| f0040 | 154 | 389 | 0.13 | morning:12 | 5.27 | 19.2 |
| f0042 | 0 | 135 | 0.31 | morning:4 | 2.41 | 17.7 |
| f0046 | 354 | 493 | 0.24 | morning:22 | 3.01 | 16.0 |
| f0060 | 80 | 542 | 0.67 | morning:12 | 5.13 | 28.4 |
| f0061 | 474 | 495 | 0.35 | morning:2 | 3.13 | 19.0 |
| f0069 | 389 | 206 | 0.63 | morning:12 | 5.63 | 15.9 |
| f0072 | 415 | 307 | 3.37 | morning:2 | 1.01 | 53.6 |
| f0073 | 347 | 320 | 1.18 | morning:2 | 1.01 | 53.6 |
| f0081 | 279 | 169 | 0.74 | noon:0 | 1.46 | 48.3 |
| f0096 | 244 | 194 | 1.29 | noon:0 | 5.52 | 48.3 |
| f0097 | 117 | 248 | 2.47 | noon:0 | 5.65 | 51.7 |
| f0102 | 201 | 513 | 0.97 | noon:5 | 5.66 | 24.7 |
| f0104 | 226 | 562 | 0.25 | noon:5 | 5.39 | 25.4 |
| f0107 | 325 | 598 | 3.36 | noon:17 | 7.79 | 26.3 |
| f0116 | 164 | 469 | 0.62 | noon:5 | 5.43 | 29.2 |
| f0117 | 209 | 392 | 2.44 | noon:0 | 5.63 | 20.0 |
| f0121 | 177 | 590 | 0.38 | noon:17 | 8.53 | 17.4 |
| f0126 | 270 | 231 | 0.25 | noon:0 | 5.72 | 18.3 |
| f0126 | 320 | 39 | 0.19 | noon:0 | 15.20 | 18.3 |
| f0139 | 70 | 495 | 1.28 | noon:0 | 4.95 | 26.1 |
| f0140 | 406 | 574 | 0.59 | noon:17 | 8.40 | 26.1 |
| f0142 | 505 | 177 | 0.28 | noon:18 | 2.01 | 28.9 |
| f0143 | 316 | 247 | 0.67 | noon:0 | 0.76 | 29.7 |
| f0143 | 302 | 422 | 0.49 | noon:0 | 5.68 | 29.7 |
| f0144 | 263 | 360 | 0.21 | noon:18 | 1.73 | 18.2 |
| f0146 | 421 | 547 | 1.37 | noon:17 | 7.79 | 18.6 |
| f0151 | 371 | 267 | 0.79 | noon:18 | 1.50 | 14.8 |
| f0152 | 237 | 244 | 0.17 | noon:18 | 1.44 | 14.6 |
| f0157 | 340 | 183 | 1.61 | noon:0 | 1.49 | 46.4 |
| f0160 | 231 | 552 | 0.94 | afternoon:17 | 4.00 | 50.0 |
| f0161 | 206 | 547 | 1.63 | afternoon:17 | 4.48 | 48.9 |
| f0162 | 206 | 535 | 2.68 | afternoon:17 | 4.51 | 47.5 |
| f0163 | 118 | 497 | 1.04 | afternoon:17 | 4.25 | 45.1 |
| f0176 | 107 | 176 | 0.33 | afternoon:4 | 2.73 | 26.5 |
| f0179 | 241 | 594 | 0.73 | afternoon:17 | 3.58 | 27.4 |
| f0190 | 137 | 441 | 0.67 | afternoon:11 | 3.19 | 9.8 |
| f0193 | 394 | 518 | 0.06 | afternoon:17 | 55.88 | 6.7 |
| f0196 | 354 | 501 | 1.65 | afternoon:17 | 57.83 | 5.9 |
| f0196 | 299 | 620 | 1.03 | afternoon:17 | 63.95 | 5.9 |
| f0197 | 119 | 567 | 4.20 | afternoon:17 | 52.44 | 5.8 |
| f0197 | 32 | 546 | 0.88 | afternoon:11 | 47.53 | 5.8 |
| f0201 | 259 | 229 | 0.14 | afternoon:9 | 2.83 | 25.5 |
| f0202 | 508 | 622 | 1.00 | afternoon:12 | 2.97 | 26.6 |
| f0202 | 315 | 272 | 0.15 | afternoon:9 | 2.71 | 26.6 |
| f0203 | 183 | 416 | 0.08 | afternoon:13 | 4.79 | 18.1 |
| f0204 | 378 | 364 | 0.31 | afternoon:5 | 2.35 | 18.6 |
| f0205 | 492 | 408 | 4.90 | afternoon:16 | 0.64 | 17.6 |
| f0205 | 330 | 279 | 0.26 | afternoon:9 | 2.94 | 17.6 |
| f0207 | 259 | 568 | 0.41 | afternoon:17 | 6.71 | 17.7 |
| f0208 | 329 | 226 | 1.17 | afternoon:3 | 0.59 | 14.5 |
| f0210 | 263 | 377 | 1.37 | afternoon:5 | 2.32 | 14.5 |
| f0210 | 104 | 429 | 0.18 | afternoon:9 | 2.81 | 14.5 |
| f0212 | 247 | 295 | 1.33 | afternoon:13 | 4.84 | 14.8 |
| f0213 | 2 | 578 | 0.73 | afternoon:1 | 2.34 | 48.4 |
| f0213 | 325 | 372 | 0.38 | afternoon:10 | 2.68 | 48.4 |

### (a0) and (c) answers

| frame | category | y | x | score | nearest site | dist (AT) |
|---|---|---|---|---|---|---|
| f0009 | c_unregistered | 94 | 5 | 3.84 |  |  |
| f0075 | c_unregistered | 102 | 317 | 0.49 |  |  |
| f0216 | c_unregistered | 280 | 425 | 4.38 |  |  |
| f0217 | c_unregistered | 509 | 286 | 5.49 |  |  |

## 3. Misses per physical object

156 missed boxes in total; 132 on a layout site, 24 on boxes without a site (morning:NO_SITE 4, morning:SLIP 3, noon:NO_SITE 3, afternoon:NO_SITE 14). Pseudo-rows are not sites and are not counted among them. Cumulative share is of all missed boxes. Full table: `account_final3_objects.tsv`.

| session | site | class | boxes | missed | of which displaced boxes | cum. share | med half-size missed px | med half-size found px |
|---|---|---|---|---|---|---|---|---|
| morning | morning:10 (110) | at_metal | 50 | 31 | 0 | 0.20 | 8.500 | 11.247 |
| noon | noon:15 (215) | ap_metal | 27 | 15 | 0 | 0.29 | 5.477 | 4.717 |
| noon | noon:1 (201) | ap_plastic | 39 | 14 | 0 | 0.38 | 2.739 | 5.745 |
| morning | morning:12 (112) | ap_plastic | 15 | 11 | 0 | 0.46 | 6.519 | 7.607 |
| morning | morning:6 (106) | at_plastic | 45 | 5 | 0 | 0.49 | 8.246 | 10.494 |
| noon | noon:2 (202) | ap_plastic | 30 | 5 | 0 | 0.52 | 2.500 | 5.477 |
| noon | noon:0 (200) | ap_metal | 27 | 4 | 0 | 0.54 | 2.475 | 5.500 |
| afternoon | afternoon:14 (314) | ap_plastic | 29 | 4 | 0 | 0.57 | 5.489 | 12.550 |
| morning | morning:9 (109) | at_plastic | 52 | 3 | 1 | 0.59 | 7.746 | 12.490 |
| morning | morning:18 (118) | ap_metal | 9 | 3 | 0 | 0.61 | 6.745 | 9.709 |
| noon | noon:3 (203) | ap_plastic | 39 | 3 | 0 | 0.63 | 3.742 | 5.948 |
| afternoon | afternoon:2 (302) | ap_plastic | 20 | 3 | 0 | 0.65 | 2.500 | 5.196 |
| morning | morning:11 (111) | at_metal | 48 | 2 | 0 | 0.66 | 8.449 | 10.494 |
| noon | noon:18 (218) | ap_plastic | 2 | 2 | 0 | 0.67 | 3.514 |  |
| noon | noon:20 (220) | ap_metal | 2 | 2 | 0 | 0.69 | 1.984 |  |
| afternoon | afternoon:0 (300) | ap_plastic | 13 | 2 | 0 | 0.70 | 4.987 | 5.477 |
| afternoon | afternoon:3 (303) | at_plastic | 14 | 2 | 0 | 0.71 | 7.932 | 10.986 |
| afternoon | afternoon:9 (309) | at_plastic | 28 | 2 | 0 | 0.72 | 3.921 | 7.123 |
| afternoon | afternoon:10 (310) | at_plastic | 22 | 2 | 0 | 0.74 | 4.123 | 6.925 |
| afternoon | afternoon:11 (311) | at_plastic | 31 | 2 | 0 | 0.75 | 4.077 | 8.660 |
| afternoon | afternoon:13 (313) | at_plastic | 31 | 2 | 0 | 0.76 | 4.282 | 8.944 |
| afternoon | afternoon:20 (320) | ap_metal | 7 | 2 | 0 | 0.78 | 4.722 | 5.408 |
| morning | morning:2 (102) | at_plastic | 47 | 1 | 1 | 0.78 | 4.873 | 10.886 |
| morning | morning:7 (107) | at_plastic | 45 | 1 | 0 | 0.79 | 6.708 | 9.082 |
| morning | morning:8 (108) | at_plastic | 52 | 1 | 1 | 0.79 | 8.155 | 10.223 |
| morning | morning:16 (116) | ap_metal | 4 | 1 | 0 | 0.80 | 8.646 | 6.164 |
| noon | noon:4 (204) | ap_plastic | 39 | 1 | 0 | 0.81 | 4.500 | 6.955 |
| noon | noon:9 (209) | at_plastic | 42 | 1 | 0 | 0.81 | 5.050 | 9.487 |
| noon | noon:13 (213) | at_plastic | 41 | 1 | 0 | 0.82 | 5.745 | 10.210 |
| afternoon | afternoon:1 (301) | ap_plastic | 11 | 1 | 0 | 0.83 | 4.243 | 4.872 |
| afternoon | afternoon:8 (308) | ap_metal | 14 | 1 | 0 | 0.83 | 4.472 | 5.000 |
| afternoon | afternoon:15 (315) | at_metal | 32 | 1 | 0 | 0.84 | 7.348 | 7.211 |
| afternoon | afternoon:19 (319) | ap_plastic | 1 | 1 | 0 | 0.85 | 6.124 |  |
| morning | NO_SITE (pseudo-row) | - | 23 | 4 | | | | |
| morning | SLIP (pseudo-row) | - | 3 | 3 | | | | |
| noon | NO_SITE (pseudo-row) | - | 30 | 3 | | | | |
| afternoon | NO_SITE (pseudo-row) | - | 38 | 14 | | | | |

Sites with at least one miss: 33 of 60. Sites never missed: 27.

### Concentration of the misses on sites (pseudo-rows excluded)

The 20 sites with most misses carry 117 of the 156 misses (0.75); top 3: 60, top 5: 76, top 10: 95.

Among these 20 sites, number of sites by number of misses: 1 site with 31, 1 site with 15, 1 site with 14, 1 site with 11, 2 sites with 5, 2 sites with 4, 4 sites with 3, 8 sites with 2.

Top 20: morning:10 31, noon:15 15, noon:1 14, morning:12 11, morning:6 5, noon:2 5, noon:0 4, afternoon:14 4, morning:9 3, morning:18 3, noon:3 3, afternoon:2 3, morning:11 2, noon:18 2, noon:20 2, afternoon:0 2, afternoon:3 2, afternoon:9 2, afternoon:10 2, afternoon:11 2.

## 3b. Slips in the targets

Boxes that founded a removed site and have no remaining site within the displacement tolerance (work/r3/layout/repair.py, step ii): boxes with no mine in them. A miss on them is a miss of nothing.

| frame | box | session | class | size px | founded (r2) | missed |
|---|---|---|---|---|---|---|
| f0014 | 3 | morning | at_metal | 23.8 | morning:23 | yes |
| f0044 | 2 | morning | ap_plastic | 17.0 | morning:17 | yes |
| f0048 | 3 | morning | at_plastic | 15.0 | morning:14 | yes |

Misses on slip boxes: 3 of 3 slip boxes (AP 1, AT 2).

Displaced copies (boxes re-assigned to their true site): 8; missed: 3 (f0026 box 0 -> morning:8, f0026 box 7 -> morning:9, f0042 box 9 -> morning:2).

## 4. Distinct physical objects behind each miss cell

| session | class | missed boxes | of which on a site | distinct sites | top site (misses) | top-3 share | boxes without site |
|---|---|---|---|---|---|---|---|
| morning | AP | 20 | 16 | 4 | morning:12 (11) | 0.75 | 4 |
| noon | AP | 49 | 46 | 8 | noon:15 (15) | 0.69 | 3 |
| afternoon | AP | 21 | 13 | 7 | afternoon:14 (3) | 0.38 | 8 |
| all | AP | 90 | 75 | 19 | noon:15 (15) | 0.44 | 15 |
| morning | AT | 46 | 43 | 7 | morning:10 (31) | 0.83 | 3 |
| noon | AT | 2 | 2 | 2 | noon:13 (1) | 1.00 | 0 |
| afternoon | AT | 18 | 12 | 8 | afternoon:13 (2) | 0.33 | 6 |
| all | AT | 66 | 57 | 17 | morning:10 (31) | 0.58 | 9 |

By box class (fine):

| session | box class | missed | distinct sites |
|---|---|---|---|
| morning | ap_metal | 8 | 3 |
| morning | ap_plastic | 12 | 1 |
| morning | at_metal | 35 | 3 |
| morning | at_plastic | 11 | 4 |
| noon | ap_metal | 20 | 3 |
| noon | ap_plastic | 29 | 7 |
| noon | at_metal | 0 | 0 |
| noon | at_plastic | 2 | 2 |
| afternoon | ap_metal | 10 | 2 |
| afternoon | ap_plastic | 11 | 6 |
| afternoon | at_metal | 0 | 0 |
| afternoon | at_plastic | 18 | 8 |
