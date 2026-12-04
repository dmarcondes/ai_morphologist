# Implants: run `final_r2` (2026-11-28)

Instrument: work/r3/tests/instruments.py (doc string). Found = an answer above threshold assigned to the implant (implants appended to the boxes as squares of half-side r, +-2 px, one-to-one, best score first). c = 0: thermal rows from set imp_th_0 (therm_arclen grey, nothing added), visible rows from set dev (frame unchanged), scored against the same implant places. q_V = fitted probability that a mine shows in the visible image (median over frames of q[:,0].max()); q_Th = q[:,1].max(). Real boxes: AP missed / AT missed / FA (usual scoring, implants ignored); FA_ext = answers on neither a box nor an implant.

## thermal, AT size, random placement

| c | frames | placed | share found (all) | morning | noon | afternoon | q_V med | q_Th med | real AP/AT missed, FA | FA_ext |
|---|---|---|---|---|---|---|---|---|---|---|
| +0 | 73 | 292 | 0.00 (0) | 0.00 (0/100) | 0.00 (0/112) | 0.00 (0/80) | 0.9986 | 0.879 | 36 / 24 / 42 | 42 |
| +4 | 73 | 292 | 0.01 (2) | 0.01 (1/100) | 0.00 (0/112) | 0.01 (1/80) | 0.9986 | 0.877 | 34 / 25 / 45 | 43 |
| +8 | 73 | 292 | 0.18 (52) | 0.18 (18/100) | 0.08 (9/112) | 0.31 (25/80) | 0.9978 | 0.890 | 34 / 26 / 94 | 42 |
| +16 | 73 | 292 | 0.63 (185) | 0.77 (77/100) | 0.54 (60/112) | 0.60 (48/80) | 0.8439 | 0.905 | 36 / 25 / 223 | 38 |
| +32 | 73 | 292 | 0.76 (223) | 0.91 (91/100) | 0.63 (71/112) | 0.76 (61/80) | 0.7991 | 0.910 | 37 / 25 / 257 | 34 |
| -8 | 73 | 292 | 0.15 (44) | 0.16 (16/100) | 0.05 (6/112) | 0.28 (22/80) | 0.9979 | 0.900 | 34 / 27 / 84 | 40 |
| -16 | 73 | 292 | 0.58 (168) | 0.67 (67/100) | 0.51 (57/112) | 0.55 (44/80) | 0.8901 | 0.905 | 34 / 26 / 205 | 37 |

Half-detection contrast (c at share 0.5, interpolated linearly in log2|c|, from 0 to the first c linearly): warm all 13.1; warm morning 11.7; warm noon 15.2; warm afternoon 12.6; cold all 14.1; cold morning 12.7; cold noon 15.8; cold afternoon 14.1

## thermal, AT size, slot placement

| c | frames | placed | share found (all) | morning | noon | afternoon | q_V med | q_Th med | real AP/AT missed, FA | FA_ext |
|---|---|---|---|---|---|---|---|---|---|---|
| +0 | 70 | 256 | 0.00 (0) | 0.00 (0/94) | 0.00 (0/96) | 0.00 (0/66) | 0.9986 | 0.884 | 36 / 24 / 42 | 42 |
| +4 | 70 | 256 | 0.01 (2) | 0.01 (1/94) | 0.00 (0/96) | 0.02 (1/66) | 0.9986 | 0.884 | 35 / 24 / 43 | 41 |
| +8 | 70 | 256 | 0.21 (53) | 0.23 (22/94) | 0.16 (15/96) | 0.24 (16/66) | 0.9979 | 0.886 | 33 / 25 / 93 | 40 |
| +16 | 70 | 256 | 0.59 (150) | 0.72 (68/94) | 0.50 (48/96) | 0.52 (34/66) | 0.8968 | 0.904 | 33 / 24 / 192 | 42 |
| +32 | 70 | 256 | 0.73 (187) | 0.90 (85/94) | 0.58 (56/96) | 0.70 (46/66) | 0.8269 | 0.907 | 27 / 21 / 232 | 45 |
| -8 | 70 | 256 | 0.17 (44) | 0.14 (13/94) | 0.16 (15/96) | 0.24 (16/66) | 0.9979 | 0.896 | 34 / 25 / 86 | 42 |
| -16 | 70 | 256 | 0.64 (165) | 0.74 (70/94) | 0.62 (60/96) | 0.53 (35/66) | 0.8830 | 0.907 | 31 / 22 / 208 | 43 |

Half-detection contrast (c at share 0.5, interpolated linearly in log2|c|, from 0 to the first c linearly): warm all 13.7; warm morning 11.7; warm noon 16.0; warm afternoon 15.4; cold all 12.9; cold morning 12.1; cold noon 13.3; cold afternoon 14.9

## thermal, AP size, random placement

| c | frames | placed | share found (all) | morning | noon | afternoon | q_V med | q_Th med | real AP/AT missed, FA | FA_ext |
|---|---|---|---|---|---|---|---|---|---|---|
| +0 | 73 | 292 | 0.00 (0) | 0.00 (0/100) | 0.00 (0/112) | 0.00 (0/80) | 0.9986 | 0.879 | 36 / 24 / 42 | 42 |
| +4 | 73 | 292 | 0.00 (0) | 0.00 (0/100) | 0.00 (0/112) | 0.00 (0/80) | 0.9986 | 0.879 | 36 / 24 / 41 | 41 |
| +8 | 73 | 292 | 0.01 (4) | 0.00 (0/100) | 0.00 (0/112) | 0.05 (4/80) | 0.9986 | 0.879 | 36 / 24 / 46 | 42 |
| +16 | 73 | 292 | 0.13 (38) | 0.09 (9/100) | 0.04 (5/112) | 0.30 (24/80) | 0.9982 | 0.876 | 36 / 24 / 81 | 43 |
| +32 | 73 | 292 | 0.21 (61) | 0.21 (21/100) | 0.12 (14/112) | 0.33 (26/80) | 0.9980 | 0.877 | 36 / 23 / 101 | 40 |
| -8 | 73 | 292 | 0.01 (3) | 0.00 (0/100) | 0.00 (0/112) | 0.04 (3/80) | 0.9986 | 0.879 | 35 / 24 / 45 | 42 |
| -16 | 73 | 292 | 0.11 (33) | 0.09 (9/100) | 0.00 (0/112) | 0.30 (24/80) | 0.9985 | 0.879 | 35 / 24 / 76 | 43 |

Half-detection contrast (c at share 0.5, interpolated linearly in log2|c|, from 0 to the first c linearly): warm all >32; warm morning >32; warm noon >32; warm afternoon >32; cold all >16; cold morning >16; cold noon >16; cold afternoon >16

## thermal, AP size, slot placement

| c | frames | placed | share found (all) | morning | noon | afternoon | q_V med | q_Th med | real AP/AT missed, FA | FA_ext |
|---|---|---|---|---|---|---|---|---|---|---|
| +0 | 70 | 256 | 0.00 (0) | 0.00 (0/94) | 0.00 (0/96) | 0.00 (0/66) | 0.9986 | 0.884 | 36 / 24 / 42 | 42 |
| +4 | 70 | 256 | 0.00 (0) | 0.00 (0/94) | 0.00 (0/96) | 0.00 (0/66) | 0.9986 | 0.880 | 36 / 23 / 42 | 42 |
| +8 | 70 | 256 | 0.01 (3) | 0.00 (0/94) | 0.00 (0/96) | 0.05 (3/66) | 0.9986 | 0.882 | 36 / 24 / 45 | 42 |
| +16 | 70 | 256 | 0.08 (20) | 0.06 (6/94) | 0.02 (2/96) | 0.18 (12/66) | 0.9985 | 0.879 | 35 / 23 / 61 | 41 |
| +32 | 70 | 256 | 0.16 (42) | 0.18 (17/94) | 0.12 (12/96) | 0.20 (13/66) | 0.9980 | 0.883 | 36 / 23 / 84 | 42 |
| -8 | 70 | 256 | 0.01 (2) | 0.01 (1/94) | 0.00 (0/96) | 0.02 (1/66) | 0.9986 | 0.883 | 35 / 24 / 44 | 42 |
| -16 | 70 | 256 | 0.08 (20) | 0.09 (8/94) | 0.00 (0/96) | 0.18 (12/66) | 0.9985 | 0.879 | 35 / 23 / 62 | 42 |

Half-detection contrast (c at share 0.5, interpolated linearly in log2|c|, from 0 to the first c linearly): warm all >32; warm morning >32; warm noon >32; warm afternoon >32; cold all >16; cold morning >16; cold noon >16; cold afternoon >16

## visible, AT size, random placement

| c | frames | placed | share found (all) | morning | noon | afternoon | q_V med | q_Th med | real AP/AT missed, FA | FA_ext |
|---|---|---|---|---|---|---|---|---|---|---|
| +0 | 73 | 292 | 0.00 (0) | 0.00 (0/100) | 0.00 (0/112) | 0.00 (0/80) | 0.9986 | 0.878 | 33 / 20 / 46 | 46 |
| +4 | 73 | 292 | 0.00 (0) | 0.00 (0/100) | 0.00 (0/112) | 0.00 (0/80) | 0.9986 | 0.878 | 32 / 19 / 48 | 48 |
| +8 | 73 | 292 | 0.15 (45) | 0.44 (44/100) | 0.01 (1/112) | 0.00 (0/80) | 0.9986 | 0.860 | 30 / 26 / 87 | 42 |
| +16 | 73 | 292 | 0.73 (214) | 0.81 (81/100) | 0.63 (71/112) | 0.78 (62/80) | 0.9986 | 0.777 | 45 / 29 / 238 | 24 |

Half-detection contrast (c at share 0.5, interpolated linearly in log2|c|, from 0 to the first c linearly): warm all 12.1; warm morning 9.0; warm noon 13.8; warm afternoon 12.5

## visible, AT size, slot placement

| c | frames | placed | share found (all) | morning | noon | afternoon | q_V med | q_Th med | real AP/AT missed, FA | FA_ext |
|---|---|---|---|---|---|---|---|---|---|---|
| +0 | 70 | 256 | 0.00 (0) | 0.00 (0/94) | 0.00 (0/96) | 0.00 (0/66) | 0.9986 | 0.887 | 33 / 20 / 46 | 46 |
| +4 | 70 | 256 | 0.01 (2) | 0.01 (1/94) | 0.00 (0/96) | 0.02 (1/66) | 0.9986 | 0.888 | 32 / 19 / 49 | 47 |
| +8 | 70 | 256 | 0.27 (68) | 0.64 (60/94) | 0.04 (4/96) | 0.06 (4/66) | 0.9986 | 0.864 | 34 / 17 / 110 | 42 |
| +16 | 70 | 256 | 0.84 (216) | 0.91 (86/94) | 0.78 (75/96) | 0.83 (55/66) | 0.9986 | 0.822 | 32 / 21 / 263 | 47 |

Half-detection contrast (c at share 0.5, interpolated linearly in log2|c|, from 0 to the first c linearly): warm all 10.6; warm morning 6.9; warm noon 12.3; warm afternoon 11.9

## visible, AP size, random placement

| c | frames | placed | share found (all) | morning | noon | afternoon | q_V med | q_Th med | real AP/AT missed, FA | FA_ext |
|---|---|---|---|---|---|---|---|---|---|---|
| +0 | 73 | 292 | 0.00 (0) | 0.00 (0/100) | 0.00 (0/112) | 0.00 (0/80) | 0.9986 | 0.878 | 33 / 20 / 46 | 46 |
| +4 | 73 | 292 | 0.00 (0) | 0.00 (0/100) | 0.00 (0/112) | 0.00 (0/80) | 0.9985 | 0.877 | 32 / 19 / 46 | 46 |
| +8 | 73 | 292 | 0.04 (11) | 0.11 (11/100) | 0.00 (0/112) | 0.00 (0/80) | 0.9986 | 0.877 | 32 / 20 / 53 | 42 |
| +16 | 73 | 292 | 0.68 (199) | 0.59 (59/100) | 0.78 (87/112) | 0.66 (53/80) | 0.9986 | 0.876 | 36 / 29 / 234 | 35 |

Half-detection contrast (c at share 0.5, interpolated linearly in log2|c|, from 0 to the first c linearly): warm all 13.2; warm morning 14.1; warm noon 12.5; warm afternoon 13.5

## visible, AP size, slot placement

| c | frames | placed | share found (all) | morning | noon | afternoon | q_V med | q_Th med | real AP/AT missed, FA | FA_ext |
|---|---|---|---|---|---|---|---|---|---|---|
| +0 | 70 | 256 | 0.00 (0) | 0.00 (0/94) | 0.00 (0/96) | 0.00 (0/66) | 0.9986 | 0.887 | 33 / 20 / 46 | 46 |
| +4 | 70 | 256 | 0.00 (1) | 0.00 (0/94) | 0.00 (0/96) | 0.02 (1/66) | 0.9986 | 0.887 | 31 / 20 / 47 | 46 |
| +8 | 70 | 256 | 0.08 (21) | 0.18 (17/94) | 0.01 (1/96) | 0.05 (3/66) | 0.9986 | 0.885 | 33 / 20 / 69 | 48 |
| +16 | 70 | 256 | 0.76 (194) | 0.69 (65/94) | 0.86 (83/96) | 0.70 (46/66) | 0.9986 | 0.881 | 27 / 20 / 243 | 49 |

Half-detection contrast (c at share 0.5, interpolated linearly in log2|c|, from 0 to the first c linearly): warm all 12.3; warm morning 12.3; warm noon 11.9; warm afternoon 13.0

