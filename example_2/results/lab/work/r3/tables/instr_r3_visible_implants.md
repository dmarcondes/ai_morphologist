# Implants: run `final_r3` (2026-11-29)

Instrument: work/r3/tests/instruments.py (doc string). Found = an answer above threshold assigned to the implant (implants appended to the boxes as squares of half-side r, +-2 px, one-to-one, best score first). c = 0: thermal rows from set imp_th_0 (therm_arclen grey, nothing added), visible rows from set dev (frame unchanged), scored against the same implant places. q_V = fitted probability that a mine shows in the visible image (median over frames of q[:,0].max()); q_Th = q[:,1].max(). Real boxes: AP missed / AT missed / FA (usual scoring, implants ignored); FA_ext = answers on neither a box nor an implant.

## thermal, AT size, random placement

| c | frames | placed | share found (all) | morning | noon | afternoon | q_V med | q_Th med | real AP/AT missed, FA | FA_ext |
|---|---|---|---|---|---|---|---|---|---|---|
| +0 | 73 | 292 | 0.00 (0) | 0.00 (0/100) | 0.00 (0/112) | 0.00 (0/80) | 0.9466 | 0.689 | 29 / 26 / 41 | 41 |
| +4 | 73 | 292 | 0.01 (2) | 0.01 (1/100) | 0.00 (0/112) | 0.01 (1/80) | 0.9474 | 0.684 | 29 / 26 / 46 | 44 |
| +8 | 73 | 292 | 0.23 (67) | 0.21 (21/100) | 0.21 (24/112) | 0.28 (22/80) | 0.9341 | 0.704 | 26 / 25 / 118 | 51 |
| +16 | 73 | 292 | 0.53 (155) | 0.63 (63/100) | 0.52 (58/112) | 0.42 (34/80) | 0.8082 | 0.718 | 27 / 21 / 263 | 108 |
| +32 | 73 | 292 | 0.56 (164) | 0.65 (65/100) | 0.53 (59/112) | 0.50 (40/80) | 0.7607 | 0.724 | 27 / 18 / 308 | 144 |
| -8 | 73 | 292 | 0.20 (57) | 0.15 (15/100) | 0.16 (18/112) | 0.30 (24/80) | 0.9350 | 0.704 | 28 / 25 / 104 | 47 |
| -16 | 73 | 292 | 0.53 (156) | 0.62 (62/100) | 0.53 (59/112) | 0.44 (35/80) | 0.8373 | 0.717 | 28 / 23 / 252 | 96 |

Half-detection contrast (c at share 0.5, interpolated linearly in log2|c|, from 0 to the first c linearly): warm all 14.9; warm morning 12.9; warm noon 15.4; warm afternoon 32.0; cold all 14.9; cold morning 13.4; cold noon 15.2; cold afternoon >16

## thermal, AT size, slot placement

| c | frames | placed | share found (all) | morning | noon | afternoon | q_V med | q_Th med | real AP/AT missed, FA | FA_ext |
|---|---|---|---|---|---|---|---|---|---|---|
| +0 | 70 | 256 | 0.00 (1) | 0.00 (0/94) | 0.00 (0/96) | 0.02 (1/66) | 0.9472 | 0.694 | 29 / 26 / 41 | 40 |
| +4 | 70 | 256 | 0.02 (4) | 0.01 (1/94) | 0.00 (0/96) | 0.05 (3/66) | 0.9477 | 0.699 | 29 / 27 / 45 | 41 |
| +8 | 70 | 256 | 0.23 (58) | 0.24 (23/94) | 0.21 (20/96) | 0.23 (15/66) | 0.9348 | 0.705 | 27 / 25 / 112 | 54 |
| +16 | 70 | 256 | 0.47 (120) | 0.53 (50/94) | 0.43 (41/96) | 0.44 (29/66) | 0.8464 | 0.715 | 28 / 23 / 225 | 105 |
| +32 | 70 | 256 | 0.55 (140) | 0.63 (59/94) | 0.53 (51/96) | 0.45 (30/66) | 0.7965 | 0.727 | 24 / 16 / 294 | 154 |
| -8 | 70 | 256 | 0.20 (50) | 0.18 (17/94) | 0.19 (18/96) | 0.23 (15/66) | 0.9380 | 0.707 | 27 / 26 / 98 | 48 |
| -16 | 70 | 256 | 0.52 (132) | 0.53 (50/94) | 0.57 (55/96) | 0.41 (27/66) | 0.8376 | 0.721 | 25 / 21 / 248 | 116 |

Half-detection contrast (c at share 0.5, interpolated linearly in log2|c|, from 0 to the first c linearly): warm all 21.1; warm morning 14.8; warm noon 26.0; warm afternoon >32; cold all 15.5; cold morning 15.0; cold noon 14.0; cold afternoon >16

## thermal, AP size, random placement

| c | frames | placed | share found (all) | morning | noon | afternoon | q_V med | q_Th med | real AP/AT missed, FA | FA_ext |
|---|---|---|---|---|---|---|---|---|---|---|
| +0 | 73 | 292 | 0.00 (0) | 0.00 (0/100) | 0.00 (0/112) | 0.00 (0/80) | 0.9466 | 0.689 | 29 / 26 / 41 | 41 |
| +4 | 73 | 292 | 0.00 (0) | 0.00 (0/100) | 0.00 (0/112) | 0.00 (0/80) | 0.9469 | 0.687 | 29 / 26 / 44 | 44 |
| +8 | 73 | 292 | 0.01 (4) | 0.00 (0/100) | 0.00 (0/112) | 0.05 (4/80) | 0.9468 | 0.684 | 29 / 26 / 47 | 43 |

Half-detection contrast (c at share 0.5, interpolated linearly in log2|c|, from 0 to the first c linearly): warm all >8; warm morning >8; warm noon >8; warm afternoon >8

## thermal, AP size, slot placement

| c | frames | placed | share found (all) | morning | noon | afternoon | q_V med | q_Th med | real AP/AT missed, FA | FA_ext |
|---|---|---|---|---|---|---|---|---|---|---|
| +0 | 70 | 256 | 0.00 (1) | 0.00 (0/94) | 0.00 (0/96) | 0.02 (1/66) | 0.9472 | 0.694 | 29 / 26 / 41 | 40 |

Half-detection contrast (c at share 0.5, interpolated linearly in log2|c|, from 0 to the first c linearly): 

## visible, AT size, random placement

| c | frames | placed | share found (all) | morning | noon | afternoon | q_V med | q_Th med | real AP/AT missed, FA | FA_ext |
|---|---|---|---|---|---|---|---|---|---|---|
| +0 | 73 | 292 | 0.00 (0) | 0.00 (0/100) | 0.00 (0/112) | 0.00 (0/80) | 0.9422 | 0.695 | 31 / 17 / 48 | 48 |
| +4 | 73 | 292 | 0.00 (0) | 0.00 (0/100) | 0.00 (0/112) | 0.00 (0/80) | 0.9444 | 0.695 | 32 / 17 / 43 | 43 |
| +8 | 73 | 292 | 0.19 (55) | 0.54 (54/100) | 0.01 (1/112) | 0.00 (0/80) | 0.9459 | 0.685 | 30 / 19 / 103 | 48 |
| +16 | 73 | 292 | 0.74 (217) | 0.79 (79/100) | 0.70 (78/112) | 0.75 (60/80) | 0.9472 | 0.651 | 29 / 22 / 264 | 47 |

Half-detection contrast (c at share 0.5, interpolated linearly in log2|c|, from 0 to the first c linearly): warm all 11.8; warm morning 7.6; warm noon 13.1; warm afternoon 12.7

## visible, AT size, slot placement

| c | frames | placed | share found (all) | morning | noon | afternoon | q_V med | q_Th med | real AP/AT missed, FA | FA_ext |
|---|---|---|---|---|---|---|---|---|---|---|
| +0 | 70 | 256 | 0.00 (1) | 0.00 (0/94) | 0.00 (0/96) | 0.02 (1/66) | 0.9456 | 0.699 | 31 / 17 / 48 | 47 |
| +4 | 70 | 256 | 0.03 (7) | 0.05 (5/94) | 0.00 (0/96) | 0.03 (2/66) | 0.9456 | 0.701 | 30 / 17 / 49 | 42 |
| +8 | 70 | 256 | 0.30 (78) | 0.73 (69/94) | 0.03 (3/96) | 0.09 (6/66) | 0.9456 | 0.685 | 31 / 16 / 134 | 56 |
| +16 | 70 | 256 | 0.88 (225) | 0.95 (89/94) | 0.81 (78/96) | 0.88 (58/66) | 0.9477 | 0.665 | 22 / 16 / 296 | 71 |

Half-detection contrast (c at share 0.5, interpolated linearly in log2|c|, from 0 to the first c linearly): warm all 10.1; warm morning 6.3; warm noon 12.1; warm afternoon 11.5

## visible, AP size, random placement

| c | frames | placed | share found (all) | morning | noon | afternoon | q_V med | q_Th med | real AP/AT missed, FA | FA_ext |
|---|---|---|---|---|---|---|---|---|---|---|
| +0 | 73 | 292 | 0.00 (0) | 0.00 (0/100) | 0.00 (0/112) | 0.00 (0/80) | 0.9422 | 0.695 | 31 / 17 / 48 | 48 |

Half-detection contrast (c at share 0.5, interpolated linearly in log2|c|, from 0 to the first c linearly): 

## visible, AP size, slot placement

| c | frames | placed | share found (all) | morning | noon | afternoon | q_V med | q_Th med | real AP/AT missed, FA | FA_ext |
|---|---|---|---|---|---|---|---|---|---|---|
| +0 | 70 | 256 | 0.00 (1) | 0.00 (0/94) | 0.00 (0/96) | 0.02 (1/66) | 0.9456 | 0.699 | 31 / 17 / 48 | 47 |

Half-detection contrast (c at share 0.5, interpolated linearly in log2|c|, from 0 to the first c linearly): 

