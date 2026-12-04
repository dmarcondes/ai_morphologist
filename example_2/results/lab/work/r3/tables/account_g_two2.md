# Error account vs session layouts: `work/r3/runs/g_two2/dev.npz`

Threshold: per-frame <fid>_thr. Evaluation: work/lib/evalmines.py count(). Layout: work/r3/layout/layouts.pkl (repaired) (built from the boxes; analysis only). Tolerance for "on a site": 0.5 x frame AT size (layout-predicted).

## 1. Error counts

| | AP missed | AT missed | answers on no box | total |
|---|---|---|---|---|
| morning | 12 | 43 | 102 | 157 |
| noon | 52 | 2 | 31 | 85 |
| afternoon | 22 | 18 | 51 | 91 |
| all | 86 | 63 | 184 | 333 |

## 2. Answers on no box, by layout category

| category | morning | noon | afternoon | all |
|---|---|---|---|---|
| (a) on a boxed-elsewhere site unboxed in this frame, site boxed in >= 5 frames | 17 | 1 | 20 | 38 |
| (a) on a boxed-elsewhere site unboxed in this frame, site boxed in < 5 frames | 25 | 8 | 1 | 34 |
| (ap) on a probable never-boxed site | 16 | 0 | 0 | 16 |
| (a0) near a site that is boxed in this frame (off-box / duplicate) | 1 | 0 | 0 | 1 |
| (b) on no site of the layout | 39 | 22 | 28 | 89 |
| (c) frame not registered | 4 | 0 | 2 | 6 |

In registered frames: 178 answers on no box; 72 of them on a boxed-elsewhere site unboxed in that frame, 16 on a probable never-boxed site; 89 within 0.5 AT of some site.

### (a), (ap) answers on unboxed sites, by site

| site | kind | class | boxed in frames | answers | frames |
|---|---|---|---|---|---|
| morning:16 (116) | boxed | ap_metal | 4 | 23 | f0006 f0014 f0017 f0019 f0020 f0021 f0023 f0026 f0030 f0036 f0037 f0038 f0040 f0056 f0057 f0058 f0059 f0062 f0063 f0065 f0067 f0071 f0072 |
| morning:90 (190) | probable_unboxed | unknown | 0 | 14 | f0020 f0021 f0023 f0029 f0035 f0038 f0048 f0056 f0058 f0059 f0061 f0062 f0065 f0073 |
| afternoon:16 (316) | boxed | ap_metal | 13 | 10 | f0185 f0188 f0189 f0190 f0203 f0206 f0207 f0208 f0209 f0211 |
| noon:20 (220) | boxed | ap_metal | 2 | 8 | f0078 f0080 f0081 f0095 f0113 f0143 f0145 f0156 |
| morning:5 (105) | boxed | at_plastic | 44 | 5 | f0043 f0066 f0067 f0068 f0070 |
| morning:12 (112) | boxed | ap_plastic | 15 | 5 | f0032 f0037 f0062 f0063 f0065 |
| morning:6 (106) | boxed | at_plastic | 45 | 3 | f0052 f0054 f0055 |
| morning:18 (118) | boxed | ap_metal | 9 | 3 | f0020 f0030 f0057 |
| morning:22 (122) | boxed | ap_metal | 3 | 2 | f0072 f0074 |
| morning:91 (191) | probable_unboxed | unknown | 0 | 2 | f0024 f0058 |
| afternoon:3 (303) | boxed | at_plastic | 14 | 2 | f0187 f0190 |
| afternoon:17 (317) | boxed | ap_plastic | 13 | 2 | f0207 f0211 |
| afternoon:20 (320) | boxed | ap_metal | 7 | 2 | f0171 f0172 |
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
| f0006 | 394 | 326 | 2.29 | morning:2 | 0.99 | 54.4 |
| f0006 | 406 | 343 | 0.37 | morning:2 | 1.10 | 54.4 |
| f0007 | 286 | 300 | 2.72 | morning:2 | 0.95 | 55.0 |
| f0008 | 79 | 282 | 1.54 | morning:11 | 0.88 | 51.5 |
| f0008 | 93 | 297 | 1.32 | morning:11 | 0.93 | 51.5 |
| f0013 | 346 | 464 | 0.62 | morning:11 | 2.84 | 24.9 |
| f0015 | 283 | 457 | 0.34 | morning:11 | 2.83 | 26.2 |
| f0016 | 461 | 194 | 0.29 | morning:12 | 2.12 | 26.1 |
| f0017 | 502 | 232 | 0.46 | morning:12 | 2.08 | 25.4 |
| f0018 | 440 | 211 | 2.15 | morning:12 | 2.10 | 26.4 |
| f0019 | 442 | 211 | 1.41 | morning:12 | 2.17 | 27.1 |
| f0020 | 359 | 187 | 0.67 | morning:12 | 2.18 | 26.9 |
| f0021 | 497 | 245 | 0.79 | morning:0 | 3.19 | 27.3 |
| f0022 | 168 | 462 | 0.07 | morning:21 | 4.56 | 27.6 |
| f0024 | 137 | 465 | 1.25 | morning:21 | 4.59 | 27.9 |
| f0030 | 106 | 372 | 0.51 | morning:91 | 0.64 | 28.1 |
| f0031 | 34 | 412 | 0.31 | morning:12 | 2.07 | 28.5 |
| f0033 | 349 | 414 | 0.37 | morning:11 | 2.84 | 19.0 |
| f0034 | 472 | 301 | 0.80 | morning:12 | 2.06 | 19.1 |
| f0037 | 11 | 555 | 0.00 | morning:9 | 9.10 | 19.7 |
| f0038 | 427 | 300 | 0.28 | morning:91 | 2.49 | 18.9 |
| f0039 | 183 | 209 | 0.14 | morning:11 | 2.88 | 19.3 |
| f0041 | 49 | 204 | 0.12 | morning:12 | 2.43 | 18.2 |
| f0042 | 265 | 164 | 0.01 | morning:11 | 3.42 | 17.7 |
| f0043 | 29 | 483 | 11.73 | morning:7 | 27.19 | 15.6 |
| f0046 | 354 | 493 | 0.07 | morning:22 | 3.01 | 16.0 |
| f0056 | 511 | 186 | 0.12 | morning:90 | 3.80 | 27.3 |
| f0058 | 143 | 255 | 1.51 | morning:0 | 2.11 | 28.8 |
| f0061 | 474 | 496 | 0.19 | morning:2 | 3.18 | 19.0 |
| f0068 | 470 | 246 | 0.22 | morning:0 | 3.45 | 15.5 |
| f0069 | 389 | 206 | 1.31 | morning:12 | 5.63 | 15.9 |
| f0069 | 508 | 270 | 0.35 | morning:91 | 2.32 | 15.9 |
| f0069 | 262 | 363 | 0.27 | morning:11 | 3.22 | 15.9 |
| f0069 | 422 | 259 | 0.04 | morning:12 | 1.87 | 15.9 |
| f0069 | 510 | 313 | 0.02 | morning:91 | 2.26 | 15.9 |
| f0072 | 416 | 307 | 5.21 | morning:2 | 1.03 | 53.6 |
| f0072 | 428 | 324 | 5.03 | morning:2 | 1.14 | 53.6 |
| f0072 | 150 | 411 | 0.13 | morning:21 | 2.77 | 53.6 |
| f0073 | 347 | 320 | 4.10 | morning:2 | 1.01 | 53.6 |
| f0081 | 279 | 169 | 0.74 | noon:0 | 1.46 | 48.3 |
| f0096 | 244 | 194 | 1.28 | noon:0 | 5.52 | 48.3 |
| f0097 | 117 | 248 | 2.44 | noon:0 | 5.65 | 51.7 |
| f0102 | 201 | 513 | 0.98 | noon:5 | 5.66 | 24.7 |
| f0104 | 226 | 562 | 0.31 | noon:5 | 5.39 | 25.4 |
| f0107 | 325 | 598 | 3.38 | noon:17 | 7.79 | 26.3 |
| f0116 | 164 | 469 | 0.63 | noon:5 | 5.43 | 29.2 |
| f0117 | 209 | 392 | 2.51 | noon:0 | 5.63 | 20.0 |
| f0121 | 177 | 590 | 0.40 | noon:17 | 8.53 | 17.4 |
| f0126 | 270 | 231 | 0.25 | noon:0 | 5.72 | 18.3 |
| f0126 | 320 | 39 | 0.19 | noon:0 | 15.20 | 18.3 |
| f0139 | 70 | 495 | 1.29 | noon:0 | 4.95 | 26.1 |
| f0140 | 406 | 574 | 0.60 | noon:17 | 8.40 | 26.1 |
| f0142 | 505 | 177 | 0.32 | noon:18 | 2.01 | 28.9 |
| f0143 | 316 | 247 | 0.69 | noon:0 | 0.76 | 29.7 |
| f0143 | 302 | 422 | 0.51 | noon:0 | 5.68 | 29.7 |
| f0144 | 263 | 360 | 0.07 | noon:18 | 1.73 | 18.2 |
| f0146 | 421 | 547 | 1.36 | noon:17 | 7.79 | 18.6 |
| f0150 | 209 | 206 | 0.01 | noon:17 | 7.88 | 14.1 |
| f0151 | 371 | 267 | 0.67 | noon:18 | 1.50 | 14.8 |
| f0152 | 237 | 244 | 0.03 | noon:18 | 1.44 | 14.6 |
| f0157 | 340 | 183 | 1.67 | noon:0 | 1.49 | 46.4 |
| f0160 | 231 | 552 | 0.99 | afternoon:17 | 4.00 | 50.0 |
| f0161 | 206 | 547 | 1.64 | afternoon:17 | 4.48 | 48.9 |
| f0162 | 206 | 535 | 2.75 | afternoon:17 | 4.51 | 47.5 |
| f0163 | 118 | 497 | 1.07 | afternoon:17 | 4.25 | 45.1 |
| f0174 | 263 | 359 | 0.02 | afternoon:13 | 4.39 | 26.7 |
| f0176 | 107 | 176 | 0.23 | afternoon:4 | 2.73 | 26.5 |
| f0179 | 241 | 594 | 0.60 | afternoon:17 | 3.58 | 27.4 |
| f0187 | 167 | 311 | 1.78 | afternoon:18 | 1.07 | 11.2 |
| f0189 | 293 | 270 | 0.03 | afternoon:13 | 5.93 | 11.2 |
| f0190 | 137 | 441 | 0.55 | afternoon:11 | 3.19 | 9.8 |
| f0193 | 394 | 518 | 0.06 | afternoon:17 | 55.88 | 6.7 |
| f0196 | 354 | 501 | 1.65 | afternoon:17 | 57.83 | 5.9 |
| f0196 | 299 | 620 | 1.04 | afternoon:17 | 63.95 | 5.9 |
| f0197 | 119 | 567 | 4.05 | afternoon:17 | 52.44 | 5.8 |
| f0197 | 32 | 546 | 0.84 | afternoon:11 | 47.53 | 5.8 |
| f0202 | 508 | 622 | 0.88 | afternoon:12 | 2.97 | 26.6 |
| f0202 | 315 | 272 | 0.04 | afternoon:9 | 2.71 | 26.6 |
| f0203 | 183 | 416 | 0.08 | afternoon:13 | 4.79 | 18.1 |
| f0204 | 378 | 364 | 0.22 | afternoon:5 | 2.35 | 18.6 |
| f0205 | 492 | 408 | 5.05 | afternoon:16 | 0.64 | 17.6 |
| f0205 | 330 | 279 | 0.15 | afternoon:9 | 2.94 | 17.6 |
| f0207 | 259 | 568 | 0.44 | afternoon:17 | 6.71 | 17.7 |
| f0208 | 329 | 226 | 1.31 | afternoon:3 | 0.59 | 14.5 |
| f0210 | 263 | 377 | 1.29 | afternoon:5 | 2.32 | 14.5 |
| f0210 | 104 | 429 | 0.06 | afternoon:9 | 2.81 | 14.5 |
| f0212 | 247 | 295 | 1.28 | afternoon:13 | 4.84 | 14.8 |
| f0213 | 2 | 578 | 0.79 | afternoon:1 | 2.34 | 48.4 |
| f0213 | 325 | 372 | 0.44 | afternoon:10 | 2.68 | 48.4 |

### (a0) and (c) answers

| frame | category | y | x | score | nearest site | dist (AT) |
|---|---|---|---|---|---|---|
| f0008 | a0_boxed_site | 163 | 431 | 0.70 | morning:9 | 0.184 |
| f0009 | c_unregistered | 380 | 524 | 0.84 |  |  |
| f0010 | c_unregistered | 186 | 220 | 0.67 |  |  |
| f0075 | c_unregistered | 102 | 317 | 1.77 |  |  |
| f0075 | c_unregistered | 119 | 328 | 0.72 |  |  |
| f0216 | c_unregistered | 280 | 425 | 4.56 |  |  |
| f0217 | c_unregistered | 509 | 286 | 5.51 |  |  |

## 3. Misses per physical object

149 missed boxes in total; 127 on a layout site, 22 on boxes without a site (morning:NO_SITE 2, morning:SLIP 3, noon:NO_SITE 3, afternoon:NO_SITE 14). Pseudo-rows are not sites and are not counted among them. Cumulative share is of all missed boxes. Full table: `account_g_two2_objects.tsv`.

| session | site | class | boxes | missed | of which displaced boxes | cum. share | med half-size missed px | med half-size found px |
|---|---|---|---|---|---|---|---|---|
| morning | morning:10 (110) | at_metal | 50 | 27 | 0 | 0.18 | 7.746 | 11.990 |
| noon | noon:1 (201) | ap_plastic | 39 | 15 | 0 | 0.28 | 2.739 | 6.084 |
| noon | noon:15 (215) | ap_metal | 27 | 15 | 0 | 0.38 | 5.477 | 4.717 |
| morning | morning:9 (109) | at_plastic | 52 | 6 | 1 | 0.42 | 7.373 | 12.718 |
| noon | noon:2 (202) | ap_plastic | 30 | 5 | 0 | 0.46 | 2.500 | 5.477 |
| morning | morning:21 (121) | ap_metal | 6 | 4 | 0 | 0.48 | 8.291 | 8.873 |
| noon | noon:0 (200) | ap_metal | 27 | 4 | 0 | 0.51 | 2.475 | 5.500 |
| noon | noon:3 (203) | ap_plastic | 39 | 4 | 0 | 0.54 | 3.491 | 5.979 |
| afternoon | afternoon:14 (314) | ap_plastic | 29 | 4 | 0 | 0.56 | 5.489 | 12.550 |
| morning | morning:8 (108) | at_plastic | 52 | 3 | 1 | 0.58 | 8.216 | 10.223 |
| morning | morning:18 (118) | ap_metal | 9 | 3 | 0 | 0.60 | 6.745 | 9.709 |
| afternoon | afternoon:2 (302) | ap_plastic | 20 | 3 | 0 | 0.62 | 2.500 | 5.196 |
| morning | morning:6 (106) | at_plastic | 45 | 2 | 0 | 0.64 | 7.615 | 10.247 |
| morning | morning:11 (111) | at_metal | 48 | 2 | 0 | 0.65 | 8.464 | 10.494 |
| noon | noon:4 (204) | ap_plastic | 39 | 2 | 0 | 0.66 | 4.737 | 6.982 |
| noon | noon:18 (218) | ap_plastic | 2 | 2 | 0 | 0.68 | 3.514 |  |
| noon | noon:20 (220) | ap_metal | 2 | 2 | 0 | 0.69 | 1.984 |  |
| afternoon | afternoon:0 (300) | ap_plastic | 13 | 2 | 0 | 0.70 | 4.987 | 5.477 |
| afternoon | afternoon:3 (303) | at_plastic | 14 | 2 | 0 | 0.72 | 7.932 | 10.986 |
| afternoon | afternoon:8 (308) | ap_metal | 14 | 2 | 0 | 0.73 | 4.608 | 5.000 |
| afternoon | afternoon:9 (309) | at_plastic | 28 | 2 | 0 | 0.74 | 3.921 | 7.123 |
| afternoon | afternoon:10 (310) | at_plastic | 22 | 2 | 0 | 0.76 | 4.123 | 6.925 |
| afternoon | afternoon:11 (311) | at_plastic | 31 | 2 | 0 | 0.77 | 4.077 | 8.660 |
| afternoon | afternoon:13 (313) | at_plastic | 31 | 2 | 0 | 0.79 | 4.282 | 8.944 |
| afternoon | afternoon:20 (320) | ap_metal | 7 | 2 | 0 | 0.80 | 4.722 | 5.408 |
| morning | morning:2 (102) | at_plastic | 47 | 1 | 1 | 0.81 | 4.873 | 10.886 |
| morning | morning:7 (107) | at_plastic | 45 | 1 | 0 | 0.81 | 8.485 | 9.082 |
| morning | morning:12 (112) | ap_plastic | 15 | 1 | 0 | 0.82 | 7.348 | 7.024 |
| noon | noon:9 (209) | at_plastic | 42 | 1 | 0 | 0.83 | 5.050 | 9.487 |
| noon | noon:13 (213) | at_plastic | 41 | 1 | 0 | 0.83 | 5.745 | 10.210 |
| afternoon | afternoon:1 (301) | ap_plastic | 11 | 1 | 0 | 0.84 | 4.243 | 4.872 |
| afternoon | afternoon:15 (315) | at_metal | 32 | 1 | 0 | 0.85 | 7.348 | 7.211 |
| afternoon | afternoon:19 (319) | ap_plastic | 1 | 1 | 0 | 0.85 | 6.124 |  |
| morning | NO_SITE (pseudo-row) | - | 23 | 2 | | | | |
| morning | SLIP (pseudo-row) | - | 3 | 3 | | | | |
| noon | NO_SITE (pseudo-row) | - | 30 | 3 | | | | |
| afternoon | NO_SITE (pseudo-row) | - | 38 | 14 | | | | |

Sites with at least one miss: 33 of 60. Sites never missed: 27.

### Concentration of the misses on sites (pseudo-rows excluded)

The 20 sites with most misses carry 109 of the 149 misses (0.73); top 3: 57, top 5: 68, top 10: 87.

Among these 20 sites, number of sites by number of misses: 1 site with 27, 2 sites with 15, 1 site with 6, 1 site with 5, 4 sites with 4, 3 sites with 3, 8 sites with 2.

Top 20: morning:10 27, noon:1 15, noon:15 15, morning:9 6, noon:2 5, morning:21 4, noon:0 4, noon:3 4, afternoon:14 4, morning:8 3, morning:18 3, afternoon:2 3, morning:6 2, morning:11 2, noon:4 2, noon:18 2, noon:20 2, afternoon:0 2, afternoon:3 2, afternoon:8 2.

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
| morning | AP | 12 | 9 | 4 | morning:21 (4) | 0.67 | 3 |
| noon | AP | 52 | 49 | 8 | noon:15 (15) | 0.67 | 3 |
| afternoon | AP | 22 | 14 | 8 | afternoon:14 (3) | 0.36 | 8 |
| all | AP | 86 | 72 | 20 | noon:15 (15) | 0.41 | 14 |
| morning | AT | 43 | 41 | 7 | morning:10 (27) | 0.81 | 2 |
| noon | AT | 2 | 2 | 2 | noon:13 (1) | 1.00 | 0 |
| afternoon | AT | 18 | 12 | 8 | afternoon:13 (2) | 0.33 | 6 |
| all | AT | 63 | 55 | 17 | morning:10 (27) | 0.56 | 8 |

By box class (fine):

| session | box class | missed | distinct sites |
|---|---|---|---|
| morning | ap_metal | 10 | 3 |
| morning | ap_plastic | 2 | 1 |
| morning | at_metal | 31 | 3 |
| morning | at_plastic | 12 | 4 |
| noon | ap_metal | 20 | 3 |
| noon | ap_plastic | 32 | 7 |
| noon | at_metal | 0 | 0 |
| noon | at_plastic | 2 | 2 |
| afternoon | ap_metal | 10 | 2 |
| afternoon | ap_plastic | 12 | 7 |
| afternoon | at_metal | 0 | 0 |
| afternoon | at_plastic | 18 | 8 |
