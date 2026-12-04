# Error account vs session layouts: `work/r3/runs/final_r3/dev.npz`

Threshold: per-frame <fid>_thr. Evaluation: work/lib/evalmines.py count(). Layout: work/r3/layout/layouts.pkl (repaired) (built from the boxes; analysis only). Tolerance for "on a site": 0.5 x frame AT size (layout-predicted).

## 1. Error counts

| | AP missed | AT missed | answers on no box | total |
|---|---|---|---|---|
| morning | 19 | 42 | 64 | 125 |
| noon | 50 | 2 | 29 | 81 |
| afternoon | 21 | 17 | 49 | 87 |
| all | 90 | 61 | 142 | 293 |

## 2. Answers on no box, by layout category

| category | morning | noon | afternoon | all |
|---|---|---|---|---|
| (a) on a boxed-elsewhere site unboxed in this frame, site boxed in >= 5 frames | 16 | 1 | 21 | 38 |
| (a) on a boxed-elsewhere site unboxed in this frame, site boxed in < 5 frames | 19 | 7 | 0 | 26 |
| (ap) on a probable never-boxed site | 8 | 0 | 0 | 8 |
| (a0) near a site that is boxed in this frame (off-box / duplicate) | 0 | 0 | 0 | 0 |
| (b) on no site of the layout | 19 | 21 | 26 | 66 |
| (c) frame not registered | 2 | 0 | 2 | 4 |

In registered frames: 138 answers on no box; 64 of them on a boxed-elsewhere site unboxed in that frame, 8 on a probable never-boxed site; 72 within 0.5 AT of some site.

### (a), (ap) answers on unboxed sites, by site

| site | kind | class | boxed in frames | answers | frames |
|---|---|---|---|---|---|
| morning:16 (116) | boxed | ap_metal | 4 | 17 | f0006 f0017 f0019 f0020 f0021 f0023 f0026 f0030 f0032 f0038 f0056 f0057 f0058 f0063 f0065 f0071 f0072 |
| afternoon:16 (316) | boxed | ap_metal | 13 | 12 | f0183 f0184 f0185 f0188 f0189 f0190 f0203 f0206 f0207 f0208 f0209 f0211 |
| noon:20 (220) | boxed | ap_metal | 2 | 7 | f0078 f0080 f0081 f0095 f0113 f0143 f0156 |
| morning:18 (118) | boxed | ap_metal | 9 | 6 | f0020 f0030 f0057 f0058 f0059 f0063 |
| morning:5 (105) | boxed | at_plastic | 44 | 5 | f0043 f0066 f0067 f0068 f0070 |
| morning:90 (190) | probable_unboxed | unknown | 0 | 4 | f0021 f0029 f0035 f0048 |
| morning:91 (191) | probable_unboxed | unknown | 0 | 4 | f0027 f0030 f0057 f0058 |
| morning:21 (121) | boxed | ap_metal | 6 | 3 | f0021 f0056 f0057 |
| morning:22 (122) | boxed | ap_metal | 3 | 2 | f0072 f0074 |
| afternoon:3 (303) | boxed | at_plastic | 14 | 2 | f0187 f0190 |
| afternoon:17 (317) | boxed | ap_plastic | 13 | 2 | f0207 f0211 |
| afternoon:20 (320) | boxed | ap_metal | 7 | 2 | f0171 f0172 |
| morning:6 (106) | boxed | at_plastic | 45 | 1 | f0054 |
| morning:9 (109) | boxed | at_plastic | 52 | 1 | f0066 |
| noon:15 (215) | boxed | ap_metal | 27 | 1 | f0147 |
| afternoon:2 (302) | boxed | ap_plastic | 20 | 1 | f0183 |
| afternoon:5 (305) | boxed | at_plastic | 20 | 1 | f0187 |
| afternoon:8 (308) | boxed | ap_metal | 14 | 1 | f0188 |

### (b) answers on no site (listed individually)

| frame | y | x | score | nearest site | dist to nearest site (AT) | frame AT px |
|---|---|---|---|---|---|---|
| f0007 | 286 | 299 | 0.03 | morning:2 | 0.96 | 55.0 |
| f0014 | 406 | 188 | 0.13 | morning:12 | 5.44 | 25.1 |
| f0016 | 460 | 191 | 0.01 | morning:12 | 2.10 | 26.1 |
| f0019 | 440 | 207 | 0.13 | morning:12 | 2.10 | 27.1 |
| f0031 | 34 | 416 | 0.58 | morning:12 | 2.02 | 28.5 |
| f0031 | 4 | 63 | 0.03 | morning:21 | 3.74 | 28.5 |
| f0036 | 467 | 464 | 0.18 | morning:21 | 4.22 | 19.8 |
| f0037 | 379 | 283 | 0.09 | morning:0 | 2.21 | 19.7 |
| f0040 | 0 | 210 | 0.43 | morning:1 | 0.76 | 19.2 |
| f0042 | 0 | 135 | 0.29 | morning:4 | 2.41 | 17.7 |
| f0043 | 30 | 482 | 9.71 | morning:7 | 27.10 | 15.6 |
| f0046 | 354 | 493 | 0.20 | morning:22 | 3.01 | 16.0 |
| f0047 | 55 | 236 | 0.06 | morning:7 | 4.55 | 15.9 |
| f0060 | 80 | 542 | 0.09 | morning:12 | 5.13 | 28.4 |
| f0061 | 474 | 495 | 0.30 | morning:2 | 3.13 | 19.0 |
| f0069 | 389 | 206 | 0.05 | morning:12 | 5.63 | 15.9 |
| f0071 | 409 | 452 | 0.10 | morning:18 | 2.23 | 54.1 |
| f0072 | 415 | 307 | 3.18 | morning:2 | 1.01 | 53.6 |
| f0073 | 347 | 320 | 0.94 | morning:2 | 1.01 | 53.6 |
| f0081 | 279 | 169 | 1.02 | noon:0 | 1.46 | 48.3 |
| f0096 | 244 | 197 | 1.16 | noon:5 | 5.49 | 48.3 |
| f0097 | 117 | 248 | 2.34 | noon:0 | 5.65 | 51.7 |
| f0102 | 201 | 513 | 0.83 | noon:5 | 5.66 | 24.7 |
| f0104 | 226 | 562 | 0.08 | noon:5 | 5.39 | 25.4 |
| f0107 | 325 | 598 | 3.05 | noon:17 | 7.79 | 26.3 |
| f0116 | 164 | 469 | 0.43 | noon:5 | 5.43 | 29.2 |
| f0117 | 209 | 392 | 2.25 | noon:0 | 5.63 | 20.0 |
| f0121 | 177 | 590 | 0.22 | noon:17 | 8.53 | 17.4 |
| f0139 | 70 | 495 | 1.10 | noon:0 | 4.95 | 26.1 |
| f0140 | 406 | 574 | 0.32 | noon:17 | 8.40 | 26.1 |
| f0142 | 505 | 177 | 0.19 | noon:18 | 2.01 | 28.9 |
| f0143 | 322 | 240 | 0.63 | noon:0 | 0.74 | 29.7 |
| f0143 | 302 | 422 | 0.40 | noon:0 | 5.68 | 29.7 |
| f0144 | 493 | 264 | 0.20 | noon:14 | 1.90 | 18.2 |
| f0144 | 264 | 362 | 0.08 | noon:18 | 1.85 | 18.2 |
| f0146 | 421 | 547 | 2.87 | noon:17 | 7.79 | 18.6 |
| f0146 | 455 | 601 | 0.27 | noon:17 | 10.90 | 18.6 |
| f0151 | 368 | 266 | 0.77 | noon:18 | 1.65 | 14.8 |
| f0152 | 237 | 244 | 0.13 | noon:18 | 1.44 | 14.6 |
| f0157 | 340 | 183 | 1.41 | noon:0 | 1.49 | 46.4 |
| f0160 | 236 | 555 | 0.90 | afternoon:17 | 4.00 | 50.0 |
| f0161 | 210 | 524 | 1.47 | afternoon:17 | 4.03 | 48.9 |
| f0162 | 209 | 512 | 2.53 | afternoon:17 | 4.05 | 47.5 |
| f0163 | 123 | 495 | 0.85 | afternoon:17 | 4.14 | 45.1 |
| f0175 | 76 | 249 | 0.24 | afternoon:4 | 2.69 | 26.9 |
| f0175 | 76 | 51 | 0.01 | afternoon:0 | 2.70 | 26.9 |
| f0176 | 107 | 176 | 0.15 | afternoon:4 | 2.73 | 26.5 |
| f0179 | 241 | 594 | 0.49 | afternoon:17 | 3.58 | 27.4 |
| f0183 | 200 | 359 | 0.65 | afternoon:13 | 3.70 | 11.2 |
| f0187 | 167 | 311 | 1.72 | afternoon:18 | 1.07 | 11.2 |
| f0190 | 137 | 441 | 0.47 | afternoon:11 | 3.19 | 9.8 |
| f0196 | 354 | 501 | 1.16 | afternoon:17 | 57.83 | 5.9 |
| f0196 | 299 | 620 | 0.54 | afternoon:17 | 63.95 | 5.9 |
| f0197 | 122 | 571 | 4.21 | afternoon:17 | 53.20 | 5.8 |
| f0197 | 32 | 546 | 0.89 | afternoon:11 | 47.53 | 5.8 |
| f0202 | 508 | 622 | 0.90 | afternoon:12 | 2.97 | 26.6 |
| f0202 | 315 | 272 | 0.09 | afternoon:9 | 2.71 | 26.6 |
| f0205 | 492 | 408 | 4.79 | afternoon:16 | 0.64 | 17.6 |
| f0205 | 330 | 279 | 0.21 | afternoon:9 | 2.94 | 17.6 |
| f0207 | 259 | 568 | 0.51 | afternoon:17 | 6.71 | 17.7 |
| f0208 | 329 | 226 | 1.10 | afternoon:3 | 0.59 | 14.5 |
| f0210 | 263 | 377 | 1.34 | afternoon:5 | 2.32 | 14.5 |
| f0210 | 104 | 429 | 0.14 | afternoon:9 | 2.81 | 14.5 |
| f0212 | 247 | 295 | 1.16 | afternoon:13 | 4.84 | 14.8 |
| f0213 | 14 | 586 | 1.70 | afternoon:1 | 2.56 | 48.4 |
| f0213 | 326 | 368 | 0.25 | afternoon:10 | 2.75 | 48.4 |

### (a0) and (c) answers

| frame | category | y | x | score | nearest site | dist (AT) |
|---|---|---|---|---|---|---|
| f0009 | c_unregistered | 94 | 5 | 4.48 |  |  |
| f0075 | c_unregistered | 102 | 317 | 0.34 |  |  |
| f0216 | c_unregistered | 280 | 425 | 4.39 |  |  |
| f0217 | c_unregistered | 509 | 286 | 5.33 |  |  |

## 3. Misses per physical object

151 missed boxes in total; 127 on a layout site, 24 on boxes without a site (morning:NO_SITE 4, morning:SLIP 3, noon:NO_SITE 3, afternoon:NO_SITE 14). Pseudo-rows are not sites and are not counted among them. Cumulative share is of all missed boxes. Full table: `account_final_r3_objects.tsv`.

| session | site | class | boxes | missed | of which displaced boxes | cum. share | med half-size missed px | med half-size found px |
|---|---|---|---|---|---|---|---|---|
| morning | morning:10 (110) | at_metal | 50 | 28 | 0 | 0.19 | 8.246 | 11.608 |
| noon | noon:1 (201) | ap_plastic | 39 | 15 | 0 | 0.28 | 2.739 | 6.084 |
| noon | noon:15 (215) | ap_metal | 27 | 14 | 0 | 0.38 | 5.361 | 4.743 |
| morning | morning:12 (112) | ap_plastic | 15 | 10 | 0 | 0.44 | 6.362 | 7.500 |
| noon | noon:2 (202) | ap_plastic | 30 | 5 | 0 | 0.48 | 2.500 | 5.477 |
| morning | morning:6 (106) | at_plastic | 45 | 4 | 0 | 0.50 | 7.084 | 10.488 |
| noon | noon:0 (200) | ap_metal | 27 | 4 | 0 | 0.53 | 2.475 | 5.500 |
| morning | morning:9 (109) | at_plastic | 52 | 3 | 1 | 0.55 | 7.746 | 12.490 |
| morning | morning:18 (118) | ap_metal | 9 | 3 | 0 | 0.57 | 6.745 | 9.709 |
| noon | noon:3 (203) | ap_plastic | 39 | 3 | 0 | 0.59 | 3.742 | 5.948 |
| afternoon | afternoon:14 (314) | ap_plastic | 29 | 3 | 0 | 0.61 | 5.477 | 11.775 |
| afternoon | afternoon:20 (320) | ap_metal | 7 | 3 | 0 | 0.63 | 3.464 | 5.555 |
| morning | morning:11 (111) | at_metal | 48 | 2 | 0 | 0.64 | 8.449 | 10.494 |
| noon | noon:4 (204) | ap_plastic | 39 | 2 | 0 | 0.66 | 4.848 | 6.982 |
| noon | noon:18 (218) | ap_plastic | 2 | 2 | 0 | 0.67 | 3.514 |  |
| noon | noon:20 (220) | ap_metal | 2 | 2 | 0 | 0.68 | 1.984 |  |
| afternoon | afternoon:2 (302) | ap_plastic | 20 | 2 | 0 | 0.70 | 2.750 | 5.098 |
| afternoon | afternoon:3 (303) | at_plastic | 14 | 2 | 0 | 0.71 | 7.932 | 10.986 |
| afternoon | afternoon:8 (308) | ap_metal | 14 | 2 | 0 | 0.72 | 4.608 | 5.000 |
| afternoon | afternoon:9 (309) | at_plastic | 28 | 2 | 0 | 0.74 | 3.921 | 7.123 |
| afternoon | afternoon:10 (310) | at_plastic | 22 | 2 | 0 | 0.75 | 4.123 | 6.925 |
| afternoon | afternoon:11 (311) | at_plastic | 31 | 2 | 0 | 0.76 | 4.077 | 8.660 |
| afternoon | afternoon:13 (313) | at_plastic | 31 | 2 | 0 | 0.77 | 4.282 | 8.944 |
| morning | morning:2 (102) | at_plastic | 47 | 1 | 1 | 0.78 | 4.873 | 10.886 |
| morning | morning:7 (107) | at_plastic | 45 | 1 | 0 | 0.79 | 6.708 | 9.082 |
| morning | morning:8 (108) | at_plastic | 52 | 1 | 1 | 0.79 | 8.155 | 10.223 |
| morning | morning:16 (116) | ap_metal | 4 | 1 | 0 | 0.80 | 8.646 | 6.164 |
| noon | noon:9 (209) | at_plastic | 42 | 1 | 0 | 0.81 | 5.050 | 9.487 |
| noon | noon:13 (213) | at_plastic | 41 | 1 | 0 | 0.81 | 5.745 | 10.210 |
| afternoon | afternoon:0 (300) | ap_plastic | 13 | 1 | 0 | 0.82 | 4.975 | 5.239 |
| afternoon | afternoon:1 (301) | ap_plastic | 11 | 1 | 0 | 0.83 | 4.243 | 4.872 |
| afternoon | afternoon:15 (315) | at_metal | 32 | 1 | 0 | 0.83 | 7.348 | 7.211 |
| afternoon | afternoon:19 (319) | ap_plastic | 1 | 1 | 0 | 0.84 | 6.124 |  |
| morning | NO_SITE (pseudo-row) | - | 23 | 4 | | | | |
| morning | SLIP (pseudo-row) | - | 3 | 3 | | | | |
| noon | NO_SITE (pseudo-row) | - | 30 | 3 | | | | |
| afternoon | NO_SITE (pseudo-row) | - | 38 | 14 | | | | |

Sites with at least one miss: 33 of 60. Sites never missed: 27.

### Concentration of the misses on sites (pseudo-rows excluded)

The 20 sites with most misses carry 111 of the 151 misses (0.74); top 3: 57, top 5: 72, top 10: 89.

Among these 20 sites, number of sites by number of misses: 1 site with 28, 1 site with 15, 1 site with 14, 1 site with 10, 1 site with 5, 2 sites with 4, 5 sites with 3, 8 sites with 2.

Top 20: morning:10 28, noon:1 15, noon:15 14, morning:12 10, noon:2 5, morning:6 4, noon:0 4, morning:9 3, morning:18 3, noon:3 3, afternoon:14 3, afternoon:20 3, morning:11 2, noon:4 2, noon:18 2, noon:20 2, afternoon:2 2, afternoon:3 2, afternoon:8 2, afternoon:9 2.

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
| morning | AP | 19 | 15 | 4 | morning:12 (10) | 0.74 | 4 |
| noon | AP | 50 | 47 | 8 | noon:1 (15) | 0.68 | 3 |
| afternoon | AP | 21 | 13 | 8 | afternoon:20 (3) | 0.38 | 8 |
| all | AP | 90 | 75 | 20 | noon:1 (15) | 0.43 | 15 |
| morning | AT | 42 | 39 | 7 | morning:10 (28) | 0.81 | 3 |
| noon | AT | 2 | 2 | 2 | noon:13 (1) | 1.00 | 0 |
| afternoon | AT | 17 | 11 | 7 | afternoon:13 (2) | 0.35 | 6 |
| all | AT | 61 | 52 | 16 | morning:10 (28) | 0.56 | 9 |

By box class (fine):

| session | box class | missed | distinct sites |
|---|---|---|---|
| morning | ap_metal | 8 | 3 |
| morning | ap_plastic | 11 | 1 |
| morning | at_metal | 32 | 3 |
| morning | at_plastic | 10 | 4 |
| noon | ap_metal | 19 | 3 |
| noon | ap_plastic | 31 | 7 |
| noon | at_metal | 0 | 0 |
| noon | at_plastic | 2 | 2 |
| afternoon | ap_metal | 11 | 2 |
| afternoon | ap_plastic | 10 | 7 |
| afternoon | at_metal | 0 | 0 |
| afternoon | at_plastic | 17 | 7 |
