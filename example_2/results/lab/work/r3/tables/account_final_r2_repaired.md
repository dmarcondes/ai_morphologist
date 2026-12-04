# Error account vs session layouts: `work/r2/runs/final_r2/dev.npz`

Threshold: 0.0. Evaluation: work/lib/evalmines.py count(). Layout: work/r3/layout/layouts.pkl (repaired) (built from the boxes; analysis only). Tolerance for "on a site": 0.5 x frame AT size (layout-predicted).

## 1. Error counts

| | AP missed | AT missed | answers on no box | total |
|---|---|---|---|---|
| morning | 21 | 44 | 67 | 132 |
| noon | 48 | 3 | 18 | 69 |
| afternoon | 22 | 15 | 53 | 90 |
| all | 91 | 62 | 138 | 291 |

## 2. Answers on no box, by layout category

| category | morning | noon | afternoon | all |
|---|---|---|---|---|
| (a) on a boxed-elsewhere site unboxed in this frame, site boxed in >= 5 frames | 19 | 2 | 19 | 40 |
| (a) on a boxed-elsewhere site unboxed in this frame, site boxed in < 5 frames | 18 | 3 | 1 | 22 |
| (ap) on a probable never-boxed site | 11 | 0 | 0 | 11 |
| (a0) near a site that is boxed in this frame (off-box / duplicate) | 1 | 0 | 1 | 2 |
| (b) on no site of the layout | 15 | 12 | 27 | 54 |
| (c) frame not registered | 3 | 1 | 5 | 9 |

In registered frames: 129 answers on no box; 62 of them on a boxed-elsewhere site unboxed in that frame, 11 on a probable never-boxed site; 75 within 0.5 AT of some site.

### (a), (ap) answers on unboxed sites, by site

| site | kind | class | boxed in frames | answers | frames |
|---|---|---|---|---|---|
| morning:16 (116) | boxed | ap_metal | 4 | 16 | f0006 f0017 f0018 f0019 f0020 f0021 f0023 f0026 f0032 f0038 f0056 f0057 f0058 f0063 f0071 f0072 |
| afternoon:16 (316) | boxed | ap_metal | 13 | 9 | f0184 f0185 f0188 f0189 f0206 f0207 f0208 f0209 f0211 |
| morning:18 (118) | boxed | ap_metal | 9 | 6 | f0020 f0021 f0030 f0057 f0059 f0063 |
| morning:21 (121) | boxed | ap_metal | 6 | 6 | f0020 f0023 f0056 f0057 f0058 f0059 |
| morning:91 (191) | probable_unboxed | unknown | 0 | 6 | f0026 f0027 f0028 f0029 f0030 f0058 |
| morning:5 (105) | boxed | at_plastic | 44 | 5 | f0043 f0066 f0067 f0068 f0070 |
| morning:90 (190) | probable_unboxed | unknown | 0 | 5 | f0021 f0022 f0023 f0063 f0073 |
| afternoon:17 (317) | boxed | ap_plastic | 13 | 3 | f0206 f0211 f0212 |
| morning:22 (122) | boxed | ap_metal | 3 | 2 | f0072 f0074 |
| noon:20 (220) | boxed | ap_metal | 2 | 2 | f0143 f0145 |
| afternoon:8 (308) | boxed | ap_metal | 14 | 2 | f0188 f0190 |
| afternoon:20 (320) | boxed | ap_metal | 7 | 2 | f0171 f0172 |
| morning:6 (106) | boxed | at_plastic | 45 | 1 | f0055 |
| morning:9 (109) | boxed | at_plastic | 52 | 1 | f0066 |
| noon:2 (202) | boxed | ap_plastic | 30 | 1 | f0144 |
| noon:15 (215) | boxed | ap_metal | 27 | 1 | f0147 |
| noon:18 (218) | boxed | ap_plastic | 2 | 1 | f0095 |
| afternoon:1 (301) | boxed | ap_plastic | 11 | 1 | f0208 |
| afternoon:2 (302) | boxed | ap_plastic | 20 | 1 | f0183 |
| afternoon:5 (305) | boxed | at_plastic | 20 | 1 | f0187 |
| afternoon:19 (319) | boxed | ap_plastic | 1 | 1 | f0202 |

### (b) answers on no site (listed individually)

| frame | y | x | score | nearest site | dist to nearest site (AT) | frame AT px |
|---|---|---|---|---|---|---|
| f0008 | 79 | 282 | 0.39 | morning:11 | 0.88 | 51.5 |
| f0019 | 440 | 207 | 0.08 | morning:12 | 2.10 | 27.1 |
| f0032 | 81 | 441 | 0.51 | morning:5 | 1.87 | 27.2 |
| f0033 | 510 | 392 | 0.11 | morning:16 | 1.09 | 19.0 |
| f0037 | 379 | 283 | 0.56 | morning:0 | 2.21 | 19.7 |
| f0041 | 198 | 259 | 2.80 | morning:6 | 0.86 | 18.2 |
| f0043 | 30 | 482 | 11.06 | morning:7 | 27.10 | 15.6 |
| f0043 | 5 | 436 | 0.18 | morning:7 | 27.54 | 15.6 |
| f0061 | 382 | 43 | 0.43 | morning:12 | 12.17 | 19.0 |
| f0062 | 149 | 258 | 0.29 | morning:5 | 1.86 | 19.9 |
| f0063 | 241 | 147 | 0.10 | morning:90 | 3.45 | 20.2 |
| f0065 | 239 | 198 | 0.37 | morning:21 | 4.56 | 19.6 |
| f0065 | 408 | 295 | 0.09 | morning:16 | 1.27 | 19.6 |
| f0067 | 243 | 12 | 0.47 | morning:12 | 10.31 | 15.7 |
| f0070 | 314 | 407 | 0.62 | morning:22 | 3.07 | 15.4 |
| f0078 | 81 | 435 | 1.74 | noon:13 | 1.48 | 45.6 |
| f0089 | 307 | 48 | 0.11 | noon:17 | 2.90 | 44.0 |
| f0095 | 111 | 296 | 1.45 | noon:20 | 1.94 | 47.4 |
| f0095 | 287 | 521 | 0.11 | noon:4 | 1.16 | 47.4 |
| f0097 | 117 | 248 | 0.72 | noon:0 | 5.65 | 51.7 |
| f0103 | 408 | 479 | 0.77 | noon:18 | 1.27 | 24.6 |
| f0107 | 325 | 598 | 0.27 | noon:17 | 7.79 | 26.3 |
| f0109 | 34 | 525 | 0.40 | noon:16 | 11.44 | 25.9 |
| f0133 | 511 | 437 | 0.05 | noon:8 | 3.11 | 14.7 |
| f0143 | 302 | 422 | 1.89 | noon:0 | 5.68 | 29.7 |
| f0143 | 284 | 425 | 0.05 | noon:5 | 5.48 | 29.7 |
| f0146 | 421 | 547 | 2.68 | noon:17 | 7.79 | 18.6 |
| f0160 | 231 | 552 | 2.03 | afternoon:17 | 4.00 | 50.0 |
| f0162 | 208 | 512 | 3.62 | afternoon:17 | 4.06 | 47.5 |
| f0162 | 74 | 514 | 0.55 | afternoon:11 | 2.18 | 47.5 |
| f0172 | 429 | 161 | 0.47 | afternoon:13 | 7.94 | 27.2 |
| f0176 | 501 | 447 | 0.75 | afternoon:3 | 15.78 | 26.5 |
| f0183 | 200 | 359 | 1.22 | afternoon:13 | 3.70 | 11.2 |
| f0187 | 167 | 311 | 1.51 | afternoon:18 | 1.07 | 11.2 |
| f0188 | 145 | 508 | 0.60 | afternoon:11 | 2.74 | 11.2 |
| f0190 | 268 | 311 | 0.71 | afternoon:13 | 4.55 | 9.8 |
| f0193 | 48 | 638 | 0.96 | afternoon:11 | 45.89 | 6.7 |
| f0193 | 394 | 518 | 0.25 | afternoon:17 | 55.88 | 6.7 |
| f0196 | 354 | 501 | 1.74 | afternoon:17 | 57.83 | 5.9 |
| f0196 | 299 | 620 | 1.18 | afternoon:17 | 63.95 | 5.9 |
| f0196 | 374 | 504 | 0.08 | afternoon:17 | 61.04 | 5.9 |
| f0197 | 122 | 571 | 4.88 | afternoon:17 | 53.20 | 5.8 |
| f0197 | 32 | 546 | 1.26 | afternoon:11 | 47.53 | 5.8 |
| f0201 | 259 | 229 | 0.34 | afternoon:9 | 2.83 | 25.5 |
| f0202 | 508 | 622 | 1.09 | afternoon:12 | 2.97 | 26.6 |
| f0202 | 315 | 272 | 0.69 | afternoon:9 | 2.71 | 26.6 |
| f0202 | 309 | 470 | 0.29 | afternoon:18 | 0.89 | 26.6 |
| f0205 | 492 | 408 | 0.70 | afternoon:16 | 0.64 | 17.6 |
| f0209 | 336 | 267 | 0.15 | afternoon:5 | 2.69 | 14.5 |
| f0210 | 104 | 429 | 0.45 | afternoon:9 | 2.81 | 14.5 |
| f0212 | 247 | 295 | 0.19 | afternoon:13 | 4.84 | 14.8 |
| f0213 | 15 | 585 | 1.57 | afternoon:1 | 2.59 | 48.4 |
| f0213 | 327 | 367 | 0.04 | afternoon:10 | 2.78 | 48.4 |
| f0215 | 298 | 587 | 0.10 | afternoon:0 | 2.76 | 54.2 |

### (a0) and (c) answers

| frame | category | y | x | score | nearest site | dist (AT) |
|---|---|---|---|---|---|---|
| f0006 | a0_boxed_site | 467 | 483 | 1.01 | morning:22 | 0.249 |
| f0009 | c_unregistered | 94 | 5 | 4.52 |  |  |
| f0009 | c_unregistered | 147 | 14 | 0.41 |  |  |
| f0075 | c_unregistered | 102 | 317 | 1.73 |  |  |
| f0098 | c_unregistered | 186 | 317 | 0.11 |  |  |
| f0168 | c_unregistered | 373 | 276 | 0.20 |  |  |
| f0192 | c_unregistered | 371 | 543 | 0.11 |  |  |
| f0195 | c_unregistered | 372 | 610 | 0.98 |  |  |
| f0210 | a0_boxed_site | 287 | 265 | 4.60 | afternoon:3 | 0.328 |
| f0216 | c_unregistered | 280 | 425 | 5.17 |  |  |
| f0217 | c_unregistered | 509 | 286 | 6.42 |  |  |

## 3. Misses per physical object

153 missed boxes in total; 133 on a layout site, 20 on boxes without a site (morning:NO_SITE 4, morning:SLIP 3, noon:NO_SITE 3, afternoon:NO_SITE 10). Pseudo-rows are not sites and are not counted among them. Cumulative share is of all missed boxes. Full table: `account_final_r2_repaired_objects.tsv`.

| session | site | class | boxes | missed | of which displaced boxes | cum. share | med half-size missed px | med half-size found px |
|---|---|---|---|---|---|---|---|---|
| morning | morning:10 (110) | at_metal | 50 | 27 | 0 | 0.18 | 8.246 | 11.489 |
| noon | noon:15 (215) | ap_metal | 27 | 15 | 0 | 0.27 | 5.244 | 4.970 |
| noon | noon:1 (201) | ap_plastic | 39 | 13 | 0 | 0.36 | 2.500 | 5.494 |
| morning | morning:12 (112) | ap_plastic | 15 | 10 | 0 | 0.42 | 6.362 | 7.500 |
| morning | morning:6 (106) | at_plastic | 45 | 7 | 0 | 0.47 | 7.483 | 10.868 |
| morning | morning:18 (118) | ap_metal | 9 | 5 | 0 | 0.50 | 6.745 | 10.723 |
| noon | noon:2 (202) | ap_plastic | 30 | 5 | 0 | 0.54 | 3.742 | 5.477 |
| afternoon | afternoon:14 (314) | ap_plastic | 29 | 4 | 0 | 0.56 | 5.861 | 11.000 |
| noon | noon:0 (200) | ap_metal | 27 | 3 | 0 | 0.58 | 2.500 | 5.500 |
| noon | noon:3 (203) | ap_plastic | 39 | 3 | 0 | 0.60 | 4.000 | 5.948 |
| afternoon | afternoon:3 (303) | at_plastic | 14 | 3 | 0 | 0.62 | 7.649 | 11.247 |
| afternoon | afternoon:20 (320) | ap_metal | 7 | 3 | 0 | 0.64 | 3.464 | 5.555 |
| morning | morning:8 (108) | at_plastic | 52 | 2 | 1 | 0.65 | 8.550 | 10.223 |
| morning | morning:9 (109) | at_plastic | 52 | 2 | 1 | 0.67 | 7.415 | 12.369 |
| morning | morning:11 (111) | at_metal | 48 | 2 | 0 | 0.68 | 9.680 | 10.494 |
| noon | noon:4 (204) | ap_plastic | 39 | 2 | 0 | 0.69 | 4.943 | 6.982 |
| noon | noon:9 (209) | at_plastic | 42 | 2 | 0 | 0.71 | 6.494 | 9.487 |
| noon | noon:18 (218) | ap_plastic | 2 | 2 | 0 | 0.72 | 3.514 |  |
| noon | noon:20 (220) | ap_metal | 2 | 2 | 0 | 0.73 | 1.984 |  |
| afternoon | afternoon:8 (308) | ap_metal | 14 | 2 | 0 | 0.75 | 4.581 | 5.000 |
| afternoon | afternoon:9 (309) | at_plastic | 28 | 2 | 0 | 0.76 | 3.921 | 7.123 |
| afternoon | afternoon:10 (310) | at_plastic | 22 | 2 | 0 | 0.77 | 4.123 | 6.925 |
| afternoon | afternoon:11 (311) | at_plastic | 31 | 2 | 0 | 0.78 | 4.077 | 8.660 |
| morning | morning:2 (102) | at_plastic | 47 | 1 | 1 | 0.79 | 4.873 | 10.886 |
| morning | morning:7 (107) | at_plastic | 45 | 1 | 0 | 0.80 | 6.708 | 9.082 |
| morning | morning:21 (121) | ap_metal | 6 | 1 | 0 | 0.80 | 9.000 | 8.216 |
| noon | noon:13 (213) | at_plastic | 41 | 1 | 0 | 0.81 | 5.745 | 10.210 |
| afternoon | afternoon:0 (300) | ap_plastic | 13 | 1 | 0 | 0.82 | 4.975 | 5.239 |
| afternoon | afternoon:1 (301) | ap_plastic | 11 | 1 | 0 | 0.82 | 4.243 | 4.872 |
| afternoon | afternoon:2 (302) | ap_plastic | 20 | 1 | 0 | 0.83 | 2.500 | 5.000 |
| afternoon | afternoon:4 (304) | at_plastic | 21 | 1 | 0 | 0.84 | 28.496 | 13.211 |
| afternoon | afternoon:13 (313) | at_plastic | 31 | 1 | 0 | 0.84 | 3.873 | 8.722 |
| afternoon | afternoon:15 (315) | at_metal | 32 | 1 | 0 | 0.85 | 7.348 | 7.211 |
| afternoon | afternoon:16 (316) | ap_metal | 13 | 1 | 0 | 0.86 | 6.745 | 6.982 |
| afternoon | afternoon:18 (318) | ap_plastic | 1 | 1 | 0 | 0.86 | 4.743 |  |
| afternoon | afternoon:19 (319) | ap_plastic | 1 | 1 | 0 | 0.87 | 6.124 |  |
| morning | NO_SITE (pseudo-row) | - | 23 | 4 | | | | |
| morning | SLIP (pseudo-row) | - | 3 | 3 | | | | |
| noon | NO_SITE (pseudo-row) | - | 30 | 3 | | | | |
| afternoon | NO_SITE (pseudo-row) | - | 38 | 10 | | | | |

Sites with at least one miss: 36 of 60. Sites never missed: 24.

### Concentration of the misses on sites (pseudo-rows excluded)

The 20 sites with most misses carry 114 of the 153 misses (0.75); top 3: 55, top 5: 72, top 10: 92.

Among these 20 sites, number of sites by number of misses: 1 site with 27, 1 site with 15, 1 site with 13, 1 site with 10, 1 site with 7, 2 sites with 5, 1 site with 4, 4 sites with 3, 8 sites with 2.

Top 20: morning:10 27, noon:15 15, noon:1 13, morning:12 10, morning:6 7, morning:18 5, noon:2 5, afternoon:14 4, noon:0 3, noon:3 3, afternoon:3 3, afternoon:20 3, morning:8 2, morning:9 2, morning:11 2, noon:4 2, noon:9 2, noon:18 2, noon:20 2, afternoon:8 2.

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
| morning | AP | 21 | 17 | 4 | morning:12 (10) | 0.76 | 4 |
| noon | AP | 48 | 45 | 8 | noon:15 (15) | 0.69 | 3 |
| afternoon | AP | 22 | 15 | 10 | afternoon:20 (3) | 0.36 | 7 |
| all | AP | 91 | 77 | 22 | noon:15 (15) | 0.42 | 14 |
| morning | AT | 44 | 41 | 7 | morning:10 (27) | 0.82 | 3 |
| noon | AT | 3 | 3 | 2 | noon:9 (2) | 1.00 | 0 |
| afternoon | AT | 15 | 12 | 9 | afternoon:9 (2) | 0.40 | 3 |
| all | AT | 62 | 56 | 18 | morning:10 (27) | 0.58 | 6 |

By box class (fine):

| session | box class | missed | distinct sites |
|---|---|---|---|
| morning | ap_metal | 10 | 3 |
| morning | ap_plastic | 11 | 1 |
| morning | at_metal | 31 | 3 |
| morning | at_plastic | 13 | 4 |
| noon | ap_metal | 20 | 3 |
| noon | ap_plastic | 28 | 6 |
| noon | at_metal | 0 | 0 |
| noon | at_plastic | 3 | 2 |
| afternoon | ap_metal | 11 | 3 |
| afternoon | ap_plastic | 11 | 7 |
| afternoon | at_metal | 0 | 0 |
| afternoon | at_plastic | 15 | 9 |
