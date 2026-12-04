# Implants: run `final_r3` (2026-11-29)

Instrument: work/r3/tests/instruments.py (doc string). Found = an answer above threshold assigned to the implant (implants appended to the boxes as squares of half-side r, +-2 px, one-to-one, best score first). c = 0: thermal rows from set imp_th_0 (therm_arclen grey, nothing added), visible rows from set dev (frame unchanged), scored against the same implant places. q_V = fitted probability that a mine shows in the visible image (median over frames of q[:,0].max()); q_Th = q[:,1].max(). Real boxes: AP missed / AT missed / FA (usual scoring, implants ignored); FA_ext = answers on neither a box nor an implant.

## thermal, AT size, random placement

| c | frames | placed | share found (all) | morning | noon | afternoon | q_V med | q_Th med | real AP/AT missed, FA | FA_ext |
|---|---|---|---|---|---|---|---|---|---|---|
| +0 | 73 | 292 | 0.00 (0) | 0.00 (0/100) | 0.00 (0/112) | 0.00 (0/80) | 0.9466 | 0.689 | 30 / 25 / 43 | 43 |
| +4 | 73 | 292 | 0.01 (2) | 0.01 (1/100) | 0.00 (0/112) | 0.01 (1/80) | 0.9474 | 0.684 | 29 / 26 / 47 | 45 |
| +8 | 73 | 292 | 0.25 (73) | 0.22 (22/100) | 0.22 (25/112) | 0.33 (26/80) | 0.9341 | 0.704 | 26 / 27 / 114 | 41 |
| +16 | 73 | 292 | 0.66 (193) | 0.78 (78/100) | 0.61 (68/112) | 0.59 (47/80) | 0.8082 | 0.718 | 27 / 21 / 260 | 67 |
| +32 | 73 | 292 | 0.77 (225) | 0.92 (92/100) | 0.66 (74/112) | 0.74 (59/80) | 0.7607 | 0.724 | 26 / 18 / 306 | 81 |
| -8 | 73 | 292 | 0.22 (64) | 0.13 (13/100) | 0.18 (20/112) | 0.39 (31/80) | 0.9350 | 0.704 | 28 / 25 / 103 | 39 |
| -16 | 73 | 292 | 0.66 (193) | 0.76 (76/100) | 0.62 (69/112) | 0.60 (48/80) | 0.8373 | 0.717 | 27 / 23 / 252 | 59 |

Half-detection contrast (c at share 0.5, interpolated linearly in log2|c|, from 0 to the first c linearly): warm all 12.2; warm morning 11.3; warm noon 13.2; warm afternoon 12.7; cold all 12.4; cold morning 12.0; cold noon 13.3; cold afternoon 11.5

## thermal, AT size, slot placement

| c | frames | placed | share found (all) | morning | noon | afternoon | q_V med | q_Th med | real AP/AT missed, FA | FA_ext |
|---|---|---|---|---|---|---|---|---|---|---|
| +0 | 70 | 256 | 0.00 (1) | 0.00 (0/94) | 0.00 (0/96) | 0.02 (1/66) | 0.9472 | 0.694 | 30 / 25 / 43 | 42 |
| +8 | 70 | 256 | 0.27 (70) | 0.31 (29/94) | 0.24 (23/96) | 0.27 (18/66) | 0.9348 | 0.705 | 27 / 26 / 115 | 45 |
| +16 | 70 | 256 | 0.64 (164) | 0.81 (76/94) | 0.54 (52/96) | 0.55 (36/66) | 0.8464 | 0.715 | 27 / 22 / 232 | 68 |
| +32 | 70 | 256 | 0.79 (203) | 0.97 (91/94) | 0.69 (66/96) | 0.70 (46/66) | 0.7965 | 0.727 | 23 / 16 / 292 | 89 |

Half-detection contrast (c at share 0.5, interpolated linearly in log2|c|, from 0 to the first c linearly): warm all 12.3; warm morning 10.4; warm noon 14.5; warm afternoon 14.3

## thermal, AP size, random placement

| c | frames | placed | share found (all) | morning | noon | afternoon | q_V med | q_Th med | real AP/AT missed, FA | FA_ext |
|---|---|---|---|---|---|---|---|---|---|---|
| +0 | 73 | 292 | 0.00 (0) | 0.00 (0/100) | 0.00 (0/112) | 0.00 (0/80) | 0.9466 | 0.689 | 30 / 25 / 43 | 43 |
| +8 | 73 | 292 | 0.01 (4) | 0.00 (0/100) | 0.00 (0/112) | 0.05 (4/80) | 0.9468 | 0.684 | 30 / 25 / 49 | 45 |
| +16 | 73 | 292 | 0.14 (40) | 0.07 (7/100) | 0.08 (9/112) | 0.30 (24/80) | 0.9435 | 0.684 | 27 / 23 / 88 | 48 |
| +32 | 73 | 292 | 0.24 (69) | 0.21 (21/100) | 0.19 (21/112) | 0.34 (27/80) | 0.9393 | 0.684 | 27 / 25 / 121 | 52 |
| -16 | 73 | 292 | 0.10 (29) | 0.04 (4/100) | 0.01 (1/112) | 0.30 (24/80) | 0.9460 | 0.684 | 29 / 25 / 73 | 44 |

Half-detection contrast (c at share 0.5, interpolated linearly in log2|c|, from 0 to the first c linearly): warm all >32; warm morning >32; warm noon >32; warm afternoon >32; cold all >16; cold morning >16; cold noon >16; cold afternoon >16

## thermal, AP size, slot placement

| c | frames | placed | share found (all) | morning | noon | afternoon | q_V med | q_Th med | real AP/AT missed, FA | FA_ext |
|---|---|---|---|---|---|---|---|---|---|---|
| +0 | 70 | 256 | 0.00 (1) | 0.00 (0/94) | 0.00 (0/96) | 0.02 (1/66) | 0.9472 | 0.694 | 30 / 25 / 43 | 42 |

Half-detection contrast (c at share 0.5, interpolated linearly in log2|c|, from 0 to the first c linearly): 

## visible, AT size, random placement

| c | frames | placed | share found (all) | morning | noon | afternoon | q_V med | q_Th med | real AP/AT missed, FA | FA_ext |
|---|---|---|---|---|---|---|---|---|---|---|
| +0 | 73 | 292 | 0.00 (0) | 0.00 (0/100) | 0.00 (0/112) | 0.00 (0/80) | 0.9422 | 0.695 | 31 / 17 / 47 | 47 |
| +4 | 73 | 292 | 0.00 (0) | 0.00 (0/100) | 0.00 (0/112) | 0.00 (0/80) | 0.9444 | 0.695 | 32 / 16 / 44 | 44 |
| +8 | 73 | 292 | 0.19 (55) | 0.54 (54/100) | 0.01 (1/112) | 0.00 (0/80) | 0.9459 | 0.685 | 30 / 18 / 102 | 47 |
| +16 | 73 | 292 | 0.74 (217) | 0.79 (79/100) | 0.70 (78/112) | 0.75 (60/80) | 0.9472 | 0.651 | 28 / 22 / 264 | 47 |

Half-detection contrast (c at share 0.5, interpolated linearly in log2|c|, from 0 to the first c linearly): warm all 11.8; warm morning 7.6; warm noon 13.1; warm afternoon 12.7

## visible, AT size, slot placement

| c | frames | placed | share found (all) | morning | noon | afternoon | q_V med | q_Th med | real AP/AT missed, FA | FA_ext |
|---|---|---|---|---|---|---|---|---|---|---|
| +0 | 70 | 256 | 0.00 (1) | 0.00 (0/94) | 0.00 (0/96) | 0.02 (1/66) | 0.9456 | 0.699 | 31 / 17 / 47 | 46 |
| +8 | 70 | 256 | 0.30 (78) | 0.73 (69/94) | 0.03 (3/96) | 0.09 (6/66) | 0.9456 | 0.685 | 30 / 16 / 134 | 56 |
| +16 | 70 | 256 | 0.88 (225) | 0.95 (89/94) | 0.81 (78/96) | 0.88 (58/66) | 0.9477 | 0.665 | 21 / 16 / 299 | 74 |

Half-detection contrast (c at share 0.5, interpolated linearly in log2|c|, from 0 to the first c linearly): warm all 10.1; warm morning 5.4; warm noon 12.1; warm afternoon 11.5

## visible, AP size, random placement

| c | frames | placed | share found (all) | morning | noon | afternoon | q_V med | q_Th med | real AP/AT missed, FA | FA_ext |
|---|---|---|---|---|---|---|---|---|---|---|
| +0 | 73 | 292 | 0.00 (0) | 0.00 (0/100) | 0.00 (0/112) | 0.00 (0/80) | 0.9422 | 0.695 | 31 / 17 / 47 | 47 |
| +8 | 73 | 292 | 0.05 (15) | 0.13 (13/100) | 0.00 (0/112) | 0.03 (2/80) | 0.9440 | 0.690 | 34 / 18 / 55 | 40 |
| +16 | 73 | 292 | 0.70 (204) | 0.65 (65/100) | 0.78 (87/112) | 0.65 (52/80) | 0.9455 | 0.690 | 29 / 21 / 262 | 58 |

Half-detection contrast (c at share 0.5, interpolated linearly in log2|c|, from 0 to the first c linearly): warm all 12.9; warm morning 13.1; warm noon 12.5; warm afternoon 13.5

## visible, AP size, slot placement

| c | frames | placed | share found (all) | morning | noon | afternoon | q_V med | q_Th med | real AP/AT missed, FA | FA_ext |
|---|---|---|---|---|---|---|---|---|---|---|
| +0 | 70 | 256 | 0.00 (1) | 0.00 (0/94) | 0.00 (0/96) | 0.02 (1/66) | 0.9456 | 0.699 | 31 / 17 / 47 | 46 |

Half-detection contrast (c at share 0.5, interpolated linearly in log2|c|, from 0 to the first c linearly): 

